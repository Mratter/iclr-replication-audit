git init release
cd release
git remote add origin https://github.com/FFmgll/GraphSHAP-IQ
git fetch --depth=1 --filter=blob:none origin 6756d9597971f3b27796017f7165224834636ec4
git sparse-checkout set --no-cone /graph_shapiq_experiments/complexity_plot.py /results/complexity_analysis/
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
python -m pip install 'numpy<2' 'pandas<2' 'matplotlib<3.9' scipy
python -m pip freeze
cd graph_shapiq_experiments
mkdir -p ../results/complexity_analysis/plots
python complexity_plot.py || echo "full plotting script exit $?"
python - <<'PY'
import json, glob, numpy as np, pandas as pd
from complexity_plot import plot_trend_curve
scores={}
for k in range(1,5):
 f=f'../results/complexity_analysis/complexity_BZR_{k}.csv'
 t=pd.read_csv(f)
 t['log10_budget']=np.log10(t['budget'].astype(float))
 v=t.groupby('n_players').log10_budget.median()
 print(f, len(t), len(v), 'node-group medians',v.to_dict())
 scores[str(k)]=float(plot_trend_curve(v.index,v,'black',type='log'))
print('measured',json.dumps(scores))
PY
