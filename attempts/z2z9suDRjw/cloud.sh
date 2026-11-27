git init release
cd release
git remote add origin https://github.com/naver/goal-co
git fetch --depth=1 --filter=blob:none origin f9bd6ae5cc540d664f6da908d375a4d45ab82805
git sparse-checkout set --no-cone '/*.py' '/requirements.txt' '/learning/' '/model/' '/utils/' '/pretrained/' '/data/*_test.npz'
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
python -m pip install -r requirements.txt
python -m pip freeze
python - <<'PY'
from pathlib import Path
import numpy as np,subprocess,json,re,sys
tasks={'tsp':'atsp100','cvrp':'cvrp100','cvrptw':'cvrptw100','op':'op100','kp':'kp100','mvc':'mvc100','upms':'upms100_20','jssp':'jssp10_10'}
m={}
for task,data in tasks.items():
 filename=f'data/{data}_test.npz'
 with np.load(filename,allow_pickle=False) as dataset:print('test archive',task,dataset.files)
 for which in ('single','multi'):
  checkpoint=f'pretrained/single_task/{task}.best' if which=='single' else 'pretrained/multi.best'
  cmd=[sys.executable,'test.py','--problems',task,'--test_datasets',filename,'--test_datasets_size','128','--pretrained_model',checkpoint,'--seed','0','--test_batch_size','16']
  print('command',cmd,flush=True)
  p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
  print(p.stdout[-4500:],flush=True);p.check_returncode()
  val=float(re.findall(r'test_opt_gap_'+task+r':\s*([-+0-9.eE]+)',p.stdout)[-1]);m[which+'/'+task]=val
  print('cell',which,task,val,flush=True)
print('measured',json.dumps(m))
PY
