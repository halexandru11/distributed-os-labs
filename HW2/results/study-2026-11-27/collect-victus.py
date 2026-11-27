import sys
from pathlib import Path
sys.path.insert(0, "/home/mpiuser/sod/nfs-cloud/HW2")
import benchmark as b
folder = Path(__file__).resolve().parent
args = b.parser().parse_args(["--profile", "study", "--collect-only", "--output", str(folder)])
b.collect_remote("victus", args)
print("Victus collection and transfer finished", flush=True)
