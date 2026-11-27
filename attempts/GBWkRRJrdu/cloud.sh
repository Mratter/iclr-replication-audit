git init release
cd release
git remote add origin https://github.com/csiro-funml/generativebo
git fetch --depth=1 --filter=blob:none origin f28a6f216ba531ecd31c141f1f9a3a310a917bf5
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
if ! timeout 140 python -m pip install -r requirements.txt; then
 git config --global url.https://github.com/.insteadOf ssh://git@github.com/
 git config --global --add url.https://github.com/.insteadOf git@github.com:
 python -m pip install -r requirements.txt
fi
python -m pip freeze
for seed in 42 666 121 11 391; do
 python try_aloha.py --solver genbo --utility PI --loss RobustPreferenceLoss --reg-factor 0.01 --lr 0.1 --percentile-min 0.50 --percentile-max 0.95 --seed "$seed" --logdir "audit-results/genbo/$seed"
 python try_aloha.py --solver randmut --seed "$seed" --logdir "audit-results/randmut/$seed"
 python try_aloha.py --solver vsd --seed "$seed" --logdir "audit-results/vsd/$seed"
 python try_aloha.py --solver cbas --percentile-min 0.80 --percentile-max 0.99 --seed "$seed" --logdir "audit-results/cbas/$seed"
done
python - <<'PY'
import json,numpy as np
from pathlib import Path
m={}
for solver in ('genbo','randmut','vsd','cbas'):
 vals=[]
 for seed in (42,666,121,11,391):
  files=list(Path('audit-results',solver,str(seed)).rglob('*.npz'))
  assert len(files)==1,files
  y=np.load(files[0],allow_pickle=False)['y']; vals.append(float(5-np.max(y)))
 print(solver, vals); m[solver]=float(np.mean(vals))
print('measured',json.dumps(m))
print('direction',int(m['genbo']<m['randmut'] and m['genbo']<m['cbas'] and m['genbo']>=m['vsd']))
PY
