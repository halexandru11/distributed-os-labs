import argparse
from dataclasses import asdict
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import benchmark as b


class PlanTests(unittest.TestCase):
    def args(self, *options):
        return b.parser().parse_args(options)

    def test_study_covers_required_axes_without_duplicate_configs(self):
        args = self.args()
        plan = b.build_plan(args, 4)
        self.assertEqual(len(plan), len({config.id for config in plan}))
        self.assertEqual(set(b.VARIANTS + b.SYNC_VARIANTS), {config.variant for config in plan})
        self.assertEqual(set(range(1, 9)), {config.budget for config in plan if config.campaign == "threads"})
        dimensions = [config for config in plan if config.campaign == "dimensions"]
        self.assertEqual(set(b.SHAPES), {(c.n, c.m, c.r) for c in dimensions})
        self.assertEqual({1001, 1002, 1003, 1004, 1005}, {c.seed for c in dimensions if c.dataset == "random"})
        self.assertEqual({"random", "zeros", "max"}, {c.dataset for c in dimensions})
        self.assertEqual(set(b.SCHEDULES), {c.schedule for c in plan if c.campaign == "schedules"})
        for config in plan:
            if config.campaign == "allocation" and config.variant != "seq":
                product = 1
                for loop in b.LOOPS[config.variant]:
                    product *= config.threads[loop]
                self.assertEqual(product, 8)

    def test_synchronization_is_limited_to_four_arrangements(self):
        plan = b.build_plan(self.args(), 4)
        comparison = [c for c in plan if c.campaign == "synchronization" and c.variant != "seq"]
        self.assertEqual(set(b.SYNC_VARIANTS), {c.variant for c in comparison})
        for config in plan:
            if config.campaign != "synchronization":
                self.assertFalse(config.variant.endswith(("_atomic", "_critical")))
        for arrangement in b.COMPARISON_ARRANGEMENTS:
            settings = [{b.replace(c, variant=arrangement) for c in comparison
                         if c.variant == f"{arrangement}_{method}"}
                        for method in ("atomic", "reduction", "critical")]
            self.assertEqual(settings[0], settings[1])
            self.assertEqual(settings[1], settings[2])

    def test_large_and_uneven_shapes(self):
        plan = b.build_plan(self.args(), 4)
        large = [c for c in plan if c.campaign == "dimensions_large"]
        self.assertEqual({(10000, 20, 10000), (50, 10000, 80)},
                         {(c.n, c.m, c.r) for c in large})
        self.assertEqual({"seq", "parallel_i", "collapse_ij"}, {c.variant for c in large})
        self.assertEqual(2, sum(n == m == r for n, m, r in b.SHAPES))
        for config in plan:
            baseline = b.replace(config, variant="seq", budget=1, schedule="static", threads=(), overrides=())
            self.assertIn(baseline, plan)

    def test_full_profile_is_cartesian_and_has_measured_baselines(self):
        args = self.args("--profile", "full", "--max-threads", "2", "--series", "1",
                         "--shapes", "2x3x4", "--schedules", "static", "guided:2", "--layouts", "row")
        plan = b.build_plan(args, 4)
        self.assertEqual(len(plan), 12*2*2*3 + 3)
        for config in plan:
            baseline = b.replace(config, variant="seq", budget=1, schedule="static", threads=(), overrides=())
            self.assertIn(baseline, plan)

    def test_sync_extension_clones_only_frozen_reductions(self):
        args = self.args("--profile", "sync-extension")
        plan = b.build_plan(args, 4)
        self.assertEqual(len(plan), 560)
        self.assertEqual(dict(b.Counter(c.campaign for c in plan)),
                         dict(dimensions=104, threads=96, schedules=84, layout=24, allocation=252))
        source = json.loads(b.SYNC_SOURCE.read_text())
        expected = []
        for row in source:
            if row["campaign"] in b.SYNC_CAMPAIGNS and row["variant"] in {
                    f"{name}_reduction" for name in b.COMPARISON_ARRANGEMENTS}:
                for method in ("atomic", "critical"):
                    expected.append(dict(row, variant=row["variant"].removesuffix("reduction") + method))
        expected = [row for row in expected if b.selected_sync_config(b.config_from_dict(row))]
        self.assertEqual(json.loads(json.dumps([asdict(c) for c in plan])), expected)
        self.assertEqual(args.repeats, 3)
        self.assertEqual(self.args().repeats, 5)
        self.assertEqual(len(plan), len({c.id for c in plan}))
        self.assertFalse({c.id for c in plan} & {b.digest(row)[:20] for row in source
                                                if row["variant"].endswith("_reduction")})
        self.assertEqual(b.build_plan(args, 4), b.build_plan(args, 128))

    def test_sync_extension_preserves_host_budgets_unless_explicitly_capped(self):
        source = json.loads(b.SYNC_SOURCE.read_text())
        extra = [dict(row, budget=budget) for row in source
                 if row["campaign"] == "threads" and row["budget"] == 1
                 for budget in range(9, 33)]
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "plan.json"
            path.write_text(json.dumps(source + extra))
            args = self.args("--profile", "sync-extension", "--source-plan", str(path))
            self.assertEqual(len(b.build_plan(args, 16)), 848)
            args.max_threads = 8
            capped = b.build_plan(args, 16)
            self.assertEqual(len(capped), 560)
            self.assertEqual({c.budget for c in capped if c.campaign == "allocation"}, {8})
            self.assertEqual({c.budget for c in capped if c.campaign == "dimensions"}, {4})

    def test_repeat_migration_preserves_completed_five_repeat_configs(self):
        plan = [b.Config("test", 1, 2, 3, "parallel_k_atomic", seed=seed) for seed in range(4)]
        settings = dict(profile="sync-extension", repeats=5, warmups=1)
        previous = dict(settings=settings, benchmark_sha256="old", source_sha256="kernel",
                        plan_sha256="plan", openmp_environment={}, supplemental_source_sha256="source")
        current = dict(previous, settings=dict(settings, repeats=3), benchmark_sha256="new")
        rows = [dict(config_id=plan[0].id, status="OK") for _ in range(5)]
        rows += [dict(config_id=plan[1].id, status="TIMEOUT")]
        rows += [dict(config_id=plan[2].id, status="OK") for _ in range(2)]
        migrated = b.migrate_repeats(previous, current, plan, rows)
        self.assertEqual(list(migrated["repeats_by_config"].values()), [5, 5, 3, 3])
        self.assertEqual(b.completed_configs(plan, rows, migrated["repeats_by_config"]),
                         {plan[0].id, plan[1].id})
        rows += [dict(config_id=plan[3].id, status="OK") for _ in range(3)]
        self.assertEqual(b.completed_configs(plan, rows, migrated["repeats_by_config"]),
                         {plan[0].id, plan[1].id, plan[3].id})
        with self.assertRaises(ValueError):
            b.migrate_repeats(previous, dict(current, plan_sha256="changed"), plan, rows)
        with self.assertRaises(ValueError):
            b.migrate_repeats(previous, dict(current, settings=dict(settings, repeats=3, warmups=0)), plan, rows)

    def test_timeout_is_distinct_from_a_timing(self):
        args = self.args("--timeout", "0.000001", "--large-timeout", "0.000001")
        config = b.Config("test", 1000, 1000, 1000, "parallel_k")
        with patch.object(b.subprocess, "run", side_effect=b.subprocess.TimeoutExpired("matmul", 0.000001)):
            records = b.run_configuration(config, args, dict(b.os.environ, OMP_WAIT_POLICY="PASSIVE"))
        self.assertEqual(records[-1]["status"], "TIMEOUT")
        self.assertNotIn("seconds", records[-1])


class ProgressTests(unittest.TestCase):
    def test_resume_counts_and_active_wall_time(self):
        args = b.parser().parse_args([])
        first = b.Config("test", 10, 20, 30, "seq")
        second = b.replace(first, seed=1002)
        rows = [dict(config_id=first.id, status="OK", wall_seconds=12) for _ in range(5)]
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            progress = b.Progress(folder, [first, second], rows, {first.id}, args)
            progress.begin(second)
            progress.current_start -= 20
            progress.emit()
            report = json.loads((folder / "progress.json").read_text())
            self.assertEqual(report["completed_configurations"], 1)
            self.assertEqual(report["verified_samples"], 5)
            self.assertEqual(report["per_campaign"]["test"], {"total": 2, "completed": 1})
            self.assertGreaterEqual(report["current_elapsed_seconds"], 20)
            self.assertGreaterEqual(report["eta_remaining_seconds"], 10)
            self.assertEqual(report["eta_uncertainty"], "uncalibrated")
            self.assertFalse((folder / "progress.json.tmp").exists())
            progress.complete(second, [dict(status="TIMEOUT", wall_seconds=300)])
            report = json.loads((folder / "progress.json").read_text())
            self.assertEqual(report["timeouts"], 1)
            self.assertEqual(report["completed_configurations"], 2)
            self.assertEqual(report["eta_remaining_seconds"], 0)
            progress.log.close()


@unittest.skipUnless(importlib.util.find_spec("matplotlib"), "analysis tests require Matplotlib")
class AggregationTests(unittest.TestCase):
    def test_partial_seed_is_excluded_and_seed_means_have_equal_weight(self):
        import analyze
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            machine = folder / "test-machine"
            machine.mkdir()
            info = {"hostname": "test-machine", "settings": {"repeats": 2}}
            (machine / "metadata.json").write_text(json.dumps(info))
            records = []
            base = dict(machine="test-machine", campaign="test", n=1,m=1,r=1,
                        layout="row",dataset="random",gp=1,threads_i=1,threads_j=1,threads_k=1,
                        schedule_i="static",chunk_i=0,schedule_j="static",chunk_j=0,schedule_k="static",chunk_k=0,
                        status="OK", minor_faults=0,major_faults=0)
            for variant, seeds in (("seq", [(2, 4), (4, 6)]), ("parallel_i", [(1, 2), (2,)])):
                for seed, times in enumerate(seeds, 1):
                    config_id = f"{variant}-{seed}"
                    for repeat, seconds in enumerate(times):
                        records.append(dict(base, variant=variant,config_id=config_id,seed=seed,repeat=repeat,seconds=seconds))
                    if len(times) != 2:
                        records.append(dict(base, variant=variant,config_id=config_id,seed=seed,repeat=-1,status="TIMEOUT"))
            (machine / "runs.jsonl").write_text("\n".join(json.dumps(row) for row in records))
            _, _, summary, failures = analyze.aggregate(folder)
            seq = next(row for row in summary if row["variant"] == "seq")
            parallel = next(row for row in summary if row["variant"] == "parallel_i")
            self.assertEqual(seq["mean_seconds"], 4)
            self.assertEqual(parallel["mean_seconds"], 1.5)
            self.assertEqual(parallel["samples"], 2)
            self.assertEqual(parallel["status"], "PARTIAL")
            self.assertNotIn("speedup", parallel)
            self.assertEqual(len(failures), 1)

    def test_python_budget_allocator_agrees_with_c(self):
        import analyze
        import subprocess
        for variant in b.VARIANTS:
            for budget in (1, 4, 7, 8, 12, 32):
                output = subprocess.check_output(
                    [str(ROOT/"matmul"), "--variant", variant, "--budget", str(budget),
                     "--n", "1", "--m", "1", "--r", "1", "--repeats", "1", "--warmups", "0"],
                    text=True, env=dict(b.os.environ, OMP_WAIT_POLICY="PASSIVE"))
                result = json.loads(output)
                self.assertEqual(analyze.balanced_threads(variant, budget),
                                 tuple(result["threads_"+loop] for loop in "ijk"))


if __name__ == "__main__":
    unittest.main()
