import subprocess,time,json
from pathlib import Path
folder=Path(__file__).resolve().parent
remote='/tmp/sod-hw2.Wy1lZzVn/results/victus'
while True:
 if (folder/'victus/metadata.json').exists():
  print('Victus results already transferred',flush=True);break
 probe=subprocess.run(['ssh','-o','BatchMode=yes','-o','ConnectTimeout=5','victus','test','-f',remote+'/boundary-stop.json'],timeout=10)
 if probe.returncode==0:
  stage=folder/'.victus-paused-transfer';stage.mkdir(exist_ok=True)
  subprocess.run(['scp','-q','-r','victus:'+remote,str(stage)],check=True)
  (stage/'victus').rename(folder/'victus')
  stage.rmdir()
  print('Paused Victus raw data and progress copied locally',flush=True);break
 time.sleep(30)
