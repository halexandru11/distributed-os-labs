#!/usr/bin/env python3
"""Stop a collector before its next invocation, without changing frozen sources."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import signal
import time

p = argparse.ArgumentParser()
p.add_argument('--root', type=Path, required=True)
p.add_argument('--folder', type=Path, required=True)
p.add_argument('--pid', type=int, required=True)
p.add_argument('--deadline', type=float, required=True)
a = p.parse_args()
exe = a.root / 'matmul'
original = a.root / f'.matmul-boundary-original-{a.pid}'
gate = a.root / f'.matmul-boundary-gate-{a.pid}'
marker = a.folder / 'boundary-stop.json'
# This replacement runs only when the collector asks for its NEXT configuration.
# The preceding invocation has returned and its records have already been flushed.
code = '''#!/usr/bin/env python3
import os, json, signal
from pathlib import Path
from datetime import datetime, timezone
folder = Path(FOLDER)
exe, original = Path(EXE), Path(ORIGINAL)
expected = PID
if os.getppid() != expected:
    raise SystemExit("Boundary gate parent differs from collector; refusing to signal it")
stamp = datetime.now(timezone.utc).isoformat()
progress_path = folder / "progress.json"
progress = json.loads(progress_path.read_text())
record = dict(stopped_utc=stamp, collector_pid=expected,
              reason="Scheduled boundary stop after the previous complete invocation",
              completed_configurations=progress["completed_configurations"],
              verified_samples=progress["verified_samples"],
              timeouts=progress["timeouts"], errors=progress["errors"],
              next_unstarted_config=progress["current_config"])
# Restore the executable before ending the collector. A normal resume uses the
# same executable and source hashes, and reruns this unstarted configuration.
os.replace(original, exe)
# Stop before editing the snapshot so a heartbeat cannot overwrite paused state.
os.kill(expected, signal.SIGSTOP)
progress.update(state="paused", updated_utc=stamp, current_config=None,
                current_started_utc=None, current_elapsed_seconds=0,
                pause_reason=record["reason"], next_unstarted_config=record["next_unstarted_config"])
for path, value in ((progress_path, progress), (folder / "boundary-stop.json", record)):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2) + "\\n")
    temporary.replace(path)
with (folder / "progress.log").open("a") as log:
    log.write(stamp + " Scheduled stop at configuration boundary; resume from runs.jsonl\\n")
os.kill(expected, signal.SIGTERM)
os.kill(expected, signal.SIGCONT)
print("Scheduled stop at a configuration boundary; all preceding results saved", flush=True)
'''
for token, value in [('FOLDER', str(a.folder)), ('EXE', str(exe)), ('ORIGINAL', str(original))]:
    code = code.replace(token, repr(value))
code = code.replace('PID', str(a.pid))
gate.write_text(code)
gate.chmod(0o700)
print(json.dumps(dict(armed_utc=datetime.now(timezone.utc).isoformat(), deadline_utc=datetime.fromtimestamp(a.deadline,timezone.utc).isoformat(), collector_pid=a.pid, gate=str(gate))), flush=True)
while time.time() < a.deadline:
    if not Path(f'/proc/{a.pid}').exists():
        gate.unlink(missing_ok=True)
        raise SystemExit('Collector already ended; no boundary gate needed')
    time.sleep(min(15, max(0, a.deadline-time.time())))
cmdline = Path(f'/proc/{a.pid}/cmdline').read_bytes().decode().replace('\0',' ')
if 'benchmark.py' not in cmdline or str(a.folder.parent) not in cmdline:
    raise SystemExit('Collector identity check failed; no action taken')
os.link(exe, original)
os.replace(gate, exe)
print('Boundary gate installed. Current invocation may finish; next invocation will stop collection.', flush=True)
while not marker.exists():
    if not Path(f'/proc/{a.pid}').exists():
        if original.exists():
            os.replace(original, exe)
        raise SystemExit('Collector ended before entering gate; executable restored')
    time.sleep(1)
print(marker.read_text(), flush=True)
