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
features=[]; labels=[]; blocks=[]
assert len(nce)==20000
for i in range(20000):
    part=sampling.sample_trajectory(counts,5,20,p,rng)
    if i in (0,1,25,999,19999):
        np.testing.assert_allclose(nce_ttprime(part),nce[i],equal_nan=True)
        print('verified feature row',i,flush=True)
    if i%10==0: start=time.monotonic()
    stats=sankey_crossing.compute_omics_sankey(sankey_crossing.compute_sankey(part))
    second=int(stats['Stage 2 Crossing'])
    labels.append(second if second>0 else int(stats['Stage 1 Crossing']))
    features.append(part)
    if i%10==9 and i<60:
        blocks.append(time.monotonic()-start)
        print('ten label seconds',blocks[-1],flush=True)
    if i==59:
        projected=min(blocks[1:])*2000
        print('fastest warm block projected seconds',projected,flush=True)
        if projected>14400: raise SystemExit(43)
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
