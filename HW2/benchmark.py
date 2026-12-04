#!/usr/bin/env python3
"""Reproducible OpenMP experiments. Collection uses only Python's standard library.

The study profile varies one factor at a time; full traverses a Cartesian grid.
Each invocation runs in isolation, flushes verified samples, and has an optional wall timeout.
The sync-extension profile clones only collapse_ijk/nested_ijk atomic/critical inputs
from the local host's frozen plan. It selects random seeds 1001..1003 in dimensions,
threads, schedules, layout and allocation, plus zeros/max at the 100-cube dimensions
input. Its default is three measured repeats and one warmup. Explicit max-threads
caps only the threads campaign. No sequential baselines or reductions are added.
An existing full supplemental plan can retain inactive results via active_config_ids.
"""
import argparse
import csv
from dataclasses import asdict, dataclass, replace
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import platform
import random
import re
import shlex
import shutil
import socket
import subprocess
import sys
import time
import threading
from collections import Counter, defaultdict
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
# Use reduction whenever the arrangement distributes k contributions.
VARIANTS = ("seq", "parallel_i", "parallel_j", "parallel_k_reduction", "collapse_ij",
            "collapse_jk_reduction", "collapse_ijk_reduction", "nested_ij", "nested_jk_reduction",
            "nested_ik_reduction", "nested_ijk_reduction", "hybrid_ij_k_reduction", "hybrid_i_jk_reduction")
COMPARISON_ARRANGEMENTS = ("parallel_k", "collapse_jk", "collapse_ijk", "nested_ijk")
SYNC_VARIANTS = tuple(f"{arrangement}_{method}" for arrangement in COMPARISON_ARRANGEMENTS
                      for method in ("atomic", "reduction", "critical"))
LOOPS = {"seq": (), "parallel_i": (0,), "parallel_j": (1,), "parallel_k": (2,),
         "collapse_ij": (0,), "collapse_jk": (1,), "collapse_ijk": (0,),
         "nested_ij": (0, 1), "nested_jk": (1, 2), "nested_ik": (0, 2),
         "nested_ijk": (0, 1, 2), "hybrid_ij_k": (0, 2), "hybrid_i_jk": (0, 1)}
for arrangement, loops in list(LOOPS.items()):
    if arrangement not in ("seq", "parallel_i", "parallel_j", "collapse_ij", "nested_ij"):
        for method in ("atomic", "reduction", "critical"):
            if method == "reduction" or arrangement in COMPARISON_ARRANGEMENTS:
                LOOPS[f"{arrangement}_{method}"] = loops
SHAPES = ((10, 10, 10), (100, 100, 100), (40, 80, 60),
          (1000, 20, 40), (1000, 20, 800), (20, 1000, 40),
          (20, 1000, 800), (20, 40, 1000))
LARGE_SHAPES = ((10000, 20, 10000), (50, 10000, 80))
THREAD_SHAPE = (80, 120, 100)
SCALING_SHAPE = (240, 360, 280)
LAYOUT_SHAPE = (800, 1200, 900)
SYNCHRONIZATION_SHAPE = (20, 80, 30)

SIZE_SWEEP_SHAPES = ((20, 30, 40), (40, 60, 80), (80, 120, 160),
                     (160, 240, 320), (320, 480, 640), (640, 960, 1280),
                     (800, 1200, 1600))
GEOMETRY_SHAPES = ((1200, 80, 400), (80, 1200, 400), (400, 80, 1200))
SIZE_VARIANTS = ("parallel_i", "collapse_ij", "nested_ij")
ALLOCATION_SHAPES = ((20, 1200, 40), (100, 2400, 160))
# Each tuple lists the i, j, k policies, including unused sequential loops.
ALLOCATION_POLICIES = (
    ("static", "static", "static"),
    ("dynamic:8", "dynamic:8", "dynamic:8"),
    ("guided:8", "guided:8", "guided:8"),
    ("dynamic:1", "guided:2", "static:2"),
    ("static:8", "dynamic:8", "guided:8"),
    ("guided:8", "static:8", "dynamic:8"),
    ("dynamic:8", "guided:8", "static:8"),
)

SCHEDULES = ("static", "static:1", "static:8", "dynamic:1", "dynamic:8", "guided:1", "guided:8")
CSV_FIELDS = ("config_id", "campaign", "machine", "status", "variant", "n", "m", "r",
              "layout", "dataset", "seed", "repeat", "gp", "threads_i", "threads_j", "threads_k",
              "schedule_i", "chunk_i", "schedule_j", "chunk_j", "schedule_k", "chunk_k",
              "seconds", "reference_seconds", "minor_faults", "major_faults", "verified", "checksum",
              "team_min", "team_max", "levels", "thread_limit", "wall_seconds", "timeout_seconds", "error")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


@dataclass(frozen=True)
class Config:
    campaign: str
    n: int
    m: int
    r: int
    variant: str
    budget: int = 4
    schedule: str = "static"
    layout: str = "row"
    dataset: str = "random"
    seed: int = 1001
    threads: tuple = ()
    overrides: tuple = ()

    @property
    def id(self):
        return digest(asdict(self))[:20]

    def command(self, executable, repeats, warmups):
        command = [str(executable), "--n", str(self.n), "--m", str(self.m), "--r", str(self.r),
                   "--variant", self.variant, "--layout", self.layout, "--dataset", self.dataset,
                   "--seed", str(self.seed), "--schedule", self.schedule,
                   "--repeats", str(repeats), "--warmups", str(warmups)]
        if self.threads:
            command += ["--threads", ",".join(map(str, self.threads))]
        else:
            command += ["--budget", str(self.budget)]
        for loop, schedule in self.overrides:
            command += ["--schedule-" + loop, schedule]
        return command


def datasets(series):
    return [("random", 1001 + i) for i in range(series)] + [("zeros", 1001), ("max", 1001)]


SYNC_SOURCE = ROOT / "results" / socket.gethostname() / "plan.json"
SYNC_CAMPAIGNS = ("dimensions", "threads", "schedules", "layout", "allocation")
KERNEL_SHA256 = "e8ef94bc1b2afc9d57fc47a909813ef8c84adb21fa4a925aa7a777caf331f8d8"


SYNC_POLICY = dict(arrangements=["collapse_ijk", "nested_ijk"], random_seeds=[1001, 1002, 1003],
                   default_repeats=3, input_filter="random in all selected campaigns; zeros/max only dimensions 100x100x100")


def selected_sync_config(config):
    if config.variant not in {f"{name}_{method}" for name in SYNC_POLICY["arrangements"]
                              for method in ("atomic", "critical")}:
        return False
    if config.dataset == "random":
        return config.seed in SYNC_POLICY["random_seeds"]
    return (config.campaign == "dimensions" and (config.n, config.m, config.r) == (100, 100, 100)
            and config.dataset in ("zeros", "max"))


def config_from_dict(row):
    return Config(**dict(row, threads=tuple(row["threads"]),
                         overrides=tuple(tuple(item) for item in row["overrides"])))


def sync_extension_plan(source, selected=True):
    """Clone frozen reduction inputs, changing only the synchronization method."""
    plan = []
    for row in json.loads(Path(source).read_text()):
        if row["campaign"] not in SYNC_CAMPAIGNS:
            continue
        if row["variant"] not in {f"{name}_reduction" for name in COMPARISON_ARRANGEMENTS}:
            continue
        row = dict(row, threads=tuple(row["threads"]),
                   overrides=tuple(tuple(item) for item in row["overrides"]))
        original = Config(**row)
        for method in ("atomic", "critical"):
            plan.append(replace(original, variant=original.variant.removesuffix("reduction") + method))
    if not plan or len(plan) != len({config.id for config in plan}):
        raise ValueError("supplemental source must yield a nonempty, unique plan")
    return [config for config in plan if selected_sync_config(config)] if selected else plan


def build_plan(args, logical_cpus):
    if args.profile == "sync-extension":
        return [config for config in sync_extension_plan(args.source_plan)
                if config.campaign != "threads" or not args.max_threads or config.budget <= args.max_threads]
    maximum = args.max_threads or max(8, 2 * logical_cpus)
    if maximum > 256:
        raise ValueError("maximum total thread budget supported by the executable is 256")
    gp = min(4, logical_cpus)
    plan = []

    def add(campaign, shapes, variants, budgets, schedules=("static",), layouts=("row",), inputs=None):
        for shape, variant, budget, schedule, layout, (dataset, seed) in itertools.product(
                shapes, variants, budgets, schedules, layouts, inputs or datasets(args.series)):
            plan.append(Config(campaign, *shape, variant, budget, schedule, layout, dataset, seed))

    if args.profile == "smoke":
        add("smoke", [(10, 20, 30), (10, 10, 10)], tuple(dict.fromkeys(VARIANTS + SYNC_VARIANTS)), [4],
            ("static", "dynamic:2", "guided:2"), ("row", "transposed"), [("random", 1001)])
    elif args.profile == "full":
        shapes = [tuple(map(int, shape.split("x"))) for shape in args.shapes]
        if any(len(shape) != 3 or min(shape) < 1 for shape in shapes):
            raise ValueError("shapes must be positive NxMxR triples")
        add("full", shapes, VARIANTS[1:], range(1, maximum+1), args.schedules, args.layouts)
    else:
        add("dimensions", SHAPES, VARIANTS[1:], [gp])
        add("dimensions_large", LARGE_SHAPES, ["parallel_i", "collapse_ij"], [gp],
            inputs=[("random", 1001)])
        add("synchronization", [SYNCHRONIZATION_SHAPE], SYNC_VARIANTS, [8],
            ("static", "dynamic:8", "guided:8"), inputs=[("random", 1001)])
        add("threads", [THREAD_SHAPE], VARIANTS[1:], range(1, maximum+1),
            inputs=[("random", 1001+i) for i in range(args.series)])
        add("scaling", [SCALING_SHAPE], ["parallel_i", "collapse_ij"], range(1, maximum+1),
            inputs=[("random", 1001+i) for i in range(args.series)])
        add("schedules", [THREAD_SHAPE], VARIANTS[1:], [gp], SCHEDULES)
        add("schedules_large", [SCALING_SHAPE], ["parallel_i", "collapse_ij"], [gp], SCHEDULES)
        add("layout", [THREAD_SHAPE], VARIANTS[1:], [gp], layouts=("row", "transposed"),
            inputs=[("random", 1001+i) for i in range(args.series)])
        add("layout_large", [LAYOUT_SHAPE], ["parallel_i", "collapse_ij"], [gp],
            layouts=("row", "transposed"), inputs=[("random", 1001)])
        add("size_sweep", SIZE_SWEEP_SHAPES, SIZE_VARIANTS, [gp],
            inputs=[("random", 1001+i) for i in range(args.series)])
        add("geometry", GEOMETRY_SHAPES, ["parallel_i", "parallel_j", "collapse_ij", "nested_ij"], [gp],
            inputs=[("random", 1001+i) for i in range(args.series)])
        add("input_values", [SCALING_SHAPE], ["parallel_i", "collapse_ij"], [gp])
        # Hold GP at 8 while moving parallelism among nested levels.
        for variant in VARIANTS[7:]:
            loops = LOOPS[variant]
            splits = [(8,)+(1,)*(len(loops)-1), (1,)*(len(loops)-1)+(8,),
                      (4, 2) if len(loops) == 2 else (2, 2, 2)]
            for shape, split, policies, (dataset, seed) in itertools.product(
                    ALLOCATION_SHAPES, splits, ALLOCATION_POLICIES,
                    [("random", 1001+i) for i in range(args.series)]):
                threads = [1, 1, 1]
                for loop, size in zip(loops, split):
                    threads[loop] = size
                overrides = tuple(zip("ijk", policies))
                plan.append(Config("allocation", *shape, variant, budget=8,
                                   dataset=dataset, seed=seed, threads=tuple(threads), overrides=overrides))
    # Every campaign/shape/input/layout has its own measured sequential baseline.
    baselines = {replace(config, variant="seq", budget=1, schedule="static", threads=(), overrides=())
                 for config in plan}
    plan = list(set(plan) | baselines)
    # Stable shuffle avoids making a variant always follow the same predecessor.
    plan.sort(key=lambda config: config.id)
    random.Random(2026).shuffle(plan)
    return plan


def read_text(path):
    try:
        return Path(path).read_text().strip()
    except OSError:
        return None


def capture(command):
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=10)
        return result.stdout.strip() if result.returncode == 0 else result.stderr.strip()
    except (OSError, subprocess.TimeoutExpired) as error:
        return str(error)


def metadata(args, plan, environment):
    affinity = sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else list(range(os.cpu_count() or 1))
    return {
        "created_utc": datetime.now(timezone.utc).isoformat(), "hostname": socket.gethostname(),
        "platform": platform.platform(), "python": sys.version, "os_release": read_text("/etc/os-release"),
        "logical_cpus": os.cpu_count(), "affinity_cpus": affinity,
        "lscpu": capture(["lscpu", "-J"]), "topology": capture(["lscpu", "-p=CPU,CORE,SOCKET,ONLINE"]),
        "meminfo": read_text("/proc/meminfo"), "load_start": os.getloadavg(),
        "cpu_governors": sorted({read_text(p) for p in Path("/sys/devices/system/cpu").glob("cpu[0-9]*/cpufreq/scaling_governor")}),
        "virtualization": capture(["systemd-detect-virt"]),
        "cgroup_cpu_max": read_text("/sys/fs/cgroup/cpu.max"),
        "compiler": capture(["gcc", "--version"]), "compile_command": "gcc -O3 -std=c11 -Wall -Wextra -Wpedantic -fopenmp matmul.c -o matmul",
        "openmp_environment": {key: value for key, value in environment.items() if key.startswith(("OMP_", "GOMP_"))},
        "source_sha256": hashlib.sha256((ROOT / "matmul.c").read_bytes()).hexdigest(),
        "benchmark_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "settings": {key: getattr(args, key) for key in ("profile", "series", "repeats", "warmups", "timeout", "large_timeout", "max_threads")},
        "plan_sha256": digest([asdict(config) for config in plan]), "configurations": len(plan),
    }


def run_configuration(config, args, environment):
    timeout = args.large_timeout if (config.variant in ("seq", "parallel_i", "parallel_j", "collapse_ij")
                                    and config.n * config.m * config.r >= 100_000_000) else args.timeout
    start = time.monotonic()
    try:
        process = subprocess.run(config.command(ROOT / "matmul", args.repeats, args.warmups),
                                 capture_output=True, text=True, env=environment, timeout=timeout or None)
        stdout, error = process.stdout, process.stderr[-4000:]
        status = "OK" if process.returncode == 0 else "ERROR"
    except subprocess.TimeoutExpired as exception:
        stdout = exception.stdout or b""
        stdout = stdout.decode() if isinstance(stdout, bytes) else stdout
        error, status = f"process wall time exceeded {timeout:g} seconds", "TIMEOUT"
    records = []
    for line in stdout.splitlines():
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            if status != "TIMEOUT":
                raise
            continue  # a killed process may have written one incomplete final line
        if record.get("verified") is not True:
            raise RuntimeError(f"unverified sample from {config.id}")
        record.update(config_id=config.id, campaign=config.campaign, machine=socket.gethostname(), status="OK")
        records.append(record)
    wall = time.monotonic() - start
    if status == "OK" and len(records) != args.repeats:
        raise RuntimeError(f"{config.id}: expected {args.repeats} samples, received {len(records)}")
    if status != "OK":
        record = {key: value for key, value in asdict(config).items() if key in CSV_FIELDS}
        record.update(config_id=config.id, machine=socket.gethostname(), status=status, repeat=-1,
                      gp=config.budget if not config.threads else None, error=error)
        records.append(record)
    for record in records:
        record.update(wall_seconds=wall, timeout_seconds=timeout)
    return records



class Progress:
    """Persist invocation wall-time estimates without adding benchmark work."""

    def __init__(self, folder, plan, rows, finished, args):
        self.folder, self.plan, self.args = folder, plan, args
        self.lock = threading.RLock()
        self.stop = threading.Event()
        self.started = time.monotonic()
        self.done = set(finished)
        self.samples = sum(row["status"] == "OK" for row in rows)
        self.timeouts = sum(row["status"] == "TIMEOUT" for row in rows)
        self.errors = sum(row["status"] == "ERROR" for row in rows)
        self.walls = {}
        for row in rows:
            self.walls[row["config_id"]] = row["wall_seconds"]
        self.current = None
        self.current_start = None
        self.state = "running"
        self.log = (folder / "progress.log").open("a", buffering=1)
        self.thread = threading.Thread(target=self.heartbeat, daemon=True)

    def emit(self):
        with self.lock:
            now = time.monotonic()
            groups, campaigns = defaultdict(list), defaultdict(list)
            for config in self.plan:
                if config.id in self.walls:
                    groups[(config.campaign, config.n, config.m, config.r, config.variant)].append(self.walls[config.id])
                    campaigns[config.campaign].append(self.walls[config.id])
            all_walls = list(self.walls.values())
            fallback = sum(all_walls) / len(all_walls) if all_walls else None
            remaining = 0.0
            matched = 0
            current_elapsed = now - self.current_start if self.current_start else 0.0
            ceiling = 0.0
            counts = {name: {"total": count, "completed": 0} for name, count in Counter(c.campaign for c in self.plan).items()}
            for config in self.plan:
                if config.id in self.done:
                    counts[config.campaign]["completed"] += 1
                    continue
                limit = self.args.large_timeout if (config.variant in ("seq", "parallel_i", "parallel_j", "collapse_ij") and config.n*config.m*config.r >= 100_000_000) else self.args.timeout
                active = self.current is not None and config.id == self.current.id
                spent = current_elapsed if active else 0.0
                ceiling += max(0, limit - spent)
                values = groups.get((config.campaign, config.n, config.m, config.r, config.variant))
                if values:
                    matched += 1
                values = values or campaigns.get(config.campaign)
                estimate = sum(values)/len(values) if values else fallback
                if estimate is not None:
                    # A slow active invocation must not disappear from the ETA.
                    predicted = max(estimate, spent * 1.5) if active else estimate
                    remaining += max(0, min(limit or predicted, predicted) - spent)
            stamp = datetime.now(timezone.utc).isoformat()
            report = dict(updated_utc=stamp, pid=os.getpid(), machine=socket.gethostname(),
                          state=self.state, total_configurations=len(self.plan), completed_configurations=len(self.done),
                          verified_samples=self.samples, timeouts=self.timeouts, errors=self.errors,
                          current_config=dict(asdict(self.current), config_id=self.current.id) if self.current else None,
                          current_started_utc=self.current_utc if self.current else None,
                          current_elapsed_seconds=current_elapsed, session_elapsed_seconds=now-self.started,
                          completed_invocation_wall_seconds=sum(all_walls),
                          observed_wall_seconds_including_current=sum(all_walls)+current_elapsed,
                          per_campaign=counts, eta_remaining_seconds=remaining if all_walls else None,
                          eta_basis="whole-invocation wall times; campaign/shape/variant mean, then campaign mean, then global mean",
                          eta_stratum_coverage=matched/max(1, len(self.plan)-len(self.done)),
                          eta_uncertainty="uncalibrated" if len(self.done)<50 or matched/max(1,len(self.plan)-len(self.done))<0.5 else "provisional; unmeasured thread/policy effects and timeouts may change the estimate",
                          worst_case_remaining_seconds=ceiling if self.args.timeout and self.args.large_timeout else None)
            temporary = self.folder / "progress.json.tmp"
            temporary.write_text(json.dumps(report, indent=2)+"\n")
            temporary.replace(self.folder / "progress.json")
            eta = f"{remaining/3600:.2f}h remaining" if all_walls else "ETA uncalibrated"
            current = f"{self.current.campaign}/{self.current.variant} {self.current.n}x{self.current.m}x{self.current.r}, active {current_elapsed:.1f}s" if self.current else self.state
            line = f"{stamp} {len(self.done)}/{len(self.plan)} configs; {self.samples} verified samples; {self.timeouts} timeouts; {self.errors} errors; {current}; {eta}; {report['eta_uncertainty']}"
            self.log.write(line+"\n")
            print(line, flush=True)

    def heartbeat(self):
        while not self.stop.wait(30):
            self.emit()

    def begin(self, config):
        with self.lock:
            self.current = config
            self.current_start = time.monotonic()
            self.current_utc = datetime.now(timezone.utc).isoformat()
            self.emit()

    def complete(self, config, records):
        with self.lock:
            self.done.add(config.id)
            self.walls[config.id] = records[-1]["wall_seconds"]
            self.samples += sum(r["status"] == "OK" for r in records)
            self.timeouts += sum(r["status"] == "TIMEOUT" for r in records)
            self.errors += sum(r["status"] == "ERROR" for r in records)
            self.current = self.current_start = None
            self.emit()

    def close(self, state):
        self.stop.set()
        self.thread.join()
        self.state = state
        self.emit()
        self.log.close()


def completed_configs(plan, rows, repeats_by_config):
    groups = defaultdict(list)
    for row in rows:
        groups[row["config_id"]].append(row)
    return {config.id for config in plan
            if sum(row["status"] == "OK" for row in groups[config.id]) == repeats_by_config[config.id]
            or any(row["status"] != "OK" for row in groups[config.id])}


def migrate_repeats(previous, current, plan, rows):
    """Explicitly migrate unfinished supplemental invocations from five to three."""
    old_settings, new_settings = previous["settings"], current["settings"]
    if (old_settings["profile"], old_settings["repeats"], new_settings["repeats"]) != ("sync-extension", 5, 3):
        raise ValueError("repeat migration requires sync-extension, from 5 repeats to 3")
    if dict(old_settings, repeats=3) != new_settings:
        raise ValueError("repeat migration cannot change other settings")
    for key in ("source_sha256", "plan_sha256", "openmp_environment", "supplemental_source_sha256"):
        if previous[key] != current[key]:
            raise ValueError(f"repeat migration cannot change {key}")
    old_map = previous.get("repeats_by_config", {config.id: 5 for config in plan})
    finished = completed_configs(plan, rows, old_map)
    updated = dict(previous, settings=new_settings, benchmark_sha256=current["benchmark_sha256"],
                   repeats_by_config={config.id: old_map[config.id] if config.id in finished else 3
                                      for config in plan})
    updated.setdefault("repeat_migrations", []).append(dict(
        created_utc=datetime.now(timezone.utc).isoformat(), old_default=5, new_default=3,
        preserved_configurations=len(finished), previous_benchmark_sha256=previous["benchmark_sha256"]))
    return updated


def prepare_completion(folder, additions, current, repeats):
    """Append missing configurations without replacing existing runs or settings."""
    metadata_path, plan_path = folder / "metadata.json", folder / "plan.json"
    previous = json.loads(metadata_path.read_text())
    saved = json.loads(plan_path.read_text())
    if digest(saved) != previous["plan_sha256"]:
        raise ValueError("existing plan hash mismatch")
    for key in ("hostname", "source_sha256", "openmp_environment"):
        if previous[key] != current[key]:
            raise ValueError(f"completion cannot change {key}")
    for key in ("warmups", "timeout", "large_timeout"):
        if previous["settings"][key] != current["settings"][key]:
            raise ValueError(f"completion cannot change {key}")
    plan = [config_from_dict(row) for row in saved]
    ids = {c.id for c in plan}
    if len(ids) != len(plan) or len(plan) != previous["configurations"]:
        raise ValueError("existing configuration count mismatch")
    if "active_config_ids" in previous:
        raise ValueError("completion requires a unified plan without inactive configurations")
    counts = previous.get("repeats_by_config", {c.id: previous["settings"]["repeats"] for c in plan}).copy()
    if set(counts) != ids or any(value <= 0 for value in counts.values()):
        raise ValueError("invalid existing repetition counts")
    for line in (folder / "runs.jsonl").read_text().splitlines():
        row = json.loads(line)
        if row["config_id"] not in ids or row["machine"] != previous["hostname"]:
            raise ValueError("unexpected existing measurement")
    missing = []
    for config in additions:
        if config.id not in ids:
            ids.add(config.id)
            plan.append(config)
            counts[config.id] = repeats
            missing.append(config.id)
    if not missing:
        return previous, plan
    # Preserve the previous plan and metadata; raw samples remain in place.
    archive = folder / "collection-history" / datetime.now(timezone.utc).strftime("before-completion-%Y%m%dT%H%M%S%fZ")
    archive.mkdir(parents=True)
    shutil.copy2(metadata_path, archive / "metadata.json")
    shutil.copy2(plan_path, archive / "plan.json")
    updated = dict(previous, consolidated=True, configurations=len(plan),
                   plan_sha256=digest([asdict(c) for c in plan]), repeats_by_config=counts)
    updated.setdefault("completion_batches", []).append(dict(
        added_config_ids=missing, repeats=repeats, benchmark_sha256=current["benchmark_sha256"],
        settings=current["settings"], history=str(archive.relative_to(folder))))
    # Metadata precedes the plan so a crash cannot leave new plan IDs with undeclared repeats.
    for path, data in ((metadata_path, updated), (plan_path, [asdict(c) for c in plan])):
        temporary = path.with_suffix(path.suffix + ".tmp")
        temporary.write_text(json.dumps(data, indent=2) + "\n")
        temporary.replace(path)
    return updated, plan


def collect(args):
    if args.profile == "sync-extension":
        if hashlib.sha256((ROOT / "matmul.c").read_bytes()).hexdigest() != KERNEL_SHA256:
            raise RuntimeError("frozen kernel SHA256 mismatch")
        if args.repeats not in (3, 5) or (args.warmups, args.timeout, args.large_timeout) != (1, 300, 300):
            raise ValueError("sync-extension requires 3 or 5 repeats, 1 warmup and 300s timeouts")
        if not args.complete_missing and Path(args.output).resolve() == SYNC_SOURCE.parent.parent:
            raise ValueError("cannot write into the frozen study")
    subprocess.run(["make", "-C", str(ROOT)], check=True)
    logical = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count() or 1
    plan = build_plan(args, logical)
    if args.campaigns:
        plan = [config for config in plan if config.campaign in args.campaigns]
    environment = dict(os.environ, OMP_WAIT_POLICY="PASSIVE", OMP_DYNAMIC="FALSE", OMP_PROC_BIND="FALSE")
    target_plan = plan
    folder = Path(args.output).resolve() / socket.gethostname()
    metadata_path, raw_path = folder / "metadata.json", folder / "runs.jsonl"
    previous = json.loads(metadata_path.read_text()) if metadata_path.exists() else None
    if args.profile == "sync-extension" and not args.complete_missing and previous and (args.migrate_selection or "active_config_ids" in previous):
        plan = [config_from_dict(row) for row in json.loads((folder / "plan.json").read_text())]
        if not {c.id for c in target_plan} <= {c.id for c in plan}:
            raise ValueError("selected target must be contained in the retained plan")
    info = metadata(args, plan, environment)
    if args.profile == "sync-extension":
        info["supplemental_source"] = str(Path(args.source_plan).resolve())
        info["supplemental_source_sha256"] = hashlib.sha256(Path(args.source_plan).read_bytes()).hexdigest()
    folder = Path(args.output).resolve() / socket.gethostname()
    folder.mkdir(parents=True, exist_ok=True)
    metadata_path, raw_path = folder / "metadata.json", folder / "runs.jsonl"
    rows = [json.loads(line) for line in raw_path.read_text().splitlines()] if raw_path.exists() else []
    if args.complete_missing:
        info, plan = prepare_completion(folder, target_plan, info, args.repeats)
    elif metadata_path.exists():
        previous = json.loads(metadata_path.read_text())
        if args.migrate_selection:
            if args.profile != "sync-extension":
                raise ValueError("selection migration requires sync-extension")
            for key in ("source_sha256", "plan_sha256", "settings", "openmp_environment", "supplemental_source_sha256"):
                if previous[key] != info[key]:
                    raise ValueError(f"selection migration cannot change {key}")
            archive = folder / "archives" / datetime.now(timezone.utc).strftime("before-selection-%Y%m%dT%H%M%S%fZ")
            archive.mkdir(parents=True)
            for name in ("plan.json", "metadata.json", "runs.jsonl", "runs.csv", "progress.json", "progress.log"):
                if (folder / name).exists():
                    shutil.copy2(folder / name, archive / name)
            info = dict(previous, benchmark_sha256=info["benchmark_sha256"],
                        active_config_ids=[c.id for c in target_plan], active_target_count=len(target_plan),
                        selection_policy=SYNC_POLICY, selection_archive=str(archive))
            metadata_path.write_text(json.dumps(info, indent=2) + "\n")
        elif args.migrate_repeats:
            info = migrate_repeats(previous, info, plan, rows)
            temporary = metadata_path.with_suffix(".json.tmp")
            temporary.write_text(json.dumps(info, indent=2) + "\n")
            temporary.replace(metadata_path)
        else:
            for key in ("source_sha256", "benchmark_sha256", "plan_sha256", "settings", "openmp_environment"):
                if previous[key] != info[key]:
                    raise RuntimeError(f"{folder}: {key} changed; use a new output directory")
            info = previous
    else:
        if args.migrate_repeats:
            raise ValueError("repeat migration requires existing metadata")
        info["repeats_by_config"] = {config.id: args.repeats for config in plan}
        if args.profile == "sync-extension":
            info.update(active_config_ids=[c.id for c in target_plan], active_target_count=len(target_plan),
                        selection_policy=SYNC_POLICY)
        metadata_path.write_text(json.dumps(info, indent=2) + "\n")
        (folder / "plan.json").write_text(json.dumps([asdict(config) for config in plan], indent=2) + "\n")
    repeats_by_config = info.get("repeats_by_config", {config.id: args.repeats for config in plan})
    if set(repeats_by_config) != {config.id for config in plan}:
        raise ValueError("repeats_by_config must cover exactly the plan")
    finished = completed_configs(plan, rows, repeats_by_config)
    # Drop only samples from an interrupted invocation, using its declared count.
    rows = [row for row in rows if row["config_id"] in finished]
    raw_path.write_text("".join(json.dumps(row) + "\n" for row in rows))
    errors = []
    active_ids = set(info.get("active_config_ids", [c.id for c in plan]))
    if not active_ids <= {c.id for c in plan}:
        raise ValueError("active_config_ids must be contained in the plan")
    active_plan = [c for c in plan if c.id in active_ids]
    active_rows = [row for row in rows if row["config_id"] in active_ids]
    progress = Progress(folder, active_plan, active_rows, finished & active_ids, args)
    progress.thread.start()
    csv_path = folder / "runs.csv"
    with csv_path.open("w", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    with raw_path.open("a", buffering=1) as raw, csv_path.open("a", newline="", buffering=1) as live_csv:
        live_writer = csv.DictWriter(live_csv, fieldnames=CSV_FIELDS, extrasaction="ignore")
        for index, config in enumerate(active_plan, 1):
            if config.id in finished:
                continue
            progress.begin(config)
            try:
                invocation_args = argparse.Namespace(**dict(vars(args), repeats=repeats_by_config[config.id]))
                records = run_configuration(config, invocation_args, environment)
            except BaseException:
                progress.errors += 1
                progress.close("failed")
                raise
            for record in records:
                raw.write(json.dumps(record) + "\n")
                rows.append(record)
                live_writer.writerow(record)
                if record["status"] == "ERROR":
                    errors.append(record)
            progress.complete(config, records)
            if index % 50 == 0 or any(record["status"] != "OK" for record in records):
                print(f"{socket.gethostname()}: {index}/{len(active_plan)} {config.campaign} {config.variant} "
                      f"{config.n}x{config.m}x{config.r} GP={config.budget} {records[-1]['status']}", flush=True)
            if errors:
                break  # a wrong result is a failure, not a performance measurement
    progress.close("failed" if errors else "completed")
    with (folder / "runs.csv").open("w", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: canonical(value) if isinstance(value, (list, dict)) else value
                             for key, value in row.items()})
    info.update(finished_utc=datetime.now(timezone.utc).isoformat(), load_end=os.getloadavg(),
                completed_configurations=len({row["config_id"] for row in rows} & active_ids),
                retained_completed_configurations=len({row["config_id"] for row in rows}),
                successful_samples=sum(row["status"] == "OK" for row in rows),
                timeouts=sum(row["status"] == "TIMEOUT" for row in rows))
    metadata_path.write_text(json.dumps(info, indent=2) + "\n")
    if errors:
        raise RuntimeError(f"calculation failed: {errors[0]}")
    return folder


def collect_remote(host, args):
    if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.@-]*", host):
        raise ValueError("invalid SSH host name")
    ssh = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", host]
    scratch = subprocess.check_output(ssh + ["mktemp -d /tmp/sod-hw2.XXXXXXXX"], text=True).strip()
    if not re.fullmatch(r"/tmp/sod-hw2\.[A-Za-z0-9]+", scratch):
        raise RuntimeError("unexpected remote temporary directory")
    try:
        subprocess.run(["scp", "-q", str(ROOT / "matmul.c"), str(ROOT / "Makefile"),
                        str(ROOT / "benchmark.py"), f"{host}:{scratch}/"], check=True)
        command = ["python3", f"{scratch}/benchmark.py", "--collect-only", "--output", f"{scratch}/results",
                   "--profile", args.profile, "--series", str(args.series), "--repeats", str(args.repeats),
                   "--warmups", str(args.warmups), "--timeout", str(args.timeout),
                   "--large-timeout", str(args.large_timeout)]
        if args.max_threads:
            command += ["--max-threads", str(args.max_threads)]
        for flag in ("shapes", "schedules", "layouts", "campaigns"):
            if getattr(args, flag):
                command += ["--"+flag, *getattr(args, flag)]
        subprocess.run(ssh + [shlex.join(command)], check=True)
        destination = Path(args.output).resolve()
        destination.mkdir(parents=True, exist_ok=True)
        subprocess.run(["scp", "-q", "-r", f"{host}:{scratch}/results/.", str(destination)], check=True)
    except BaseException:
        print(f"Remote results retained at {host}:{scratch}", file=sys.stderr)
        raise
    else:
        # Only remove the exact directory created by this invocation.
        subprocess.run(ssh + [shlex.join(["python3", "-c", "import shutil,sys; shutil.rmtree(sys.argv[1])", scratch])], check=True)


class BenchmarkParser(argparse.ArgumentParser):
    def parse_args(self, args=None, namespace=None):
        parsed = super().parse_args(args, namespace)
        if parsed.repeats is None:
            parsed.repeats = 3 if parsed.profile == "sync-extension" else 5
        if (parsed.profile == "sync-extension"
                and Path(parsed.output).resolve() == (ROOT / "results").resolve()):
            parsed.complete_missing = True
        return parsed


def parser():
    result = BenchmarkParser(description=__doc__)
    result.add_argument("--profile", choices=("smoke", "study", "full", "sync-extension"), default="study")
    result.add_argument("--source-plan", type=Path, default=SYNC_SOURCE)
    result.add_argument("--complete-missing", action="store_true", help="append missing sync configurations directly to an existing per-machine study")
    result.add_argument("--migrate-selection", action="store_true", help="archive existing supplemental files and activate the selected arrangements/seeds/inputs")
    result.add_argument("--migrate-repeats", action="store_true", help="preserve completed five-repeat supplemental configs and use three for unfinished configs")
    result.add_argument("--plan-only", action="store_true", help="print plan counts without compiling or timing")
    result.add_argument("--hosts", nargs="+", default=["local"], help="sequential collection on local and/or SSH hosts")
    result.add_argument("--output", type=Path, default=ROOT / "results")
    result.add_argument("--series", type=int, default=5, help="independent random matrix pairs")
    result.add_argument("--repeats", type=int, default=None, help="timings per identical pair and configuration; default 3 for sync-extension, 5 otherwise")
    result.add_argument("--warmups", type=int, default=1)
    result.add_argument("--timeout", type=float, default=300.0, help="whole-invocation wall limit in seconds; 0 disables it (default: 300)")
    result.add_argument("--large-timeout", type=float, default=300.0, help="wall limit in seconds for large sequential/outer-loop cases; 0 disables it (default: 300)")
    result.add_argument("--max-threads", type=int, help="default: max(8, 2*available logical CPUs)")
    result.add_argument("--shapes", nargs="+", default=["x".join(map(str, shape)) for shape in SHAPES])
    result.add_argument("--schedules", nargs="+", default=list(SCHEDULES))
    result.add_argument("--layouts", nargs="+", choices=("row", "transposed"), default=["row", "transposed"])
    result.add_argument("--campaigns", nargs="+", help="collect selected campaigns only, into a new output directory")
    result.add_argument("--collect-only", action="store_true", help="do not generate charts (no external Python dependencies)")
    result.add_argument("--report-only", action="store_true")
    return result


def main():
    args = parser().parse_args()
    if min(args.series, args.repeats) <= 0 or args.warmups < 0:
        raise SystemExit("series and repeats must be positive; warmups must be nonnegative")
    if any(not math.isfinite(value) or value < 0 for value in (args.timeout, args.large_timeout)):
        raise SystemExit("timeouts must be finite and nonnegative; 0 disables the limit")
    if args.max_threads is not None and args.max_threads <= 0:
        raise SystemExit("max-threads must be positive")
    if args.complete_missing and (args.profile != "sync-extension" or args.migrate_selection or args.migrate_repeats):
        raise SystemExit("--complete-missing requires sync-extension and cannot combine with migration flags")
    if args.profile == "sync-extension" and args.hosts != ["local"]:
        raise SystemExit("sync-extension supports local collection only")
    if args.plan_only:
        plan = build_plan(args, os.cpu_count() or 1)
        print(json.dumps(dict(configurations=len(plan), campaigns=dict(Counter(c.campaign for c in plan))), indent=2))
        return
    if not args.report_only:
        for host in args.hosts:
            collect(args) if host == "local" else collect_remote(host, args)
    if not args.collect_only:
        subprocess.run([sys.executable, str(ROOT / "analyze.py"), "--input", str(args.output)], check=True)


if __name__ == "__main__":
    main()
