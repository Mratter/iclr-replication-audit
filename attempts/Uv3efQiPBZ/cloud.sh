if ! command -v git >/dev/null; then apt-get update -qq && apt-get install -y -qq git; fi
git init release
cd release
git remote add origin https://github.com/Jayaos/flow_cp
git fetch --depth=1 --filter=blob:none origin 7f214bd9ce4cf4f3a5c0bf2246c9c102335b33e0
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv --system-site-packages /job/env
export PATH=/job/env/bin:$PATH
if ! timeout 75 python -m pip install -r requirements.txt; then
 python -m pip install numpy==1.26.4 torchdiffeq==0.2.5 torchdyn==1.0.6 zuko==1.2.0 einops scipy pandas matplotlib scikit-learn tqdm seaborn pot torchmetrics==1.6.0
fi
python -m pip freeze
python -u - <<'PY'
import json,pickle
from pathlib import Path
import numpy as np,torch
assert torch.cuda.is_available()
cells=json.loads(Path('fcp_implementation_example.ipynb').read_bytes())['cells']
ns={}
for j in [2,4,5,6,7,8,9]:
 print('notebook cell',j,flush=True)
 exec(compile(''.join(cells[j]['source']),f'author cell {j}','exec'),ns)
records=[]
for f in range(5):
 p=Path(f'results/wind/loo_2d/{f}/fcp_wind_2d_1.1w_evaluation_result.pkl')
 with p.open('rb') as stream:r=pickle.load(stream)
 row=[float(r['empirical_coverage']),float(np.mean(r['est_region_size_list']))]
 print('fold',f,row);records.append(row)
print('measured',json.dumps(dict(zip(('coverage','size'),np.mean(records,axis=0).tolist()))))
PY
