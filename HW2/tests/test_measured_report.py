"""Verify report coverage and completion checks without running benchmarks."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from dataclasses import asdict

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import benchmark as b
from measured_report import validate_machine


class CompletedReportTests(unittest.TestCase):
    def test_completion_requires_every_planned_seed_and_verified_repeat(self):
        plan = [asdict(b.Config('size_sweep', 20, 30, 40, 'parallel_i', seed=s))
                for s in (1001, 1002)]
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            (folder/'plan.json').write_text(json.dumps(plan))
            (folder/'metadata.json').write_text(json.dumps(dict(
                plan_sha256=b.digest(plan), configurations=2, settings=dict(repeats=5))))
            rows = [dict(config_id=b.Config(**c).id, repeat=i, status='OK', verified=True)
                    for c in plan for i in range(5)]
            def save():
                (folder/'runs.jsonl').write_text('\n'.join(map(json.dumps, rows)))
            save()
            validate_machine(folder)
            missing = rows.pop()
            save()
            with self.assertRaises(ValueError):
                validate_machine(folder)
            rows.append(missing)
            rows[0]['verified'] = False
            save()
            with self.assertRaises(ValueError):
                validate_machine(folder)

    def test_consolidated_plan_preserves_per_configuration_repeats(self):
        plan = [asdict(b.Config('threads', 100, 100, 100, 'parallel_i', budget=gp))
                for gp in (1, 2)]
        counts = {b.Config(**c).id: repeats for c, repeats in zip(plan, (5, 3))}
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            (folder/'plan.json').write_text(json.dumps(plan))
            (folder/'metadata.json').write_text(json.dumps(dict(
                plan_sha256=b.digest(plan), configurations=2, settings=dict(repeats=5),
                repeats_by_config=counts)))
            rows = [dict(config_id=cid, repeat=i, status='OK', verified=True)
                    for cid, repeats in counts.items() for i in range(repeats)]
            (folder/'runs.jsonl').write_text('\n'.join(map(json.dumps, rows)))
            validate_machine(folder)
            rows.pop()
            (folder/'runs.jsonl').write_text('\n'.join(map(json.dumps, rows)))
            with self.assertRaises(ValueError):
                validate_machine(folder)

    def test_export_contains_results_for_every_planned_comparison(self):
        report = (ROOT/'report.html').read_text()
        for obsolete in ('Planificat · fără măsurători noi', 'Următoarea colectare',
                         'Limitele vechi sunt 3/30 s', 'cubul de 10,'):
            self.assertNotIn(obsolete, report)
        for required in ('800×1200×1600', '100×2400×160',
                         '10000×20×10000', 'dynamic:8 / dynamic:8 / dynamic:8',
                         'parallel_k', 'collapse_jk',
                         'collapse_ijk', 'nested_ijk',
                         'line-hit', 'data-points', 'column-best'):
            self.assertIn(required, report)
        manifest = json.loads((ROOT/'results/report-data.json').read_text())
        self.assertEqual(['HP-Laptop', 'victus'], manifest['machines'])
        self.assertGreaterEqual(manifest['records'], 45230)
        self.assertIn(f"{manifest.get('verified_samples', 45230):,}", report)
        self.assertNotIn('class="machine-panel empty-machine"', report)
        self.assertEqual(16, report.count('class="machine-comparison '))
        self.assertIn('victus1-', report)

    def test_combined_allocation_keeps_every_measurement(self):
        import csv
        import xml.etree.ElementTree as ET
        with (ROOT/'results/summary.csv').open() as stream:
            rows = list(csv.DictReader(stream))
        for dimensions in ('20x1200x40', '100x2400x160'):
            for machine in ('HP-Laptop', 'victus'):
                path = ROOT/'figures/study-completed'/machine/f'allocation_{dimensions}_combined.svg'
                root = ET.fromstring(path.read_text())
                data = json.loads(root.find('.//{http://purl.org/dc/elements/1.1/}description').text)
                bars = [v for k, v in data.items() if k.startswith('patch_data_')]
                expected = [r for r in rows if r['machine'] == machine and r['campaign'] == 'allocation'
                            and r['n'] == dimensions.split('x')[0] and r['dataset'] == 'random' and r['variant'] != 'seq']
                self.assertEqual(sorted(float(r['mean_seconds'])*1000 for r in expected),
                                 sorted(bar['value'] for bar in bars))
                counts = {}
                for bar in bars:
                    counts[bar['category']] = counts.get(bar['category'], 0) + 1
                self.assertTrue(all(count == 7 for count in counts.values()))
                self.assertTrue(all('i,j,k=' in category for category in counts))

    def test_combined_synchronization_keeps_every_measurement(self):
        import csv
        import xml.etree.ElementTree as ET
        with (ROOT/'results/summary.csv').open() as stream:
            rows = list(csv.DictReader(stream))
        for machine in ('HP-Laptop', 'victus'):
            path = ROOT/'figures/study-completed'/machine/'synchronization_combined.svg'
            root = ET.fromstring(path.read_text())
            data = json.loads(root.find('.//{http://purl.org/dc/elements/1.1/}description').text)
            bars = [v for k, v in data.items() if k.startswith('patch_data_')]
            expected = [r for r in rows if r['machine'] == machine
                        and r['campaign'] == 'synchronization' and r['variant'] != 'seq']
            self.assertEqual(sorted(float(r['mean_seconds'])*1000 for r in expected),
                             sorted(bar['value'] for bar in bars))
            counts = {}
            for bar in bars:
                counts[bar['category']] = counts.get(bar['category'], 0) + 1
            self.assertEqual(12, len(counts))
            self.assertTrue(all(count == 3 for count in counts.values()))

    def test_paired_charts_share_vertical_and_color_scales(self):
        import xml.etree.ElementTree as ET
        folders = ROOT/'figures/study-completed'
        paths = sorted((folders/'HP-Laptop').glob('*.svg'))
        self.assertEqual(16, len(paths))
        for path in paths:
            with self.subTest(chart=path.stem):
                scales = []
                for machine in ('HP-Laptop', 'victus'):
                    root = ET.fromstring((folders/machine/path.name).read_text())
                    description = root.find('.//{http://purl.org/dc/elements/1.1/}description')
                    scales.append(json.loads(description.text)['_axes'])
                if path.stem in ('dimensions', 'schedules'):
                    self.assertEqual([1, 2], [len(axes) for axes in scales])
                    self.assertEqual(scales[0][0], scales[1][0])
                else:
                    self.assertEqual(scales[0], scales[1])


if __name__ == '__main__':
    unittest.main()
