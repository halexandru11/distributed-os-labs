import json, time, sys
from pathlib import Path
sys.path.insert(0, "/home/mpiuser/sod/nfs-cloud/HW2")
import benchmark as b
folder = Path(__file__).resolve().parent
print("Waiting for HP-Laptop to finish before collecting Victus", flush=True)
while True:
    progress = folder / "HP-Laptop/progress.json"
    if progress.exists():
        state = json.loads(progress.read_text())
        if state["state"] == "failed":
            raise SystemExit("Local collection failed; remote collection not started")
        meta = json.loads((folder / "HP-Laptop/metadata.json").read_text())
        if state["state"] == "completed" and "finished_utc" in meta:
            break
    time.sleep(15)
args = b.parser().parse_args(["--profile", "study", "--collect-only", "--output", str(folder)])
b.collect_remote("victus", args)
print("Victus collection and transfer finished", flush=True)
