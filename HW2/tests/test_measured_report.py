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

    def test_export_contains_results_for_every_planned_comparison(self):
        report = (ROOT/'results/study/report.html').read_text()
        for obsolete in ('Planificat · fără măsurători noi', 'Următoarea colectare',
                         'Limitele vechi sunt 3/30 s', 'cubul de 10,'):
            self.assertNotIn(obsolete, report)
        for required in ('800×1200×1600', '38,400,000',
                         '10000×20×10000', 'dynamic:8 / dynamic:8 / dynamic:8',
                         'Sincronizare, parallel_k', 'Sincronizare, collapse_jk',
                         'Sincronizare, collapse_ijk', 'Sincronizare, nested_ijk',
                         'line-hit', 'data-points', 'column-best'):
            self.assertIn(required, report)
        manifest = json.loads((ROOT/'results/study/report-data.json').read_text())
        self.assertEqual(['HP-Laptop', 'victus'], manifest['machines'])
        self.assertGreaterEqual(manifest['records'], 45230)
        self.assertIn(f"{manifest.get('verified_samples', 45230):,}", report)
        self.assertNotIn('class="machine-panel empty-machine"', report)
        self.assertEqual(23, report.count('class="machine-comparison '))
        self.assertIn('victus1-', report)

    def test_paired_charts_share_vertical_and_color_scales(self):
        import xml.etree.ElementTree as ET
        folders = ROOT/'figures/study-completed'
        paths = sorted((folders/'HP-Laptop').glob('*.svg'))
        self.assertEqual(23, len(paths))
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
