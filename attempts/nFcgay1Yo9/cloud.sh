git init release
cd release
git remote add origin https://github.com/Jianglin954/SFGL
git fetch --depth=1 --filter=blob:none origin 33351790bf8ebcd041ae415f15e20acb33d4c02a
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
python -m pip install 'numpy<2' 'scikit-learn==1.4.2' 'scipy<1.14'
python -c 'from core.data_utils.load import load_data; load_data("cora")' || echo "released loader exit $?"
if curl -fsSL --retry 2 https://linqs-data.soe.ucsc.edu/public/lbc/cora.tgz -o /job/cora.tgz; then
 tar -xzOf /job/cora.tgz cora/cora.content > /job/cora.content
else
 curl -fsSL https://raw.githubusercontent.com/tkipf/pygcn/master/data/cora/cora.content -o /job/cora.content
fi
sha256sum /job/cora.content
python - <<'PY'
import ast,hashlib,json
from pathlib import Path
import numpy as np
from sklearn.neighbors import kneighbors_graph
s=Path('core/utils.py').read_text()
fn=[n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef) and n.name=='nearest_neighbors'];assert len(fn)==1
ns={'np':np,'kneighbors_graph':kneighbors_graph}
exec(compile(ast.Module(body=fn,type_ignores=[]),'core/utils.py','exec'),ns)
features=np.loadtxt('/job/cora.content',usecols=range(1,1434),dtype=np.float32)
assert features.shape==(2708,1433)
adj=ns['nearest_neighbors'](features,5,'cosine')
np.fill_diagonal(adj,0);assert np.all(adj.sum(1)==5)
degree=adj.sum(0).astype(int)
assert sum(degree)==2708*5
print('in-degree counts',np.bincount(degree).tolist())
for bins in (10,20,30):
 edges=np.geomspace(1,degree.max()+1,bins+1)
 counts,_=np.histogram(degree,bins=edges)
 obs=counts>0
 x=np.sqrt(edges[:-1]*edges[1:])[obs];y=np.log((counts[obs]/np.diff(edges)[obs])/len(degree))
 power=np.polyfit(np.log(x),y,1);exp=np.polyfit(x,y,1)
 rss_power=np.sum((np.polyval(power,np.log(x))-y)**2);rss_exp=np.sum((np.polyval(exp,x)-y)**2)
 print('fit',bins,-power[0],rss_power,rss_exp)
 if bins==20:
  print('measured',json.dumps({'alpha':float(-power[0])}));print('direction',int(rss_power<rss_exp))
PY
