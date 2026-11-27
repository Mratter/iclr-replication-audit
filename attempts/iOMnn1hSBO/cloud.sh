git init release
cd release
git remote add origin https://github.com/cmpatino/utility_driven_prediction
git fetch --depth=1 --filter=blob:none origin f584ba664bdf9b965e91bfc363dc0dc40a602be5
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
export HF_HUB_DISABLE_TELEMETRY=1
if ! python -m pip install -r requirements.txt; then
 python -m pip install numpy==1.26.4 pandas==2.2.1 scipy==1.13.1 scikit-learn python-dotenv tqdm pyarrow==16.1.0 huggingface-hub wandb networkx
fi
python -m pip freeze
cd src
python - <<'PY'
from huggingface_hub import HfApi,snapshot_download
rev=HfApi().dataset_info('cmpatino/utility_driven_prediction').sha
print('HF revision',rev)
snapshot_download(repo_id='cmpatino/utility_driven_prediction',repo_type='dataset',revision=rev,allow_patterns=['utility_input_artifacts/init_scores_cifar/*'],local_dir='.')
PY
# Limit the default process Pool size used by this release.
mkdir -p /job/hostlimits
echo 'import os; os.cpu_count=lambda: 2' > /job/hostlimits/sitecustomize.py
export PYTHONPATH=/job/hostlimits
# The initial run above is archived. Keep the full method grid so the RNG advances identically.
# Skip unused methods immediately after their calibration split. They do not modify rng afterward.

python - <<'PY'
import json
p=json.load(open('configs/cifar.json'));p.update(n_trials=10);json.dump(p,open('ten.json','w'))
PY
python - <<'PY'
from pathlib import Path
p=Path('main.py')
s=p.read_text()
marker='        loss = getattr(losses, loss_function)'
assert s.count(marker)==1
Path('matched_grid.py').write_text(s.replace(marker, "        if loss_function not in ('Cumulative','NeymanPearson'):\n            continue\n"+marker))
PY
python matched_grid.py ten.json --log_parquet
python - <<'PY'
from pathlib import Path
import json,pandas as pd
paths=[p for p in Path('results').glob('*/size_loss.parquet') if json.loads((p.parent/'config.json').read_text())['n_trials']==10]
assert len(paths)==1
t=pd.read_parquet(paths[0]);t=t[t.fold=='test'];m={}
for name,method,lam in [('base','Cumulative',0),('penalized','Cumulative',.01),('ratio_method','NeymanPearson',0)]:
 v=t[(t.loss_function==method)&(t['lambda']==lam)].groupby('trial_idx').sum_penalties.mean()
 assert len(v)==10;print(name,v.to_dict());m[name]=float(v.median())
print('measured',json.dumps(m));print('direction',int(m['ratio_method']<m['penalized']<m['base']))
PY
