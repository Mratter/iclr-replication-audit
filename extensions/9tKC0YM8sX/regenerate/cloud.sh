git init release
cd release
git remote add origin https://github.com/FFmgll/GraphSHAP-IQ
git fetch --depth=1 --filter=blob:none origin 6756d9597971f3b27796017f7165224834636ec4
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu --extra-index-url https://pypi.org/simple
python -m pip install pandas numpy matplotlib networkx scikit-learn torch_geometric tqdm scipy colour
python -m pip freeze | grep -iE "^(torch|torch.geometric|numpy|pandas|scipy)=="
export PYTHONPATH=$PWD
cd graph_shapiq_experiments
mkdir -p ../results/complexity_analysis/regenerated
python -u - <<'PY'
import json,os,time,numpy as np,pandas as pd
import complexity_analysis as ca
from complexity_plot import plot_trend_curve
from shapiq.explainer.graph import get_explanation_instances
graphs=get_explanation_instances('BZR');print('BZR graphs',len(graphs),flush=True)
for k in (1,2,3,4):
    released=f'../results/complexity_analysis/complexity_BZR_{k}.csv'
    keep=open(released).read() if os.path.exists(released) else None
    t0=time.monotonic();ca.evaluate_complexity('BZR',k,graphs);dt=time.monotonic()-t0
    new=pd.read_csv(released,index_col=0)
    if keep is not None:
        old=pd.read_csv(pd.io.common.StringIO(keep),index_col=0)
        same=int((old['budget'].values==new['budget'].values).sum()) if len(old)==len(new) else -1
        print('exact_match depth',k,'rows',len(new),'equal_budget_rows',same,'released_rows',len(old),flush=True)
    new['log10_budget']=np.log10(new['budget'].astype(float))
    v=new.groupby('n_players').log10_budget.median()
    naive=float((v.values<v.index.values*np.log10(2)).mean())
    r2=float(plot_trend_curve(v.index,v,'black',type='log'))
    print('depth',k,'seconds',round(dt,2),'graphs',len(new),'size_groups',len(v),'r2',r2,'share_groups_below_naive',naive,flush=True)
    print('medians',k,json.dumps({str(a):float(b) for a,b in v.items()}),flush=True)
PY
