git init release
cd release
git remote add origin https://github.com/DEEP-PolyU/LinearRAG
git fetch --depth=1 --filter=blob:none origin bcc94e66c221f798801255efba09311d6fbcd8d6
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
export HF_HUB_DISABLE_TELEMETRY=1
if ! timeout 65 python -m pip install -r requirements.txt; then
 python -m pip install 'numpy<2' pandas scipy scikit-learn torch==2.4.1 'transformers<4.50' 'sentence-transformers==3.4.1' 'spacy>=3.7,<3.8' python-igraph==0.11.8 openai tqdm pyarrow huggingface-hub
fi
python -m pip install 'pandas==2.2.3' 'pyarrow==17.0.0' 'numpy==1.26.4' 'httpx==0.27.2' 'openai==1.54.5' 'click==8.1.8' 'typer==0.9.4' 'spacy==3.7.5' 'weasel<0.5'
python -m pip install 'https://github.com/explosion/spacy-models/releases/download/en_core_web_trf-3.7.3/en_core_web_trf-3.7.3-py3-none-any.whl'
python - <<'PY'
import pandas as pd,pyarrow
print('parquet versions',pd.__version__,pyarrow.__version__)
df=pd.DataFrame({'probe':[1]});df.to_parquet('/job/probe.parquet')
assert df.equals(pd.read_parquet('/job/probe.parquet'))
PY
python - <<'PY'
from huggingface_hub import snapshot_download,HfApi
for repo,kind,patterns,dst in [('Zly0523/linear-rag','dataset',['2wikimultihop/*'],'dataset'),('sentence-transformers/all-mpnet-base-v2','model',['*.json','*.txt','*.safetensors','1_Pooling/*'],'model/all-mpnet-base-v2')]:
 rev=HfApi().repo_info(repo,repo_type=kind).sha;print('hf revision',repo,rev)
 snapshot_download(repo,repo_type=kind,revision=rev,allow_patterns=patterns,local_dir=dst)
PY
python - <<'PY'
import json
from run import load_dataset,load_embedding_model
from src.config import LinearRAGConfig
from src.LinearRAG import LinearRAG
class Meter:
 def __init__(self):self.calls=[]
 def infer(self,*args,**kwargs):
  self.calls.append(1);raise RuntimeError('LLM requested during indexing or retrieval')
meter=Meter(); qs,passages=load_dataset('2wikimultihop')
assert qs and passages;print('question_count',len(qs),'passages',len(passages),flush=True)
cfg=LinearRAGConfig(dataset_name='2wikimultihop',embedding_model=load_embedding_model('model/all-mpnet-base-v2'),spacy_model='en_core_web_trf',max_workers=2,llm_model=meter)
rag=LinearRAG(cfg);rag.index(passages);print('index_done',len(passages),'calls',len(meter.calls),flush=True)
answers=rag.retrieve(qs)
assert len(answers)==len(qs) and not meter.calls
print('retrieval_done',len(answers),'calls',len(meter.calls))
print('measured',json.dumps(dict.fromkeys(('prompt_tokens','completion_tokens'),len(meter.calls))))
PY
