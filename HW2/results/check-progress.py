import json, subprocess
from pathlib import Path
folder=Path(__file__).resolve().parent
for host,path in [("HP-Laptop",str(folder/"HP-Laptop/progress.json")),("victus","/tmp/sod-hw2.Wy1lZzVn/results/victus/progress.json")]:
    try:
        raw=Path(path).read_text() if host=="HP-Laptop" else subprocess.check_output(["ssh","-o","BatchMode=yes","-o","ConnectTimeout=5","victus","cat",path],text=True,timeout=10)
        p=json.loads(raw)
        if host=="victus":
            temporary=folder/"victus-progress.json.tmp"; temporary.write_text(raw);temporary.replace(folder/"victus-progress.json")
        c=p["current_config"] or {}
        print(host,p["state"],str(p["completed_configurations"])+"/"+str(p["total_configurations"]),"samples",p["verified_samples"],"timeouts",p["timeouts"],"errors",p["errors"],"elapsed min",round(p["session_elapsed_seconds"]/60,1),"ETA min",round((p["eta_remaining_seconds"] or 0)/60,1),"coverage",round(p["eta_stratum_coverage"],2),"active",c.get("campaign"),c.get("variant"),round(p["current_elapsed_seconds"],1))
    except Exception as error:
        print(host,type(error).__name__,str(error))
