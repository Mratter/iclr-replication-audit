git init release
cd release
git remote add origin https://github.com/barahona-research-group/MCbiF
git fetch --depth=1 --filter=blob:none origin 7ff7d1df8ffe4ccc147c3d9be9dbdab1ea327c8b
git sparse-checkout init --no-cone
git sparse-checkout set --no-cone '/src/' '/setup.py' '/README.md' '/experiments/common/' '/experiments/regression/sankey_task_evaluation.ipynb' '/experiments/regression/results/features/N5_M20*'
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
python -m pip install '.[sankey]' pandas
cd experiments/regression
mkdir -p data
python -u - <<'PY'
import sys,time,json
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score,mean_squared_error
sys.path.insert(0,'..')
from common import sampling,sankey_crossing,data_preprocessing
from common.entropy import nce_ttprime
p=sampling.all_partitions(range(5))
counts=np.array([len(p[k]) for k in range(1,4)])
rng=np.random.default_rng(42)
nce=np.load('results/features/N5_M20_nce.npy',mmap_mode='r')
import multiprocessing as mp
import contextlib,os
def label(row):
 i,part=row
 # The released OmicsSankey helper uses global NumPy draws for the layouts.
 np.random.seed(42+i)
 with open(os.devnull,'w') as sink,contextlib.redirect_stdout(sink),contextlib.redirect_stderr(sink):
  stats=sankey_crossing.compute_omics_sankey(sankey_crossing.compute_sankey(part))
 second=int(stats['Stage 2 Crossing'])
 return second if second>0 else int(stats['Stage 1 Crossing'])
assert len(nce)==20000
features=[sampling.sample_trajectory(counts,5,20,p,rng) for _ in range(20000)]
for i in (0,1,25,999,19999):
 np.testing.assert_allclose(nce_ttprime(features[i]),nce[i],equal_nan=True)
 print('verified feature row',i,flush=True)
with mp.get_context('fork').Pool(3) as pool:
 labels=[]
 for v in pool.imap(label,enumerate(features),chunksize=8):
  labels.append(v)
  if len(labels)%1000==0:print('completed crossing labels',len(labels),flush=True)
assert len(labels)==20000
np.save('data/N5_M20_partitions.npy',np.array(features))
np.save('data/N5_M20_y_crossing.npy',np.array(labels))
cells=json.loads(Path('sankey_task_evaluation.ipynb').read_text())['cells']
for idx in (3,5,7):exec(''.join(cells[idx]['source']))
table,pred=lr_baseline(5,20)
y=data_preprocessing.prepare_data_vectors(5,20)[1]
print(table.to_string(index=False))
m={k:float(r2_score(y,v)) for k,v in pred.items()}
print('measured',json.dumps(m))
print('direction',int(all(m['HF0 & HF1 Stacked']>v for k,v in m.items() if k!='HF0 & HF1 Stacked')))
PY
