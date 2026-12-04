#!/usr/bin/env python3
"""Replace study planning cards with results from complete saved machine plans.

uv run --with matplotlib --with numpy --with markdown-it-py python measured_report.py
"""
import argparse
from collections import Counter, defaultdict
import json
import math
import os
import tempfile
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import LogFormatter, LogFormatterSciNotation
import numpy as np

import analyze as a
import benchmark as b
from export_report import export_report, comparison_layout
from report_planning import chart_rows


def shape(row):
    return tuple(int(row[k]) for k in ('n', 'm', 'r'))


def form(value):
    return '×'.join(map(str, value))


def policy(row):
    return ' / '.join(row['schedule_'+q] + (':'+str(row['chunk_'+q]) if int(row['chunk_'+q]) else '') for q in 'ijk')


def validate_machine(folder):
    """Require every planned seed and every verified repeat before publishing."""
    info = json.loads((folder/'metadata.json').read_text())
    plan = json.loads((folder/'plan.json').read_text())
    if b.digest(plan) != info['plan_sha256']:
        raise ValueError(f'{folder}: plan hash mismatch')
    expected = {b.Config(**c).id for c in plan}
    groups = defaultdict(list)
    for line in (folder/'runs.jsonl').read_text().splitlines():
        row = json.loads(line)
        groups[row['config_id']].append(row)
    if set(groups) != expected or len(expected) != info['configurations']:
        raise ValueError(f'{folder}: missing or unexpected configurations')
    for config_id, rows in groups.items():
        if (len(rows) != info['settings']['repeats']
                or {r['repeat'] for r in rows} != set(range(info['settings']['repeats']))
                or any(r['status'] != 'OK' or r.get('verified') is not True for r in rows)):
            raise ValueError(f'{folder}: incomplete or unverified configuration {config_id}')
    return info


def line_chart(rows, figures, name, title, save=a.save_figure):
    forms = sorted({shape(r) for r in rows}, key=lambda s: (math.prod(s), s))
    fig, ax = plt.subplots(figsize=(12, 6))
    labels = {}
    colors = plt.get_cmap('tab20')
    palette = list(range(0, 20, 2)) + list(range(1, 20, 2))
    variants = tuple(dict.fromkeys(b.VARIANTS + b.SYNC_VARIANTS))
    for variant_index, variant in enumerate(variants):
        local = {shape(r): r for r in rows if r['variant'] == variant and r['status'] == 'OK'}
        if local:
            labels[variant] = [(f'{variant} · {form(s)} · GP={local[s]["gp"]} · static · B row\n{local[s]["mean_seconds"]*1000:.8g} ms; CV={local[s]["cv_percent"]:.1f}%') if s in local else '' for s in forms]
            ax.plot(range(len(forms)), [local[s]['mean_seconds']*1000 if s in local else math.nan for s in forms],
                    marker='o', label=variant, linestyle='--' if variant == 'seq' else '-',
                    color='#202020' if variant == 'seq' else colors(palette[variant_index-1]))
    ax.set_xticks(range(len(forms)), [form(s) for s in forms], rotation=30, ha='right')
    ax.set(yscale='log', ylabel='Mean milliseconds (log scale)', xlabel='n×m×r, sorted by product count', title=title)
    ax.grid(which='both', alpha=.2)
    ax.legend(fontsize=7, ncol=3)
    fig.tight_layout()
    save(fig, figures, name, point_labels=labels)


def bar_chart(rows, figures, name, title, category, series, save=a.save_figure, category_order=None):
    categories = list(category_order) if category_order is not None else sorted({category(r) for r in rows})
    series_values = sorted({series(r) for r in rows})
    lookup = {(category(r), series(r)): r for r in rows}
    if len(lookup) != len(rows):
        raise ValueError(f'{name}: chart would combine different configurations')
    fig, ax = plt.subplots(figsize=(max(9, len(categories)*.65), 5.5))
    width = .8 / len(series_values)
    for i, label in enumerate(series_values):
        matches = [lookup.get((c, label)) for c in categories]
        matches = [r if r and r['status'] == 'OK' else None for r in matches]
        positions = np.arange(len(categories))+(i-(len(series_values)-1)/2)*width
        values = [r['mean_seconds']*1000 if r else math.nan for r in matches]
        errors = [r['stdev_seconds']*1000 if r else math.nan for r in matches]
        ax.bar(positions, values, width, yerr=errors, capsize=2, label=label)
    if name == 'measured_layout':
        display_labels = [c.rsplit('_', 1)[0] + '\n' + c.rsplit('_', 1)[1]
                          if c.endswith(('_reduction', '_atomic', '_critical')) else c
                          for c in categories]
        ax.set_xticks(range(len(categories)), display_labels, rotation=70, ha='right')
        ax.set_xlim(-.6, len(categories)-.4)
    else:
        ax.set_xticks(range(len(categories)), categories, rotation=35, ha='right')
    ax.set(yscale='log', ylabel='Mean ms; error bars = repetition SD', title=title)
    ax.legend(fontsize=8)
    fig.tight_layout()
    save(fig, figures, name)


def caption(rows):
    policies = sorted({policy(r) for r in rows})
    datasets = sorted({r['dataset'] for r in rows})
    series = sorted({r['series_complete'] for r in rows})
    repetitions = sorted({int(r.get(key, 5)) for r in rows for key in ('repeats_min', 'repeats_max')})
    return (f"Forme n×m×r: {', '.join(form(s) for s in sorted({shape(r) for r in rows}))}. "
            f"Variante: {', '.join(sorted({r['variant'] for r in rows}))}. "
            f"GP: {', '.join(map(str, sorted({r['gp'] for r in rows})))}. "
            f"Schedule i/j/k: {'; '.join(policies)}. B: {', '.join(sorted({r['layout'] for r in rows}))}. "
            f"Intrări: {', '.join(datasets)}. Seed-uri per grup: {', '.join(map(str, series))}. "
            f'Repetări per seed: {", ".join(map(str, repetitions))}; o încălzire. Limită 300 s per invocare. '
            'Politicile și echipele buclelor secvențiale nu se aplică.')


def findings(rows, campaign):
    rows = [r for r in rows if r['status'] == 'OK' and math.isfinite(r.get('mean_seconds', math.nan))]
    if not rows:
        return 'Nu există încă grupuri complete pentru acest panou.'
    notes = []
    best = min(rows, key=lambda r: r['mean_seconds'])
    if campaign in ('threads', 'scaling', 'schedules', 'schedules_large', 'allocation'):
        notes.append(f"Minimul observat în acest panou este {best['variant']}, GP={best['gp']}, Ti,Tj,Tk={best['threads_i']},{best['threads_j']},{best['threads_k']}, {policy(best)}: {best['mean_seconds']*1000:.4g} ms, CV {best['cv_percent']:.1f}%.")
    if campaign == 'size_sweep':
        winners = []
        for size in sorted({shape(r) for r in rows}, key=math.prod):
            local = [r for r in rows if shape(r)==size]
            winners.append((size, min(local, key=lambda r:r['mean_seconds'])))
        first = next(((size,r) for size,r in winners if r['variant'] != 'seq'), None)
        if first:
            notes.append(f"În secvența cu raport fix, prima dimensiune la care o variantă paralelă are media minimă este {form(first[0])}, cu {first[1]['variant']}. Aceasta este o observație pe dimensiunile măsurate, nu un prag universal.")
    if campaign in ('dimensions', 'size_sweep', 'geometry', 'dimensions_large'):
        table = []
        for s in sorted({shape(r) for r in rows}, key=lambda s: (math.prod(s), s)):
            local = [r for r in rows if shape(r) == s]
            best = min(local, key=lambda r: r['mean_seconds'])
            seq = next((r for r in local if r['variant'] == 'seq'), None)
            table.append([form(s), f'{math.prod(s):,}', best['variant'], f"{best['mean_seconds']*1000:.5g}",
                          f"{seq['mean_seconds']/best['mean_seconds']:.3f}" if seq else '', f"{best['cv_percent']:.1f}%"])
        notes += [a.markdown_table(['Formă', 'Produse', 'Minim observat', 'Timp ms', 'Tseq / Tmin', 'CV'], table)]
        if campaign == 'geometry':
            for v in sorted({r['variant'] for r in rows}):
                local = [r for r in rows if r['variant'] == v]
                lo, hi = min(local, key=lambda r:r['mean_seconds']), max(local, key=lambda r:r['mean_seconds'])
                notes.append(f"{v}: {form(shape(lo))} are timpul minim; {form(shape(hi))} durează de {hi['mean_seconds']/lo['mean_seconds']:.2f} ori mai mult la același număr de produse.")
    elif campaign in ('input_values', 'inputs'):
        for v in sorted({r['variant'] for r in rows}):
            local = [r for r in rows if r['variant'] == v]
            lo, hi = min(local, key=lambda r:r['mean_seconds']), max(local, key=lambda r:r['mean_seconds'])
            spread = math.hypot(lo['stdev_seconds'], hi['stdev_seconds'])
            gap = hi['mean_seconds']-lo['mean_seconds']
            notes.append(f"{v}: {lo['dataset']} are media minimă, {lo['mean_seconds']*1000:.4g} ms; {hi['dataset']} are media maximă, {hi['mean_seconds']*1000:.4g} ms. Diferența este {gap/spread:.2f} ori dispersia combinată a repetărilor. CV la minim/maxim: {lo['cv_percent']:.1f}% / {hi['cv_percent']:.1f}%.")
        notes.append('Dispersia combinată este rădăcina sumei varianțelor, nu un interval de încredere. Diferențele nu dovedesc un efect cauzal al valorilor de intrare.')
    else:
        table = []
        for v in sorted({r['variant'] for r in rows if r['variant'] != 'seq'}):
            local = [r for r in rows if r['variant'] == v]
            best = min(local, key=lambda r:r['mean_seconds'])
            detail = f"GP={best['gp']}; Ti,Tj,Tk={best['threads_i']},{best['threads_j']},{best['threads_k']}; {policy(best)}; B {best['layout']}"
            table.append([v, detail, f"{best['mean_seconds']*1000:.5g}", f"{best['cv_percent']:.1f}%", f"{best['speedup']:.3f}" if 'speedup' in best else ''])
        notes.append(a.markdown_table(['Variantă', 'Configurație cu minim observat', 'Timp ms', 'CV', 'Tseq / Tpar'], table))
        if campaign.startswith('layout'):
            for v in sorted({r['variant'] for r in rows}):
                local = {r['layout']:r for r in rows if r['variant']==v}
                notes.append(f"{v}: Trow / Ttransposed = {local['row']['mean_seconds']/local['transposed']['mean_seconds']:.3f}. Pregătirea transpunerii nu intră în timp.")
        if campaign == 'synchronization':
            best = min(rows, key=lambda r:r['mean_seconds'])
            notes.append(f"În acest panou, minimul este {best['variant']}, {policy(best)}. Metodele se compară numai pentru același aranjament și aceeași politică.")
    return '\n\n'.join(notes) + '\n\nMinimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.'


def style_report_figure(figure, name):
    """Size plot text and strokes for the report column rather than a full page."""
    paired = comparison_layout(name).startswith('paired')
    if paired:
        extra_rows = max(0, len(figure.axes[0].get_yticks()) - 13) if name in ('dimensions', 'schedules') else max(0, len(figure.axes[0].get_legend_handles_labels()[1]) - 13)
        height = 7.2 if name in ('measured_layout', 'inputs') else 6.4 + .23 * extra_rows
        figure.set_size_inches(7.2, height)
    titles = {
        'dimensions': 'Timp pe variantă și dimensiune',
        'schedules': 'Timp pe variantă și schedule',
        'dimension_lines': 'Timp în funcție de dimensiuni',
        'size_sweep': 'Dimensiuni cu raport fix 2:3:4',
        'threads': 'Timp în funcție de bugetul de thread-uri',
        'speedup': 'Accelerare față de seq',
        'measured_geometry': 'Forme cu același volum de lucru',
        'measured_dimensions_large': 'Cazurile cu dimensiunea 10000',
        'measured_schedules_large': 'Schedule pe produsul mare',
        'layout': 'Layout B pe produsul mare',
        'measured_layout': 'B pe linii sau transpusă',
        'measured_input_values': 'Valorile de intrare',
        'inputs': 'Valori de intrare, 100×100×100',
    }
    for axis in figure.axes:
        axis.tick_params(axis='both', labelsize=10.5 if paired else 11)
        axis.xaxis.label.set_fontsize(11.5 if paired else 12)
        axis.yaxis.label.set_fontsize(11.5 if paired else 12)
        axis.title.set_fontsize(12)
        if axis.get_label() == '<colorbar>':
            continue
        if name in ('dimensions', 'schedules'):
            axis.tick_params(axis='x', labelrotation=60 if name == 'dimensions' else 45, labelsize=9.5)
        if name in ('measured_layout', 'inputs'):
            axis.tick_params(axis='x', labelsize=9.5)
        if name == 'inputs':
            labels = [tick.get_text() for tick in axis.get_xticklabels()]
            display_labels = [label.rsplit('_', 1)[0] + '\n' + label.rsplit('_', 1)[1]
                              if label.endswith(('_reduction', '_atomic', '_critical')) else label
                              for label in labels]
            axis.set_xticks(axis.get_xticks(), display_labels, rotation=70, ha='right')
            axis.set_xlim(-.6, len(labels)-.4)
        for line in axis.lines:
            line.set_linewidth(2.2)
            if line.get_marker() not in ('None', 'none', '', None):
                line.set_markersize(5.5)
                line.set_markeredgewidth(.8)
        handles, labels = axis.get_legend_handles_labels()
        if paired:
            axis.set_title('')
            title = titles.get(name, 'Atomic, reduction și critical')
            figure.suptitle(title, fontsize=13, fontweight='normal')
            if handles:
                axis.legend(handles, labels, loc='lower left', bbox_to_anchor=(0, 1.02),
                            ncol=2 if len(labels) > 3 else len(labels), fontsize=10,
                            frameon=False, borderaxespad=0, columnspacing=1.1,
                            handlelength=2.2, labelspacing=.6)
        elif handles:
            axis.legend(handles, labels, fontsize=10, ncol=min(3, len(labels)))


class ReadableLogFormatter(LogFormatterSciNotation):
    """Use ordinary numbers except for powers spanning several decades."""

    def __call__(self, value, pos=None):
        label = super().__call__(value, pos)
        if not label or value <= 0:
            return label
        low, high = sorted(self.axis.get_view_interval())
        exponent = math.log10(value)
        if math.log10(high / low) >= 3 and math.isclose(exponent, round(exponent), abs_tol=1e-9):
            return label
        return f'{value:,.10f}'.rstrip('0').rstrip('.')


def format_log_axis_labels(figure):
    for axis in figure.axes:
        for direction in ('x', 'y'):
            if getattr(axis, 'get_' + direction + 'scale')() != 'log':
                continue
            ticks = getattr(axis, direction + 'axis')
            for getter, setter in (('get_major_formatter', 'set_major_formatter'),
                                   ('get_minor_formatter', 'set_minor_formatter')):
                original = getattr(ticks, getter)()
                if isinstance(original, LogFormatter):
                    getattr(ticks, setter)(ReadableLogFormatter(
                        labelOnlyBase=original.labelOnlyBase,
                        minor_thresholds=original.minor_thresholds))


def aggregate_report_data(source, machines, additional_inputs):
    """Admit supplemental groups only after every planned seed has finished."""
    additions = defaultdict(list)
    manifests = []
    for extension in additional_inputs:
        for path in sorted(extension.glob('*/metadata.json')):
            info = json.loads(path.read_text())
            machine = info['hostname']
            if machine not in machines:
                continue
            base = json.loads((source/machine/'metadata.json').read_text())
            for field in ('source_sha256', 'openmp_environment'):
                if info[field] != base[field]:
                    raise ValueError(f'{path.parent}: {field} differs from original collection')
            for field in ('warmups', 'timeout', 'large_timeout'):
                if info['settings'][field] != base['settings'][field]:
                    raise ValueError(f'{path.parent}: {field} differs from original collection')
            default_repeats = info['settings']['repeats']
            if default_repeats != base['settings']['repeats'] and not (base['settings']['repeats'] == 5 and default_repeats == 3):
                raise ValueError(f'{path.parent}: undeclared repetition-count change')
            repeats_by_config = info.get('repeats_by_config', {})
            if any(value not in (default_repeats, base['settings']['repeats']) for value in repeats_by_config.values()):
                raise ValueError(f'{path.parent}: invalid per-configuration repetition count')
            plan = json.loads((path.parent/'plan.json').read_text())
            if b.digest(plan) != info['plan_sha256']:
                raise ValueError(f'{path.parent}: supplemental plan hash mismatch')
            all_planned = {b.Config(**c).id: c for c in plan}
            active_ids = set(info.get('active_config_ids', all_planned))
            if not active_ids <= set(all_planned):
                raise ValueError(f'{path.parent}: unknown active configurations')
            planned = {config_id: config for config_id, config in all_planned.items() if config_id in active_ids}
            groups = defaultdict(list)
            for config_id, config in planned.items():
                groups[b.canonical({k: v for k, v in config.items() if k != 'seed'})].append(config_id)
            samples = defaultdict(list)
            raw_path = path.parent/'runs.jsonl'
            lines = raw_path.read_text().splitlines() if raw_path.exists() else []
            for index, line in enumerate(lines):
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    if index == len(lines)-1:
                        break
                    raise
                if row['machine'] != machine or row['config_id'] not in all_planned:
                    raise ValueError(f'{raw_path}: unexpected machine or configuration')
                if row['config_id'] not in active_ids:
                    continue
                if row['status'] == 'OK' and row.get('verified') is not True:
                    raise ValueError(f'{raw_path}: unverified supplemental sample')
                samples[row['config_id']].append(row)
            finished = set()
            for config_id, rows in samples.items():
                repeats = repeats_by_config.get(config_id, default_repeats)
                ok = [r for r in rows if r['status'] == 'OK']
                if any(r['status'] in ('TIMEOUT', 'ERROR') for r in rows):
                    finished.add(config_id)
                elif len(ok) == repeats and {r['repeat'] for r in ok} == set(range(repeats)):
                    finished.add(config_id)
            admitted = {config_id for ids in groups.values() if set(ids) <= finished for config_id in ids}
            additions[machine].extend((planned[config_id], [dict(row, _expected_repeats=repeats_by_config.get(config_id, default_repeats))
                                                          for row in samples[config_id]]) for config_id in sorted(admitted))
            manifests.append(dict(source=str(extension), machine=machine,
                                  planned_configurations=len(planned), completed_configurations=len(finished),
                                  included_configurations=len(admitted),
                                  repetitions=sorted({default_repeats, *repeats_by_config.values()}),
                                  variants=sorted({c['variant'] for c in planned.values()})))
    if not any(additions.values()):
        return (*a.aggregate(source, machines=machines), manifests)
    with tempfile.TemporaryDirectory(prefix='hw2-report-') as temporary:
        folder = Path(temporary)
        for machine in machines:
            destination = folder/machine
            destination.mkdir()
            info = json.loads((source/machine/'metadata.json').read_text())
            plan = json.loads((source/machine/'plan.json').read_text())
            raw = (source/machine/'runs.jsonl').read_text()
            existing_ids = {b.Config(**c).id for c in plan}
            for config, rows in additions[machine]:
                config_id = b.Config(**config).id
                if config_id in existing_ids:
                    raise ValueError(f'{machine}: duplicate supplemental configuration {config_id}')
                existing_ids.add(config_id)
                plan.append(config)
                raw += ''.join(json.dumps(row)+'\n' for row in rows)
            info['configurations'] = len(plan)
            info['plan_sha256'] = b.digest(plan)
            (destination/'metadata.json').write_text(json.dumps(info))
            (destination/'plan.json').write_text(json.dumps(plan))
            (destination/'runs.jsonl').write_text(raw)
        a.plan_cache.clear()
        return (*a.aggregate(folder, machines=machines), manifests)


def build(source, output, figures, additional_inputs=()):
    selected, excluded = [], []
    for path in sorted(source.glob('*/metadata.json')):
        try:
            validate_machine(path.parent)
        except ValueError as error:
            excluded.append((path.parent.name, str(error)))
        else:
            selected.append(path.parent.name)
    if 'HP-Laptop' not in selected:
        raise ValueError('HP-Laptop must have a complete verified plan')
    raw, metadata, summary, failures, extensions = aggregate_report_data(source, selected, additional_inputs)
    output.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)
    a.csv_write(output/'summary.csv', summary)
    a.csv_write(output/'failures.csv', failures)
    manifest = dict(source=os.path.relpath(source, output), machines=selected,
                    excluded_machines=dict(excluded), records=len(raw), groups=len(summary), extensions=extensions,
                    verified_samples=sum(r["status"] == "OK" for r in raw))
    (output/'report-data.json').write_text(json.dumps(manifest, indent=2)+'\n')
    lines = ['<!-- completed-study -->', '# HW2: rezultate experimentale măsurate', '',
             f"Campania din `{os.path.relpath(source, output)}`. Raportul folosește {', '.join(selected)}. "
             f'{sum(r["status"] == "OK" for r in raw):,} repetări verificate, {len(summary):,} grupuri agregate. '
             f'{sum(r["status"] == "ERROR" for r in raw)} erori și {sum(r["status"] == "TIMEOUT" for r in raw)} timeout-uri.', '',
             'Cardurile de planificare au fost înlocuite cu rezultatele experimentelor colectate între 27 noiembrie și 4 decembrie 2026.', '']
    for machine, reason in excluded:
        info=json.loads((source/machine/'metadata.json').read_text())
        ids={json.loads(l)['config_id'] for l in (source/machine/'runs.jsonl').read_text().splitlines()}
        lines += [f'{machine}: {len(ids):,}/{info["configurations"]:,} configurații salvate. Campania este incompletă. Panourile Victus rămân goale pentru a arăta aranjarea comparației; datele parțiale nu intră în medii sau clasamente.', '']
    for extension in extensions:
        lines += [f"Campania suplimentară pentru {extension['machine']}: {extension['completed_configurations']}/{extension['planned_configurations']} configurații încheiate; {extension['included_configurations']} configurații incluse. Grupurile intră în grafice după încheierea tuturor seed-urilor planificate. Celulele fără măsurători rămân goale.", '']
    lines += ['## Platforme și metodologie', '']
    for machine, info in metadata.items():
        cpu = {item['field'].rstrip(':'):item['data'] for item in json.loads(info['lscpu'])['lscpu']}
        lines += [f"{machine}: {cpu['Model name']}; {len(info['affinity_cpus'])} CPU logice disponibile; GCC 13.3, `-O3 -std=c11 -fopenmp`. Governor: {', '.join(info['cpu_governors'])}. Load 1 min la început/final: {info['load_start'][0]:.2f}/{info['load_end'][0]:.2f}.", '']
    lines += ['Timpii măsoară apelul nucleului cu `omp_get_wtime()`, inclusiv costurile OpenMP. Generarea, alocarea matricilor, transpunerea B și verificarea sunt în afara timerului. Aritmetică `uint64_t` modulo 2⁶⁴. `OMP_WAIT_POLICY=PASSIVE`, `OMP_DYNAMIC=FALSE`, `OMP_PROC_BIND=FALSE`.', '',
              'Media se calculează întâi pe repetările fiecărui seed, apoi pe seed-uri cu ponderi egale. Campania originală are cinci repetări. În campania suplimentară, configurațiile încheiate păstrează cele cinci repetări, iar configurațiile rămase folosesc trei repetări. Campania suplimentară folosește seed-urile random 1001, 1002 și 1003. Campania originală folosește seed-urile 1001 la 1005, cu excepția campaniilor synchronization, layout_large și dimensions_large, care folosesc seed 1001. Zeros și max folosesc câte un seed. GP este produsul echipelor active; seq folosește un fir. Barele de eroare arată deviația standard a repetărilor, nu intervale de încredere.', '',
              'Planul salvat, identificatorii tuturor configurațiilor și repetările verificate au fost validate înaintea agregării. Sistemul nu a fost izolat de celelalte aplicații. Diferențele mici și măsurătorile cu CV mare cer prudență.', '',
              '## Acoperirea campaniilor', '']
    counts=Counter((r['machine'], r['campaign']) for r in raw if r['status'] == 'OK')
    configurations=defaultdict(set)
    for row in raw:
        configurations[(row['machine'], row['campaign'])].add(row['config_id'])
    lines += [a.markdown_table(['Mașină', 'Campanie', 'Configurații', 'Repetări verificate'],
              [[m,c,len(configurations[(m,c)]),n] for (m,c),n in sorted(counts.items())]), '']
    plt.rcParams['svg.fonttype'] = 'none'
    sections = defaultdict(list)
    pending_figures = defaultdict(list)

    def collect_figure(figure, folder, name, point_labels=None):
        style_report_figure(figure, name)
        pending_figures[name].append((figure, folder, point_labels))
        # Detach the pyplot manager while retaining the figure for paired scaling.
        plt.close(figure)

    variants = tuple(v for v in a.VARIANTS if any(r['variant'] == v and r['campaign'] != 'synchronization' for r in summary))
    if extensions:
        selected_variants = tuple(v for extension in extensions for v in extension['variants'])
        variants = tuple(dict.fromkeys(variants + selected_variants))
    # Generate each host separately, then pair matching charts in the report.
    for machine in selected:
        local = [r for r in summary if r['machine']==machine]
        machine_figures=figures/machine
        machine_figures.mkdir(exist_ok=True)
        generated=a.charts([r for r in local if r['campaign'] != 'synchronization'],
                           {machine:metadata[machine]}, machine_figures, save=collect_figure, variant_order=variants)
        serialized=[{k:str(v) for k,v in r.items()} for r in local]
        panels={}
        for name in generated:
            selected_rows=chart_rows(name, serialized)
            keys={(r['campaign'],r['variant'],shape(r),r['gp'],policy(r),r['layout'],r['dataset'],r['threads_i'],r['threads_j'],r['threads_k']) for r in selected_rows}
            rows=[r for r in local if (r['campaign'],r['variant'],shape(r),str(r['gp']),policy(r),r['layout'],r['dataset'],str(r['threads_i']),str(r['threads_j']),str(r['threads_k'])) in keys]
            if name in ('threads', 'schedules'):
                rows = [r for r in rows if r['variant'] != 'seq']
            panels[name]=rows
        panels['dimension_lines']=a.select(local,campaign='dimensions',dataset='random')
        line_chart(panels['dimension_lines'],machine_figures,'dimension_lines',f'{machine}: dimensions, GP=4; seq GP=1; static; B row', save=collect_figure)
        for campaign in ('size_sweep','geometry','dimensions_large','schedules_large','layout','input_values','synchronization'):
            rows=a.select(local,campaign=campaign,status='OK')
            if campaign == 'schedules_large':
                rows = [r for r in rows if r['dataset'] == 'random']
            if campaign=='size_sweep':
                panels[campaign]=rows
                line_chart(rows,machine_figures,campaign,f'{machine}: fixed ratio 2:3:4, GP=4; seq GP=1; static; B row', save=collect_figure)
            elif campaign=='synchronization':
                for arrangement in b.COMPARISON_ARRANGEMENTS:
                    name=campaign+'_'+arrangement
                    part=[r for r in rows if r['variant'].startswith(arrangement+'_')]
                    panels[name]=part
                    bar_chart(part,machine_figures,name,f'{machine}: {arrangement}, 20×80×30, GP=8, B row, random',
                              lambda r:policy(r).split(' / ')[0],lambda r:r['variant'].rsplit('_',1)[1], save=collect_figure)
            else:
                name='measured_'+campaign
                panels[name]=rows
                category=(lambda r:form(shape(r))) if campaign in ('geometry','dimensions_large') else (lambda r:r['variant'])
                series={'geometry':lambda r:r['variant'], 'dimensions_large':lambda r:r['variant'],
                        'schedules_large':lambda r:policy(r).split(' / ')[0], 'layout':lambda r:r['layout'],
                        'input_values':lambda r:r['dataset']}.get(campaign,lambda r:'random')
                bar_chart(rows,machine_figures,name,f'{machine}: {campaign}',category,series, save=collect_figure,
                          category_order=sorted({r['variant'] for r in summary if r['campaign'] == 'layout'}) if campaign == 'layout' else None)
        order=['dimensions','dimension_lines','size_sweep','measured_geometry','measured_dimensions_large','threads','speedup','schedules','measured_schedules_large',
               'measured_layout','layout','inputs','measured_input_values']
        order += [n for n in generated if n.startswith('allocation_')]
        order += ['synchronization_'+v for v in b.COMPARISON_ARRANGEMENTS]
        titles={'dimensions':'Dimensiuni și alegerea variantei','dimension_lines':'Dimensiunea schimbă avantajul paralelizării',
                'size_sweep':'Dimensiuni cu raport fix 2:3:4','measured_geometry':'Forme dreptunghiulare cu volum egal',
                'measured_dimensions_large':'Cazurile cu dimensiunea 10000','threads':'Bugetul de thread-uri',
                'speedup':'Scalare pe matrici mai mari','schedules':'Schedule pe produsul mic','measured_schedules_large':'Schedule pe produsul mare',
                'measured_layout':'Efectul stocării matricei B asupra timpului de calcul','layout':'Layout B pe produsul mare',
                'inputs':'Valori de intrare pe 100×100×100','measured_input_values':'Valori de intrare pe 240×360×280'}
        for name in order:
            rows=panels[name]
            title=titles.get(name, 'Repartizarea thread-urilor la GP=8, '+name.removeprefix('allocation_') if name.startswith('allocation_') else 'Sincronizare, '+name.removeprefix('synchronization_'))
            if name.startswith('allocation_'):
                parts = name.split('_')
                family = {'uniform': 'politici uniforme', 'mixed_a': 'politici mixte, grupa 1', 'mixed_b': 'politici mixte, grupa 2'}['_'.join(parts[2:])]
                title = 'Repartizarea thread-urilor la GP=8, '+parts[1].replace('x','×')+', '+family
            path=os.path.relpath(machine_figures/(name+'.png'),output)
            sections[name].append((machine, title, rows, path))
    for name, entries in pending_figures.items():
        a.match_panel_scales(*(figure for figure, _, _ in entries))
        for figure, folder, labels in entries:
            if name in ('dimensions', 'schedules') and folder.name == 'HP-Laptop' and len(entries) > 1:
                figure.axes[0].images[0].colorbar.remove()
            if name in ('dimensions', 'schedules') and folder.name == 'victus':
                figure.axes[0].tick_params(axis='y', labelleft=False)
            format_log_axis_labels(figure)
            figure.tight_layout()
            a.save_figure(figure, folder, name, point_labels=labels,
                          bbox_inches=None if name in ('dimensions', 'schedules', 'measured_layout', 'inputs') else 'tight')
    for name, entries in sections.items():
        title = entries[0][1]
        lines += [f'## {title}', '']
        for machine, _, rows, _ in entries:
            lines += [f'{machine}: '+caption(rows), '']
        if len(entries) > 1 and name == 'measured_layout':
            lines += ['Panourile HP-Laptop și Victus folosesc aceeași scară verticală pentru timp, aceleași gradații și aceeași ordine a variantelor. Barele mai joase indică timpi mai mici. Spațiile fără bare indică lipsa măsurătorilor.', '']
        elif len(entries) > 1:
            lines += ['Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.', '']
        lines += [f'![{title}]({entries[0][3]})', '']
        for machine, _, rows, _ in entries:
            lines += [f'### Constatări pentru {machine}', '',
                      findings(rows, 'inputs' if name=='inputs' else rows[0]['campaign']), '']
    lines += ['## Date și reproducere', '',
              '[Rezumat CSV](summary.csv). [Selecția surselor](report-data.json). Datele brute și metadatele rămân în directorul campaniei, fără modificări.', '',
              'Regenerare din HW2:', '', '```bash',
              'uv run --with matplotlib --with numpy --with markdown-it-py python measured_report.py', '```', '']
    (output/'report.md').write_text('\n'.join(lines))
    export_report(output/'report.md')
    print(f'{len(raw)} verified samples; {len(summary)} groups; report: {output / "report.html"}')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',type=Path,default=b.ROOT/'results/study-2026-11-27')
    parser.add_argument('--output',type=Path,default=b.ROOT/'results/study')
    parser.add_argument('--figures',type=Path,default=b.ROOT/'figures/study-completed')
    parser.add_argument('--additional-input', type=Path, nargs='*', default=[b.ROOT/'results/study-sync-extension'])
    args=parser.parse_args()
    build(args.input.resolve(),args.output.resolve(),args.figures.resolve(), [p.resolve() for p in args.additional_input])
