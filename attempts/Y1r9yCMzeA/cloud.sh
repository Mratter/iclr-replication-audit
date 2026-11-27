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
python -u - <<'PY'
import json,os,multiprocessing as mp
from pathlib import Path
cells=[''.join(c['source']) for c in json.loads(Path('reproduce_tables_1_2.ipynb').read_bytes())['cells']]
models='gpt4,gpt4mini,claude,glm,llama,llama8b,deepseek,qwen72b,mixtral,gemma'
base={};exec(cells[0],base)
def score(pair):
 size,task=pair;ns=dict(base)
 source=cells[1].replace("difficulty = 'hard'",f"difficulty = '{size}'",1)
 source=source.replace('files = os.listdir(path)',"files = [f for f in os.listdir(path) if len(f.split('_'))>1 and f.split('_')[0] in "+repr(models.split(','))+" and f.split('_')[1] == "+repr(task)+"]")
 exec(source,ns)
 assert ns['task_list']==[task],(task,ns['task_list'])
 source=cells[2].replace("if llm == 'problem':","if llm not in "+repr(models.split(','))+":")
 exec(source,ns)
 exec(cells[3].replace(models+',doubao,dsR1',models),ns)
 return size,task,ns['results']
results={'easy':[],'hard':[]}
tasks=['Connected','Diameter','Distance','Neighbor','GED','TSP','MVC','MIS','MCS','MCP']
work=[(size,task) for task in tasks for size in results]
with mp.get_context('fork').Pool(2,maxtasksperchild=1) as pool:
 for size,task,rows in pool.imap_unordered(score,work):
  line='finished_task '+size+' '+task+' metrics '+json.dumps(rows,default=float)
  print(line,flush=True)
  os.write(3,(line+'\n').encode())
  results[size].extend(rows)
m={}
for size,rows in results.items():
 ns=dict(base);ns.update(task_list=tasks,results=rows)
 exec(cells[4],ns);exec(cells[5],ns)
 for group in ('P','NP'):
  for model in models.split(','):
   m[f'{group}/{model}/{size}']=float(ns['average_'+group+'_metrics'][model]['acc'])
print('measured',json.dumps(m))
print('direction',int(all(m[k]>m[k[:-4]+'hard'] for k in m if k.endswith('easy'))))
PY
