git init release
cd release
git remote add origin https://github.com/ai4co/real-routing-nco
git fetch --depth=1 --filter=blob:none origin 823d510dadf4dd711730ec4fbf337c356a0de6ae
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
python -m pip install -e .
python -m pip install orjson
python - <<'PY'
from huggingface_hub import hf_hub_download
tasks=('atsp','rcvrp','rcvrptw');splits=('in_distribution','out_of_distribution','in_distribution_cluster')
for t in tasks:
 hf_hub_download('ai4co/rrnco',f'checkpoints/{t}/epoch_199.ckpt',revision='adaf653c459fd3fa71fee762f1c3ad6d7c6c05e2',local_dir='.')
 for s in splits:
  hf_hub_download('ai4co/rrnco',f'test_data/{t}/{t}_n100_seed3333_{s}.npz',repo_type='dataset',revision='075bc5b24d9565485a1dac9c5323195ff3fb2591',local_dir='.')
PY
export TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1
python -u - <<'PY'
import subprocess,sys,re,numpy as np,json
from pathlib import Path
m={}
for t in ('atsp','rcvrp','rcvrptw'):
 for s in ('in_distribution','out_of_distribution','in_distribution_cluster'):
  filename=f'test_data/{t}/{t}_n100_seed3333_{s}.npz';key=t+'/'+s
  with np.load(filename,allow_pickle=False) as d:print('input fields',key,d.files,flush=True)
  cmd=[sys.executable,'test.py','--problem',t,'--datasets',filename,'--checkpoint',f'checkpoints/{t}/epoch_199.ckpt','--batch_size','32']
  print('run',cmd,flush=True)
  r=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
  print(r.stdout[-2200:],flush=True);r.check_returncode()
  m[key+'/cost']=float(re.findall(r'Average cost:\s*([-+0-9.eE]+)',r.stdout)[-1])
  print('cell',key,m[key+'/cost'],flush=True)
print('measured',json.dumps(m))
PY
