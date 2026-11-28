git init release
cd release
git remote add origin https://github.com/Utah-Math-Data-Science/UnitSphere
git fetch --depth=1 --filter=blob:none origin c54be6c4c377d1383225ed73de1d59e62aa58a54
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
git clone https://github.com/chaitjo/geometric-gnn-dojo /job/geometric-gnn-dojo
git -C /job/geometric-gnn-dojo checkout e1c710ec8016cabe547f696bfc9cfdc259a46b91
if ! cp ext/train_mse_utils.py /job/geometric-gnn-dojo/experiments/utils/train_utils.py; then
 git fetch --depth=1 origin 0c4083f4d6d2a901b595cbb070ad6e72c473fa1f
 git show FETCH_HEAD:ext/train_mse_utils.py > /job/geometric-gnn-dojo/experiments/utils/train_utils.py
 git show FETCH_HEAD:ext/comenet.py > /job/geometric-gnn-dojo/models/comenet.py
fi
# The archived ext/comenet.py at 0c4083f begins its import on line 2 with "m torch_cluster"; restore the keyword only.
sed -i '2s/^m torch_cluster import radius_graph$/from torch_cluster import radius_graph/' /job/geometric-gnn-dojo/models/comenet.py
python -m py_compile /job/geometric-gnn-dojo/models/comenet.py
echo 'from models.comenet import ComENetModel' >> /job/geometric-gnn-dojo/models/__init__.py
if ! timeout 80 python -m pip install -r requirements.txt; then
 python -m pip install 'numpy<2' 'setuptools<81' wheel
 python -m pip install torch==1.13.1+cu116 --extra-index-url https://download.pytorch.org/whl/cu116
 python -m pip install torch_scatter torch_sparse torch_cluster torch_spline_conv --only-binary=:all: -f https://data.pyg.org/whl/torch-1.13.0+cu116.html
 python -m pip install 'torch_geometric==2.2.0' 'e3nn==0.5.1' ogb ase sympy networkx matplotlib scipy pandas tqdm scikit-learn hydra-core tensorboard plotly
fi
ln -s /job/release /job/UnitSphere
python -u - <<'PY'
import json,sys,statistics
from pathlib import Path
sys.path.insert(0,'/job/geometric-gnn-dojo')
cells=json.loads(Path('docs/UnitSphere_3DMeasure.ipynb').read_text())['cells']
def cell(i):
 return ''.join(cells[i]['source']).replace('/root/workspace','/job')
import os;os.write(3,('stage notebook cells start'+chr(10)).encode())
for i in (5,6,7,8,9,11):exec(cell(i))
os.write(3,('stage notebook cells done'+chr(10)).encode())
exec(cell(13).split('# Create dataset')[0])
src=cell(16).replace('range(5,11)','[5]')
src+='\n      return test_acc\n'
exec(src)
m={}
for model in ('empnn','mpnn','dimenet','spherenet','comenet'):
 for g in (['unitsphere'] if model=='empnn' else ['radius','knn','voronoi']):
  scores=run(model,[g],None if model in ('empnn','mpnn') else 'cutoff')
  assert len(scores)==10
  m[model+'/'+g]=statistics.mean(float(v) for v in scores)
  print('ten trials',model+'/'+g,json.dumps(scores),flush=True)
  import os;os.write(3,('ten trials '+model+'/'+g+' '+json.dumps(scores)+chr(10)).encode())
print('measured',json.dumps(m))
print('direction',int(all(m['empnn/unitsphere']<v for k,v in m.items() if k!='empnn/unitsphere')))
PY
