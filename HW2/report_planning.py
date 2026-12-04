"""Report annotations and planned panels, without collecting new measurements."""
import html
import math
from collections import Counter

import benchmark as b


def escape(value):
    return html.escape(str(value))


def shapes(values):
    return ', '.join('×'.join(map(str, shape)) for shape in values)


def card(title, parameters, question):
    return (f'<span class="plan-card"><span class="plan-label">Planificat · fără măsurători noi</span>'
            f'<strong>{escape(title)}</strong><span>{escape(parameters)}</span>'
            f'<span class="plan-question">De urmărit: {escape(question)}</span></span>')


def planned_chart(name):
    if name.startswith("allocation_"):
        name = "allocation"
    common = (' uint64_t; o încălzire + 5 repetări pentru fiecare pereche; limită 300 s per invocare, '
              'inclusiv referința și repetările. Aceleași configurații pe ambele gazde.')
    if name != 'allocation':
        common += ' GP=min(4, CPU disponibile), seq cu un fir, cu excepția bugetelor variate din graficele threads/scaling.'
    if name not in ('layout', 'inputs'):
        common += ' Random, seed-uri 1001–1005; B pe linii.'
    settings = {
        'dimensions': ('Dimensiuni și geometrie',
                       f'{shapes(b.SHAPES)} pentru cele 12 aranjamente, reducere pentru k. '
                       f'Geometrie cu volum egal: {shapes(b.GEOMETRY_SHAPES)}; '
                       'parallel_i, parallel_j, collapse_ij, nested_ij + seq; static.',
                       'Ce schimbă orientarea matricilor la același număr de produse?'),
        'threads': ('Bugetul de thread-uri',
                    f'{shapes([b.THREAD_SHAPE])}; cele 12 aranjamente + seq; static; '
                    'GP consecutiv 1…max(8, 2×CPU disponibile).',
                    'La ce GP apare minimul și când crește costul echipelor?'),
        'speedup': ('Scalare pe matrici mai mari',
                    f'{shapes([b.SCALING_SHAPE])}; parallel_i și collapse_ij + seq; static; '
                    'GP consecutiv 1…max(8, 2×CPU disponibile).',
                    'Care variantă scalează și cât diferă cele două gazde?'),
        'schedules': ('Schedule pe două niveluri de mărime',
                      f'{shapes([b.THREAD_SHAPE])}: cele 12 aranjamente + seq. '
                      f'{shapes([b.SCALING_SHAPE])}: parallel_i, collapse_ij + seq. '
                      f'Politici: {", ".join(b.SCHEDULES)}. Panouri separate pentru fiecare formă.',
                      'Cine câștigă pentru fiecare variantă? Depășește diferența variabilitatea?'),
        'layout': ('Layout B pe un produs mare',
                   f'{shapes([b.LAYOUT_SHAPE])}; seq, parallel_i, collapse_ij; static; '
                   'B pe linii versus B transpus; seed 1001. Pregătirea transpunerii rămâne în afara timerului.',
                   'Cât se schimbă timpul nucleului pentru aceleași intrări?'),
        'inputs': ('Valori de intrare și variabilitate',
                   f'{shapes([b.SCALING_SHAPE])}; seq, parallel_i, collapse_ij; static; '
                   'random pe 5 seed-uri, zeros și max pe câte o pereche; 5 repetări fiecare.',
                   'Diferența mediilor este mare față de deviația repetărilor și a mediilor pe seed?'),
        'allocation': ('Repartizarea thread-urilor pe niveluri',
                       f'{shapes(b.ALLOCATION_SHAPES)}; GP=8; cele 6 aranjamente nested/hybrid, '
                       'reducere pentru k; 3 repartizări per variantă. Panouri separate după formă și familie de schedule.',
                       'Ce repartizare câștigă pentru fiecare variantă la același GP?'),
    }
    if name not in settings:
        return ''
    title, parameters, question = settings[name]
    # These panels have deliberately different inputs or budgets from the common settings.
    return card(title, parameters + ' ' + common, question)


CAMPAIGNS = {'dimensions': 'dimensions', 'threads': 'threads', 'speedup': 'scaling',
             'schedules': 'schedules', 'layout': 'layout_large', 'inputs': 'dimensions',
             'allocation': 'allocation'}


def chart_rows(name, summary):
    allocation_form = None
    allocation_group = None
    if name.startswith('allocation_'):
        allocation_form = tuple(map(int, name.split('_')[1].split('x')))
        allocation_group = '_'.join(name.split('_')[2:])
        name = 'allocation'
    rows = [row for row in summary if row['campaign'] == CAMPAIGNS.get(name)]
    if allocation_form:
        rows = [row for row in rows if tuple(int(row[k]) for k in ('n', 'm', 'r')) == allocation_form]
    if name == 'allocation':
        rows = [row for row in rows if row['variant'] != 'seq']
        if allocation_group and allocation_group != "combined":
            policies = sorted({schedule(row) for row in rows})
            uniform = [p for p in policies if len(set(p.split(' / '))) == 1]
            mixed = sorted((p for p in policies if p not in uniform),
                           key=lambda p: b.ALLOCATION_POLICIES.index(tuple(p.split(' / ')))
                           if tuple(p.split(' / ')) in b.ALLOCATION_POLICIES else len(b.ALLOCATION_POLICIES))
            selected = {'uniform': uniform, 'mixed_a': mixed[:2], 'mixed_b': mixed[2:]}[allocation_group]
            rows = [row for row in rows if schedule(row) in selected]
    if name == 'inputs':
        rows = [row for row in rows if tuple(int(row[k]) for k in ('n', 'm', 'r')) == (100, 100, 100)]
    elif name not in ('layout',):
        rows = [row for row in rows if row['dataset'] == 'random']
    return rows


def schedule(row):
    return ' / '.join(row['schedule_' + loop] +
                      (':' + row['chunk_' + loop] if int(row['chunk_' + loop]) else '') for loop in 'ijk')


def context(name, summary, metadata):
    rows = chart_rows(name, summary)
    if not rows:
        return ''
    forms = sorted({tuple(int(row[k]) for k in ('n', 'm', 'r')) for row in rows})
    variants = sorted({row['variant'] for row in rows})
    budgets = sorted({int(row['gp']) for row in rows})
    policies = sorted({schedule(row) for row in rows})
    inputs = sorted({row['dataset'] for row in rows})
    layouts = sorted({row['layout'] for row in rows})
    hosts = []
    for machine in sorted({row['machine'] for row in rows}):
        info = metadata.get(machine, {})
        settings = info.get('settings', {})
        hosts.append(f"{machine}: {settings.get('series', '?')} serii random, {settings.get('repeats', '?')} repetări, "
                     f"{settings.get('warmups', '?')} încălziri, limite "
                     f"{settings.get('timeout', '?')}/{settings.get('large_timeout', '?')} s")
    text = (f'Date existente · campania {CAMPAIGNS.get(name, "allocation")}. Forme n×m×r: {shapes(forms)}. '
            f'Variante: {", ".join(variants)}. GP: {", ".join(map(str, budgets))}. '
            f'Schedule i/j/k: {"; ".join(policies)}. Layout: {", ".join(layouts)}. '
            f'Intrări: {", ".join(inputs)}. ' + '; '.join(hosts) + '. '
            'Politicile și numerele de fire pentru buclele secvențiale nu se aplică. '
            'Media repetărilor, apoi media pe seed-uri; numai grupurile complete intră în clasament.')
    return f'<span class="chart-context">{escape(text)}</span>'


def findings(name, summary):
    original_name = name
    if name.startswith("allocation_"):
        name = "allocation"
    rows = [row for row in chart_rows(original_name, summary) if row['status'] == 'OK' and row['mean_seconds']]
    notes = []
    for machine in sorted({row['machine'] for row in rows}):
        local = [row for row in rows if row['machine'] == machine]
        if name == 'inputs':
            candidates = []
            for variant in sorted({row['variant'] for row in local}):
                values = [r for r in local if r['variant'] == variant]
                if len({r['dataset'] for r in values}) != 3:
                    continue
                low, high = min(values, key=seconds), max(values, key=seconds)
                gap = seconds(high) - seconds(low)
                spread = math.hypot(float(high['stdev_seconds']), float(low['stdev_seconds']))
                candidates.append((gap / spread if spread else 0, variant, low, high))
            if candidates:
                ratio, variant, low, high = max(candidates)
                notes.append(f'{machine}: cel mai mare raport diferență/dispersie este {ratio:.2f} '
                             f'pentru {variant}, {low["dataset"]} versus {high["dataset"]}. '
                             'Dispersia este rădăcina sumei varianțelor repetărilor, nu un interval de încredere. '
                             'Acest raport descriptiv nu dovedește un efect al valorilor de intrare.')
        elif name == 'dimensions':
            for form in ((10, 10, 10), (1000, 1000, 1000)):
                group = [r for r in local if tuple(int(r[k]) for k in ('n', 'm', 'r')) == form]
                if group:
                    best = min(group, key=seconds)
                    notes.append(f'{machine}, {shapes([form])}: minim observat {best["variant"]}, '
                                 f'{seconds(best)*1000:.4g} ms, CV {float(best["cv_percent"]):.1f}%.')
            pair = [r for r in local if r['variant'] == 'parallel_i' and
                    tuple(int(r[k]) for k in ('n', 'm', 'r')) in ((1000, 10, 1000), (10, 1000, 1000))]
            if len(pair) == 2:
                low, high = min(pair, key=seconds), max(pair, key=seconds)
                notes.append(f'{machine}: la același volum de 10 milioane de produse, parallel_i este '
                             f'{seconds(high)/seconds(low):.2f}× mai rapid pe '
                             f'{shapes([tuple(int(low[k]) for k in ("n", "m", "r"))])} '
                             'decât pe cealaltă orientare. Volumul singur nu explică timpul.')
        elif name == 'layout':
            for variant in ('parallel_i', 'collapse_ij'):
                group = [r for r in local if r['variant'] == variant]
                if len(group) == 2:
                    best = min(group, key=seconds)
                    notes.append(f'{machine}, {variant}: {best["layout"]} are minimul, '
                                 f'{seconds(best)*1000:.4g} ms.')
        else:
            candidates = [r for r in local if r['variant'] != 'seq']
            if not candidates:
                continue
            best = min(candidates, key=seconds)
            if name == 'allocation':
                detail = (f'Ti,Tj,Tk={best["threads_i"]},{best["threads_j"]},{best["threads_k"]}; '
                          f'i/j/k={schedule(best)}')
            elif name == 'schedules':
                detail = f'i/j/k={schedule(best)}; GP={best["gp"]}'
            else:
                detail = f'GP={best["gp"]}; speedup={float(best["speedup"]):.3g}×' if best.get('speedup') else f'GP={best["gp"]}'
            notes.append(f'{machine}: minim paralel observat {best["variant"]}, {detail}, '
                         f'{seconds(best)*1000:.4g} ms, CV {float(best["cv_percent"]):.1f}%. '
                         'Minimul se referă la configurațiile complete din acest panou, nu la toate dimensiunile.')
        if name in ('schedules', 'allocation'):
            winners = []
            for variant in sorted({r['variant'] for r in local if r['variant'] != 'seq'}):
                best = min((r for r in local if r['variant'] == variant), key=seconds)
                label = schedule(best)
                if name == 'allocation':
                    label = f"Ti,Tj,Tk={best['threads_i']},{best['threads_j']},{best['threads_k']}; {label}"
                winners.append(f"{variant}: {label}")
            notes.append(machine + ', minim per variantă: ' + '; '.join(winners) + '.')
    if not notes:
        return ''
    return '<span class="findings"><strong>Constatări din datele existente</strong>' + ''.join(
        f'<span>{escape(note)}</span>' for note in notes) + '</span>'


def seconds(row):
    return float(row['mean_seconds'])


def allocation_panels():
    panels = []
    groups = (("A · Politici uniforme", b.ALLOCATION_POLICIES[:3]),
              ("B · Politici mixte, prima comparație", b.ALLOCATION_POLICIES[3:5]),
              ("C · Politici mixte, a doua comparație", b.ALLOCATION_POLICIES[5:]))
    for title, policies in groups:
        panels.append(card(title, 'i / j / k: ' + '; '.join(' / '.join(p) for p in policies) + '. '
                           f'Forme: {shapes(b.ALLOCATION_SHAPES)}. GP=8. '
                           'Două niveluri: 8×1, 1×8, 4×2. Trei niveluri: 8×1×1, 1×1×8, 2×2×2. '
                           'Câte un grafic per formă; axa x grupează varianta și Ti,Tj,Tk.',
                           'Media în ms cu bare de dispersie; minimul per variantă, separat pentru fiecare gazdă.'))
    return '<span class="plan-grid">' + ''.join(panels) + '</span>'


def future_sections():
    args = b.parser().parse_args([])
    plan = b.build_plan(args, 4)
    counts = Counter(c.campaign for c in plan)
    # Illustrative machine with four available CPUs and explicit GP ceiling 8.
    total = sum(counts.values())
    hours = total * 300 / 3600
    intro = ('<section class="next-study"><h2>Următoarea colectare, plan de verificat</h2>'
             '<p>Cardurile de lângă grafice descriu datele cerute pentru următoarea colectare. '
             'Graficele existente și constatările lor provin din colectarea veche, cu limite de 3/30 s. '
             'Nu au fost executate benchmark-uri noi. Pentru noua colectare se va folosi un director separat.</p>'
             f'<p>Cu 4 CPU disponibile și plafonul GP=8, planul are {total} invocări per gazdă. '
             f'Dacă toate ar expira la 300 s, limita cumulată ar fi circa {hours:.0f} ore per gazdă. '
             'Cinci minute limitează o invocare, nu întreaga campanie. Recomand întâi un pilot cu un seed, '
             'apoi cele cinci seed-uri numai după verificarea duratelor.</p></section>')
    extra = '<section><h2>Aceleași setări pe dimensiuni diferite</h2>'
    extra += card('Punctul în care paralelizarea începe să ajute',
                  f'{shapes(b.SIZE_SWEEP_SHAPES)}; raport n:m:r fix 2:3:4, în ordine crescătoare după n×m×r. '
                  'seq, parallel_i, collapse_ij, nested_ij; GP=min(4, CPU disponibile); '
                  'static, B pe linii, random, seed-uri 1001–1005; o încălzire și 5 repetări; 300 s per invocare. '
                  'Două panouri per gazdă: timp în ms pe scară logaritmică și Tseq/Tpar, cu linia de referință 1.',
                  'Secvențialul poate câștiga la început. Vom identifica primul punct măsurat cu speedup peste 1, '
                  'fără a prezice un prag între puncte.')
    extra += card('Dimensiuni 10000 și costul memoriei',
                  f'{shapes(b.LARGE_SHAPES)}; seq, parallel_i, collapse_ij; GP=min(4, CPU disponibile), '
                  'static, B pe linii, random seed 1001; o încălzire și 5 repetări; 300 s per invocare. '
                  '10000×20×10000 are 2 miliarde de produse și circa 1,60 GB pentru matricile de bază, '
                  'inclusiv referința și copia logică B. 50×10000×80 are 40 milioane de produse și circa 16,9 MB.',
                  'Comparație separată: dimensiunea 10000 nu implică automat un volum mare. '
                  'Nu folosim reducere pe întreaga matrice pentru rezultatul de 100 milioane de celule.')
    extra += card('Atomic, reduction și critical',
                  f'{shapes([b.SYNCHRONIZATION_SHAPE])}; parallel_k, collapse_jk, collapse_ijk, nested_ijk; fiecare cu toate cele trei metode. '
                  'GP=8, static/dynamic:8/guided:8; B pe linii; seed 1001; 5 repetări după o încălzire; 300 s. '
                  'Pentru nested_ijk, echipele cerute sunt 2×2×2. Câte un panou per aranjament.',
                  'Cât costă protecția fiecărei contribuții față de reducere? Este un test al sincronizării pe '
                  'un produs mic, separat de măsurarea debitului pe matrici mari.')
    return intro, extra + '</section>'


def measured_size_view(summary, svg_renderer=None):
    import io
    import json
    from pathlib import Path
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import LogLocator, NullFormatter

    def form(row):
        return tuple(int(row[k]) for k in ('n', 'm', 'r'))

    rows = [r for r in summary if r['campaign'] == 'dimensions' and r['dataset'] == 'random'
            and r['layout'] == 'row' and r['schedule_i'] == 'static' and r['chunk_i'] == '0'
            and ((r['variant'] == 'seq' and r['gp'] == '1') or (r['variant'] != 'seq' and r['gp'] == '4'))]
    valid = [r for r in rows if r['status'] == 'OK' and r['mean_seconds']]
    if not valid:
        return ''
    times = [seconds(r)*1000 for r in valid]
    limits = (10**math.floor(math.log10(min(times))-.1), 10**math.ceil(math.log10(max(times))+.1))
    panels = []
    colors = plt.get_cmap('tab20')
    variant_order = tuple(b.LOOPS)
    for panel_index, machine in enumerate(sorted({r['machine'] for r in rows})):
        local = [r for r in rows if r['machine'] == machine]
        forms = sorted({form(r) for r in local}, key=lambda shape: (math.prod(shape), shape))
        variants = [v for v in variant_order if any(r['variant'] == v and r['status'] == 'OK' for r in local)]
        lookup = {(r['variant'], form(r)): r for r in local if r['status'] == 'OK' and r['mean_seconds']}
        with plt.rc_context({'font.size': 9, 'svg.fonttype': 'none', 'svg.hashsalt': 'hw2-size-comparison'}):
            figure, axis = plt.subplots(figsize=(11, 5.8))
            tooltip_data = {}
            for index, variant in enumerate(variants):
                values, point_labels = [], []
                for shape in forms:
                    row = lookup.get((variant, shape))
                    values.append(seconds(row)*1000 if row else math.nan)
                    point_labels.append((f'{machine} · {variant} · {shapes([shape])}\n'
                                         f'n×m×r={math.prod(shape):,}; GP={row["gp"]}; static; B row\n'
                                         f'{seconds(row)*1000:.8g} ms; CV={float(row["cv_percent"]):.1f}%') if row else '')
                line, = axis.plot(range(len(forms)), values, marker='o', markersize=3.5, linewidth=1.25,
                                  linestyle='--' if variant == 'seq' else '-',
                                  color='#202020' if variant == 'seq' else colors((list(range(0, 20, 2)) + list(range(1, 20, 2)))[index-1]), label=variant)
                gid = f'line2d_data_size_{index}'
                line.set_gid(gid)
                tooltip_data[gid] = dict(kind='line', unit='ms', points=list(zip(range(len(forms)), values)),
                                         point_labels=point_labels)
            axis.set(yscale='log', ylim=limits, ylabel='Mean milliseconds (log scale)',
                     xlabel='Matrix dimensions n×m×r, sorted by n×m×r',
                     title=f'{machine}: all variants, GP=4; seq GP=1 · static · B row')
            axis.set_xticks(range(len(forms)), ['×'.join(map(str, shape)) for shape in forms], rotation=30, ha='right')
            axis.yaxis.set_minor_locator(LogLocator(base=10, subs=(2, 5)))
            axis.yaxis.set_minor_formatter(NullFormatter())
            axis.grid(which='major', color='#dddddd', linewidth=.6)
            axis.grid(which='minor', axis='y', color='#eeeeee', linewidth=.4)
            axis.set_axisbelow(True)
            axis.legend(loc='upper left', ncol=3, fontsize=7.5, framealpha=.95)
            figure.tight_layout()
            buffer = io.StringIO()
            figure.savefig(buffer, format='svg', metadata={'Date': None, 'Description': json.dumps(tooltip_data)})
            plt.close(figure)
        svg = buffer.getvalue()
        if svg_renderer:
            svg = svg_renderer(Path('size-comparison.svg'), f'size{panel_index}-',
                               f'{machine}: time by matrix dimensions', svg_text=svg)
        else:
            svg = svg[svg.index('<svg'):]
        panels.append(f'<article class="size-panel"><span class="chart">'
                      f'<span class="directions"><span>{escape(machine)} · <b>↓</b> Timp mai mic = mai bine</span></span>'
                      + svg + '</span><p>Date existente, campania dimensions; toate variantele, B pe linii, '
                      'static fără chunk explicit, random, 5 seed-uri × 5 repetări după o încălzire. '
                      'seq la GP=1; variantele paralele la GP=4. Limitele vechi sunt 3/30 s. '
                      'Aceeași scară verticală pe ambele gazde. Grupurile incomplete apar ca întreruperi ale liniilor. '
                      'Hover pe linie sau legendă evidențiază varianta; tooltip-ul include timpul, forma și CV.</p></article>')
    return ('<section><h2>Dimensiunea schimbă avantajul paralelizării</h2><p>Timpii medii pentru toate formele '
            'deja măsurate, în ordine crescătoare după n×m×r. La volume egale ordonăm după n, m, r. '
            'Axa x este categorială, nu proporțională cu volumul de lucru. '
            'O linie mai jos indică un timp mai mic.</p>' + ''.join(panels)
            + '<p class="findings">În datele existente, seq are avantaj pe cubul de 10, iar paralelizarea '
            'ajută pe unele forme mai mari. Formele dreptunghiulare cu același volum pot avea timpi diferiți. '
            'Ordinea după volum nu izolează efectul formei; noua secvență cu raport fix 2:3:4 va compara '
            'dimensiunile fără schimbarea proporțiilor.</p></section>')
