if ! command -v git >/dev/null; then apt-get update -qq && apt-get install -y -qq git curl; fi
git init release
cd release
git remote add origin https://github.com/CIAM-Group/SIL
git fetch --depth=1 --filter=blob:none origin 9ec783e90a1631f7b95f84eb20f8f9751cb45c10
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv --system-site-packages /job/env
export PATH=/job/env/bin:$PATH
python -m pip install 'numpy<2' matplotlib gdown scipy tqdm
mkdir -p TSP/data/test_set TSP/Test_All/result
gdown --retries 2 1TQmRcND4C384IymYYsiwsTJ2kpvDFTjr -O TSP/data/test_set/MCTS_tsp1000_test_concorde.txt
gdown --retries 2 1nT2_JkghMjasHpZY2i_dhrGnhvbOlxTV -O TSP/Test_All/result/checkpoint-tsp1k.pt
sha256sum TSP/data/test_set/* TSP/Test_All/result/checkpoint-tsp1k.pt
cat > /job/release/audit_tsp.py <<'PY'
import importlib,sys,json
from pathlib import Path
release=Path.cwd();sys.path.insert(0,str(release))
m={}
for budget in (100,):
 module=importlib.import_module('TSP.Test_All.'+('test_PRC' if budget else 'test'))
 module.datas={1000:['/data/test_set/MCTS_tsp1000_test_concorde.txt',128,8]}
 oracle,cost,gap=module.main_test('./result/checkpoint-tsp1k.pt',1000,True,1000,budget,bool(budget))
 k='prc'+str(budget) if budget else 'greedy'
 m['oracle']=float(oracle);m[k+'/cost']=float(cost);m[k+'/gap']=float(gap)
 print('completed_policy',k,oracle,cost,gap,flush=True)
 import os;os.write(3,('completed_policy %s %r %r %r'%(k,float(oracle),float(cost),float(gap))+chr(10)).encode())
print('measured',json.dumps(m))
PY
python -u /job/release/audit_tsp.py
