git init release
cd release
git remote add origin https://github.com/squareRoot3/GraphArena
git fetch --depth=1 --filter=blob:none origin f460b25406d447a752baf650d1cebb3c8ac4f15c
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
python -m pip install gdown pandas numpy networkx pybind11 rdkit matplotlib munkres fast-tsp scipy wheel setuptools
if ! python -m pip install --no-build-isolation graph-walker; then
 # The scoring notebook does not generate graph walks. Preserve a failing guard if it ever requests one.
 mkdir /job/optional
 echo 'def random_walks(*args, **kwargs): raise RuntimeError("graph generation requested during scoring")' > /job/optional/walker.py
 export PYTHONPATH=/job/optional
fi
fetch_archive() {
 if ! gdown --retries 2 "$1" -O "$2"; then
  curl --fail --location --retry 2 "https://drive.usercontent.google.com/download?id=$1&export=download&confirm=t" -o "$2"
 fi
 unzip -tq "$2" | tail -n 1
}
fetch_archive 1NjULkBbM3kS15Q_1YVcPmTQ-DWiNJM9r dataset.zip
fetch_archive 1UCwDj-3Tod_sKVFrWzsQ_l7crOajTFv_ results.zip
unzip -qo dataset.zip
unzip -qo results.zip
cd reproduce
python - <<'PY'
import json,os
from pathlib import Path
c=json.loads(Path('reproduce_tables_1_2.ipynb').read_bytes())['cells']
m={}
for size in ('hard','easy'):
 ns={}; os.chdir('/job/release/reproduce')
 for j,cell in enumerate(c[:6]):
  src=''.join(cell['source'])
  if j==1 and size=='easy': src=src.replace("difficulty = 'hard'","difficulty = 'easy'",1)
  exec(compile(src,f'author-cell-{j}','exec'),ns)
 for g in ('P','NP'):
  for k,v in ns['average_'+g+'_metrics'].items():
   if k in ('claude','gpt4','gpt4mini','glm','llama','llama8b','qwen72b','deepseek','mixtral','gemma'):
    m[f'{g}/{k}/{size}']=float(v['acc'])
print('measured',json.dumps(m))
print('direction',int(all(m[k]>m[k[:-4]+'hard'] for k in m if k.endswith('easy'))))
PY
