git init release
cd release
git remote add origin https://github.com/yandex-research/tabred
git fetch --depth=1 --filter=blob:none origin b5ef15b3749f30da7a1eb8fba21a5b54d706bf32
git sparse-checkout set --no-cone '/paper/tool/' '/paper/lib/' '/paper/exp/**/report.json'
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
cd paper
export PYTHONPATH=$PWD
python tool/tables-gen.py || echo "unmodified table driver exit $?"
python - <<'PY'
from pathlib import Path
import ast,json,statistics
tree=ast.parse(Path('tool/tables-gen.py').read_text())
datasets=next(ast.literal_eval(node.value) for node in tree.body if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name) and node.targets[0].id=='datasets')
assert len(datasets)==8
methods={'baseline':('mlp','evaluation'),'mlp_ensemble':('mlp','ensemble-5'),'mlp_plr':('mlp-plr','evaluation'),'mlp_plr_ensemble':('mlp-plr','ensemble-5'),'tabr':('tabr','evaluation'),'xgboost':('xgboost_','evaluation')}
scores={}
for dataset in datasets:
 means={}
 for name,(model,stage) in methods.items():
  records=list(Path('exp',model,dataset,stage).glob('*/report.json'))
  assert records,(model,dataset,stage)
  values=[float(json.loads(p.read_bytes())['metrics']['test']['score']) for p in records]
  print('signed_scores',dataset,name,sorted(values))
  means[name]=statistics.mean(values)
 for name,v in means.items():
  if name!='baseline':scores.setdefault('temporal/'+name,[]).append(100*(v-means['baseline'])/abs(means['baseline']))
for key in scores:assert len(scores[key])==8
print('measured',json.dumps({k:statistics.mean(v) for k,v in scores.items()}))
print('available_variants',sorted(p.name for p in Path('exp').iterdir() if p.is_dir()))
print('random_variants',sorted(p.name for p in Path('exp/temporal-shift-analysis/mlp').glob('maps-routing-random-*')))
PY
