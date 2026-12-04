"""Keep incomplete supplemental seed groups out of report rankings."""
import json
from dataclasses import asdict
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import benchmark as b
from measured_report import aggregate_report_data


class SupplementalReportTests(unittest.TestCase):
    def test_waits_for_all_seeds_and_preserves_original_data(self):
        with tempfile.TemporaryDirectory() as temporary:
            source, extra = [Path(temporary)/name for name in ('original', 'additional')]
            base_plan = [b.Config('dimensions', 10, 10, 10, 'seq', budget=1, seed=s) for s in (1001, 1002)]
            extra_plan = [b.Config('dimensions', 10, 10, 10, 'parallel_k_atomic', seed=s) for s in (1001, 1002)]
            def write_metadata(folder, plan, repeats):
                folder.mkdir(parents=True)
                (folder/'plan.json').write_text(json.dumps([asdict(c) for c in plan]))
                (folder/'metadata.json').write_text(json.dumps(dict(
                    hostname='test', source_sha256='same-kernel', openmp_environment={},
                    plan_sha256=b.digest([asdict(c) for c in plan]), configurations=len(plan),
                    settings=dict(repeats=repeats, warmups=1, timeout=300, large_timeout=300))))
            def record(config, repeat, seconds):
                return dict(machine='test', campaign=config.campaign, n=10, m=10, r=10,
                            variant=config.variant, config_id=config.id, seed=config.seed,
                            repeat=repeat, seconds=seconds, verified=True, status='OK',
                            layout='row', dataset='random', gp=1 if config.variant=='seq' else 4,
                            threads_i=1, threads_j=1, threads_k=1 if config.variant=='seq' else 4,
                            schedule_i='static', schedule_j='static', schedule_k='static',
                            chunk_i=0, chunk_j=0, chunk_k=0, minor_faults=0, major_faults=0)
            write_metadata(source/'test', base_plan, 5)
            write_metadata(extra/'test', extra_plan, 3)
            path=extra/'test/metadata.json'
            info=json.loads(path.read_text())
            info['repeats_by_config']={extra_plan[0].id:5, extra_plan[1].id:3}
            path.write_text(json.dumps(info))
            original=''.join(json.dumps(record(c,i,.01))+'\n' for c in base_plan for i in range(5))
            (source/'test/runs.jsonl').write_text(original)
            samples=[record(c,i,.02+(c.seed-1001)*.01) for c in extra_plan for i in range(5 if c.seed==1001 else 3)]
            raw_path=extra/'test/runs.jsonl'
            raw_path.write_text(''.join(json.dumps(r)+'\n' for r in samples[:-1]))
            _,_,summary,_,manifest=aggregate_report_data(source,['test'],[extra])
            self.assertEqual({'seq'}, {r['variant'] for r in summary})
            self.assertEqual(0,manifest[0]['included_configurations'])
            raw_path.write_text(''.join(json.dumps(r)+'\n' for r in samples))
            _,_,summary,_,manifest=aggregate_report_data(source,['test'],[extra])
            measured=next(r for r in summary if r['variant']=='parallel_k_atomic')
            self.assertEqual(2,measured['series_expected'])
            self.assertEqual(8,measured['samples'])
            self.assertEqual((3,5),(measured['repeats_min'],measured['repeats_max']))
            self.assertAlmostEqual(.025,measured['mean_seconds'])
            self.assertEqual(2,manifest[0]['included_configurations'])
            self.assertEqual(original,(source/'test/runs.jsonl').read_text())
            # Inactive measurements stay on disk but cannot enter the active comparison.
            info['active_config_ids']=[extra_plan[1].id]
            path.write_text(json.dumps(info))
            saved=raw_path.read_text()
            _,_,summary,_,manifest=aggregate_report_data(source,['test'],[extra])
            measured=next(r for r in summary if r['variant']=='parallel_k_atomic')
            self.assertEqual(1,measured['series_expected'])
            self.assertEqual(3,measured['samples'])
            self.assertAlmostEqual(.03,measured['mean_seconds'])
            self.assertEqual(1,manifest[0]['planned_configurations'])
            self.assertEqual(saved,raw_path.read_text())


if __name__ == '__main__':
    unittest.main()
