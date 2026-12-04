"""Check planned comparisons and annotations against the saved measurements."""
import csv
import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import benchmark as b
import report_planning as p


class PlanningTests(unittest.TestCase):
    def test_allocation_covers_policies_and_shapes_at_equal_budget(self):
        plan = b.build_plan(b.parser().parse_args(['--series', '1']), 4)
        allocation = [c for c in plan if c.campaign == 'allocation' and c.variant != 'seq']
        self.assertEqual(set(b.ALLOCATION_SHAPES), {(c.n, c.m, c.r) for c in allocation})
        for variant in b.VARIANTS[7:]:
            rows = [c for c in allocation if c.variant == variant]
            for shape in b.ALLOCATION_SHAPES:
                local = [c for c in rows if (c.n, c.m, c.r) == shape]
                self.assertEqual(3 * 7, len(local))
                self.assertEqual(set(b.ALLOCATION_POLICIES),
                                 {tuple(dict(c.overrides)[q] for q in 'ijk') for c in local})
                for c in local:
                    product = 1
                    for loop in b.LOOPS[variant]:
                        product *= c.threads[loop]
                    self.assertEqual(product, 8)

    def test_size_sweep_holds_other_factors_constant_and_geometry_holds_work_constant(self):
        plan = b.build_plan(b.parser().parse_args(['--series', '1']), 4)
        rows = [c for c in plan if c.campaign == 'size_sweep']
        expected = {(c.variant, c.budget, c.schedule, c.layout, c.dataset, c.seed) for c in rows}
        for shape in b.SIZE_SWEEP_SHAPES:
            self.assertEqual(expected, {(c.variant, c.budget, c.schedule, c.layout, c.dataset, c.seed)
                                       for c in rows if (c.n, c.m, c.r) == shape})
            n, m, r = shape
            self.assertEqual(n * 3, m * 2)
            self.assertEqual(n * 4, r * 2)
        self.assertEqual({38_400_000}, {n*m*r for n, m, r in b.GEOMETRY_SHAPES})

    def test_planned_dimensions_are_multiples_of_ten(self):
        for profile in ('study', 'smoke'):
            plan = b.build_plan(b.parser().parse_args(['--profile', profile, '--series', '1']), 4)
            for config in plan:
                self.assertTrue(all(dimension % 10 == 0 for dimension in (config.n, config.m, config.r)), config)
        self.assertEqual(list(b.SIZE_SWEEP_SHAPES),
                         sorted(b.SIZE_SWEEP_SHAPES, key=lambda shape: shape[0]*shape[1]*shape[2]))

    def test_measured_size_view_includes_rectangles_in_work_order(self):
        import re
        import xml.etree.ElementTree as ET
        with (ROOT/'results/summary.csv').open() as stream:
            summary = list(csv.DictReader(stream))
        result = p.measured_size_view(summary)
        for svg in re.findall(r'<svg\b.*?</svg>', result, re.S):
            root = ET.fromstring(svg)
            labels = [node.text for node in root.iter() if node.tag.endswith('text')
                      and re.fullmatch(r'\d+×\d+×\d+', node.text or '')]
            forms = [tuple(map(int, label.split('×'))) for label in labels]
            expected = {tuple(int(row[k]) for k in ('n', 'm', 'r')) for row in summary
                        if row['campaign'] == 'dimensions' and row['status'] == 'OK'
                        and row['dataset'] == 'random' and row['variant'] == 'seq'}
            self.assertEqual(expected, set(forms))
            self.assertGreater(len(forms), 3)
            self.assertEqual(forms, sorted(forms, key=lambda shape: (shape[0]*shape[1]*shape[2], shape)))
        intro, future = p.future_sections()
        self.assertNotIn('Sugestie opțională', future)
        self.assertNotIn('Cost complet al transpunerii', future)

    def test_size_chart_has_hover_series_and_tooltips_with_correct_values(self):
        import json
        import re
        import xml.etree.ElementTree as ET
        from export_report import interactive_svg
        with (ROOT/'results/summary.csv').open() as stream:
            summary = list(csv.DictReader(stream))
        result = p.measured_size_view(summary, interactive_svg)
        for svg in re.findall(r'<svg\b.*?</svg>', result, re.S):
            root = ET.fromstring(svg)
            series = [node for node in root.iter() if node.get('data-points')]
            machine = json.loads(series[0].get('data-points'))[0]['text'].split(' · ')[0]
            expected_variants = {r['variant'] for r in summary if r['machine'] == machine
                                 and r['campaign'] == 'dimensions' and r['dataset'] == 'random'
                                 and r['status'] == 'OK' and r['layout'] == 'row'
                                 and ((r['variant'] == 'seq' and r['gp'] == '1')
                                      or (r['variant'] != 'seq' and r['gp'] == '4'))}
            self.assertEqual(expected_variants, {node.get('data-series') for node in series})
            self.assertIn('Mean milliseconds (log scale)', ''.join(root.itertext()))
            self.assertIn('seq', {node.get('data-series') for node in series})
            self.assertTrue(any(node.get('class') == 'line-hit' for node in root.iter()))
            for node in series:
                points = json.loads(node.get('data-points'))
                expected = [r for r in summary if r['campaign'] == 'dimensions' and r['dataset'] == 'random'
                            and r['status'] == 'OK' and r['layout'] == 'row' and r['variant'] == node.get('data-series')]
                for point in points:
                    match = next(r for r in expected if point['text'].startswith(r['machine']+' ·')
                                 and f"{r['n']}×{r['m']}×{r['r']}\n" in point['text'])
                    self.assertIn(f"{float(match['mean_seconds'])*1000:.8g} ms", point['text'])

    @unittest.skipUnless(importlib.util.find_spec('matplotlib'), 'requires Matplotlib')
    def test_expanded_allocation_keeps_all_policies_in_one_panel_per_shape(self):
        import analyze
        rows = []
        for form in b.ALLOCATION_SHAPES:
            for index, setting in enumerate(b.ALLOCATION_POLICIES):
                row = dict(machine='test', campaign='allocation', n=form[0], m=form[1], r=form[2],
                           variant='nested_ijk_reduction', threads_i=2, threads_j=2, threads_k=2,
                           gp=8, dataset='random', status='OK', mean_seconds=.01*(index+1), stdev_seconds=.0001)
                for loop, policy in zip('ijk', setting):
                    kind, _, chunk = policy.partition(':')
                    row['schedule_'+loop] = kind
                    row['chunk_'+loop] = int(chunk) if chunk else 0
                rows.append(row)
        with tempfile.TemporaryDirectory() as folder:
            generated = analyze.charts(rows, {'test': {}}, Path(folder))
            self.assertEqual(len(b.ALLOCATION_SHAPES), len(generated))
            import xml.etree.ElementTree as ET
            import json
            for form in b.ALLOCATION_SHAPES:
                name = 'allocation_' + 'x'.join(map(str, form)) + '_combined'
                self.assertIn(name, generated)
                root = ET.fromstring((Path(folder)/(name+'.svg')).read_text())
                data = json.loads(root.find('.//{http://purl.org/dc/elements/1.1/}description').text)
                bars = [v for k, v in data.items() if k.startswith('patch_data_')]
                self.assertEqual(len(b.ALLOCATION_POLICIES), len(bars))
                self.assertEqual(sorted(.01*(i+1)*1000 for i in range(len(b.ALLOCATION_POLICIES))),
                                 sorted(bar['value'] for bar in bars))

    def test_export_preserves_historical_winners_and_separates_plans(self):
        from export_report import export_report
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / 'report.md'
            source.write_text(f'# Test\n\n## Dimensions\n\n![Dimensions]({ROOT}/figures/study/dimensions.png)\n')
            source.with_name('summary.csv').write_bytes((ROOT/'results/summary.csv').read_bytes())
            result = export_report(source).read_text()
            self.assertIn('Planificat · fără măsurători noi', result)
            self.assertIn('300 s per invocare', result)
            self.assertIn('Constatări din datele existente', result)
            self.assertIn('Dimensiunea schimbă avantajul paralelizării', result)
            # The historical first column is 10³, whose winning variant is seq.
            import xml.etree.ElementTree as ET
            import re
            svgs = re.findall(r'<svg\b.*?</svg>', result, re.S)
            root = ET.fromstring(svgs[0])
            winners = [node for node in root.iter() if node.get('class') == 'column-best'
                       and node.get('data-column') == '0']
            self.assertEqual({'seq'}, {node.get('data-variant') for node in winners})
            with (ROOT/'results/summary.csv').open() as stream:
                machine_count = len({row['machine'] for row in csv.DictReader(stream)})
            self.assertEqual(machine_count, len(winners))


if __name__ == '__main__':
    unittest.main()
