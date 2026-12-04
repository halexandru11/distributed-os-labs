"""Verify in-place collection using mocked kernel calls, never benchmarks."""
import json
from dataclasses import asdict
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import benchmark as b


class CompletionTests(unittest.TestCase):
    def test_default_sync_collection_uses_unified_folder(self):
        args = b.parser().parse_args(["--profile", "sync-extension", "--collect-only", "--max-threads", "8"])
        self.assertEqual(args.output, ROOT/'results')
        self.assertEqual(args.source_plan, args.output/b.socket.gethostname()/'plan.json')
        self.assertTrue(args.complete_missing)
        self.assertTrue(args.collect_only)
        self.assertEqual(args.repeats, 3)
        self.assertEqual(args.max_threads, 8)

    def test_collection_adds_only_missing_runs_and_resumes_without_rerunning(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)/'victus'
            folder.mkdir()
            original = b.Config('threads', 100, 100, 100, 'collapse_ijk_reduction', seed=1001)
            plan = [asdict(original)]
            args = b.parser().parse_args([
                '--profile', 'sync-extension', '--complete-missing', '--collect-only',
                '--output', temporary, '--source-plan', str(folder/'plan.json')])
            environment = dict(b.os.environ, OMP_WAIT_POLICY='PASSIVE', OMP_DYNAMIC='FALSE', OMP_PROC_BIND='FALSE')
            info = dict(hostname='victus', source_sha256='same-kernel', benchmark_sha256='old',
                        openmp_environment=environment, configurations=1, plan_sha256=b.digest(plan),
                        settings=dict(repeats=5, warmups=1, timeout=300, large_timeout=300))
            (folder/'plan.json').write_text(json.dumps(plan))
            (folder/'metadata.json').write_text(json.dumps(info))
            def records(config, repeats):
                return [dict(config_id=config.id, machine='victus', variant=config.variant,
                             status='OK', verified=True, repeat=i, wall_seconds=1)
                        for i in range(repeats)]
            old = records(original, 5)
            (folder/'runs.jsonl').write_text(''.join(json.dumps(row)+'\n' for row in old))
            current = dict(info, benchmark_sha256='new', settings=dict(info['settings'], repeats=3))
            calls = []
            def kernel(config, invocation, environment):
                calls.append((config.id, invocation.repeats))
                return records(config, invocation.repeats)
            with patch.object(b.socket, 'gethostname', return_value='victus'), \
                 patch.object(b, 'metadata', return_value=current), \
                 patch.object(b.subprocess, 'run'), patch.object(b, 'Progress'), \
                 patch.object(b, 'run_configuration', side_effect=kernel):
                b.collect(args)
                self.assertEqual(len(calls), 2)
                self.assertTrue(all(repeats == 3 for _, repeats in calls))
                b.collect(args)
                self.assertEqual(len(calls), 2)
            saved = [json.loads(line) for line in (folder/'runs.jsonl').read_text().splitlines()]
            self.assertEqual(saved[:5], old)
            self.assertEqual(len(saved), 11)
            merged = json.loads((folder/'metadata.json').read_text())
            self.assertEqual(merged['configurations'], 3)
            self.assertEqual(merged['repeats_by_config'][original.id], 5)
            self.assertEqual(merged['plan_sha256'], b.digest(json.loads((folder/'plan.json').read_text())))
            before = (folder/'plan.json').read_bytes()
            with self.assertRaisesRegex(ValueError, 'source_sha256'):
                b.prepare_completion(folder, [], dict(current, source_sha256='other-kernel'), 3)
            self.assertEqual((folder/'plan.json').read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
