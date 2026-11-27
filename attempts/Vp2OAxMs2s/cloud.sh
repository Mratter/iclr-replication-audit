if ! command -v git >/dev/null; then apt-get update -qq && apt-get install -y -qq git; fi
git init release
cd release
git remote add origin https://github.com/DurstewitzLab/HierarchicalDSR
git fetch --depth=1 --filter=blob:none origin e27c294fcf2157d603e7f188330fc78eea087988
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv --system-site-packages /job/env
export PATH=/job/env/bin:$PATH
if ! command -v git >/dev/null; then echo 'Git missing'; exit 2; fi
python -m pip install -r requirements.txt
python -u - <<'PY'
import os,re,sys,time,subprocess
from pathlib import Path
cmd=[sys.executable,'-u','ubermain.py'];print('released command',cmd,flush=True)
p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,bufsize=0,start_new_session=True)
start=time.monotonic(); seen={}; buf=b''
while True:
 b=os.read(p.stdout.fileno(),1024)
 if not b:break
 buf+=b
 chunks=re.split(b'[\r\n]',buf);buf=chunks.pop()
 for raw in chunks:
  msg=raw.decode(errors='replace')
  step=re.search(r'\b(\d+)/5000\b',msg)
  if step:
   n=int(step[1])
   if n not in seen:
    seen[n]=time.monotonic()-start;print('elapsed_at_epoch',n,seen[n],flush=True)
    if n>=6 and all(j in seen for j in range(n-5,n+1)):
     fastest=min(seen[j]-seen[j-1] for j in range(n-4,n+1))
     if fastest*5000*10>14400:
      print('fastest_recent_epoch_seconds',fastest,'first_arm_projected_seconds',fastest*5000*10,flush=True)
      os.killpg(p.pid,15);p.wait();sys.exit(75)
  elif msg.strip():print(msg[:600],flush=True)
if p.wait():sys.exit(p.returncode)
raise RuntimeError('One run completed; remaining nine runs and baseline still required')
PY
