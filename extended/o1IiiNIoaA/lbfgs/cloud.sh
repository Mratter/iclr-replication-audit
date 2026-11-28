git init release
cd release
git remote add origin https://github.com/IloneM/ANaGRAM
git fetch --depth=1 --filter=blob:none origin ab2a717f5f92b4688b93dcf821388c29ee4f5b9e
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
git config --global url.https://github.com/.insteadOf git@github.com:
git submodule update --init --depth 1 --recursive
git submodule status
python -m pip install 'numpy<2' 'jax[cpu]==0.4.35' 'optax==0.2.4' 'tensorflow-cpu==2.17.1' 'matplotlib<3.10' scipy
export TF_NUM_INTRAOP_THREADS=1 TF_NUM_INTEROP_THREADS=1 JAX_PLATFORM_NAME=cpu
cd experiments
python -u - <<'PY'
from pathlib import Path
import subprocess,sys,re,json,statistics,os
seeds=Path('seeds').read_text().split();assert len(seeds)==10
measured={}
for method,steps in [('lbfgs',2000)]:
 src='engd_laplace_2d_expes.py' if method=='engd' else 'anagram_laplace_2d_expes.py'
 args=[] if method in ('anagram','engd') else ['--nsteps',str(steps+1),'--expe_name',method+'_laplace_2d_expes','--optimizer',method]
 print('launch',method,steps,flush=True)
 proc=subprocess.Popen([sys.executable,'-u',src,*args],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
 errs=[];times=[];terminal=False
 for line in proc.stdout:
  if 'NGD Iteration:' not in line and 'Total time elapsed:' not in line:
   print(line.rstrip()[:600],flush=True);continue
  if 'NGD Iteration:' in line:
   match=re.search(r'NGD Iteration: (\d+).*?error L2: ([-+0-9.eE]+)',line)
   terminal=bool(match and int(match[1])==steps)
   if terminal:errs.append(float(match[2]));print('terminal error',method,len(errs),errs[-1],flush=True);os.write(3,('terminal error %s %d %r'%(method,len(errs),errs[-1])+chr(10)).encode())
  elif terminal:
   times.append(float(re.search(r'Total time elapsed: ([0-9.]+)s',line)[1]));terminal=False;os.write(3,('seed time %s %d %r'%(method,len(times),times[-1])+chr(10)).encode())
 if proc.wait()!=0:raise RuntimeError('release failed: '+method)
 assert len(errs)==len(times)==10,(len(errs),len(times))
 measured[method]=statistics.median(errs);measured['seconds/'+method]=statistics.median(times)
 print('completed_method',method,json.dumps([errs,times]),flush=True)
 os.write(3,('completed_method %s %s'%(method,json.dumps([errs,times]))+chr(10)).encode())
print('lbfgs arm complete',flush=True)
PY
