git init release
cd release
git remote add origin https://github.com/kimhwijin/TimeSeg
git fetch --depth=1 --filter=blob:none origin 9293a5dbb1118de35fe6d310e29ff58ba6a5a310
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
export TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1
python -u - <<'PY'
import json,urllib.request as u,zipfile,shutil
from pathlib import Path
base='https://dataverse.harvard.edu/api/'
url=base+'datasets/:persistentId/?persistentId=doi:10.7910/DVN/B0DEQJ'
try:
 files=json.load(u.urlopen(url,timeout=45))['data']['latestVersion']['files']
except Exception as original:
 print('record API',repr(original),flush=True)
 url=base+'datasets/export?exporter=dataverse_json&persistentId=doi:10.7910/DVN/B0DEQJ'
 files=json.load(u.urlopen(url,timeout=45))['datasetVersion']['files']
out=Path('data/SeqCombSingle');out.mkdir(parents=True,exist_ok=True)
def normalized(s):return ''.join(c.lower() for c in s if c.isalnum())
def relevant(s):return any(k in normalized(s) for k in ('seqcombsingle','seqcombuv'))
print('Dataverse inventory',[(f.get('directoryLabel',''),f['label'],f['dataFile']['id']) for f in files],flush=True)
candidates=[f for f in files if relevant(f.get('directoryLabel','')+'/'+f['label'])]
if not candidates:
 candidates=[f for f in files if f['label'].lower().endswith('.zip') and any(w in f['label'].lower() for w in ('data','synthetic','timex'))]
for f in candidates:
 name=f['label'];file=f['dataFile'];p=Path('/job')/str(file['id'])
 with u.urlopen(base+'access/datafile/'+str(file['id']),timeout=120) as src,p.open('wb') as dst:shutil.copyfileobj(src,dst)
 if name in {f'split={i}.pt' for i in range(1,6)}:p.rename(out/name)
 elif zipfile.is_zipfile(p):
  with zipfile.ZipFile(p) as z:
   for member in z.namelist():
    n=Path(member).name
    if n in {f'split={i}.pt' for i in range(1,6)} and (relevant(member) or relevant(name)):
     with z.open(member) as src,(out/n).open('wb') as dst:shutil.copyfileobj(src,dst)
 if all((out/f'split={i}.pt').exists() for i in range(1,6)):break
assert all((out/f'split={i}.pt').is_file() for i in range(1,6)),'five SeqCombSingle test splits unavailable'
PY
python -m pip install -r requirements.txt
python -u - <<'PY'
import sys,subprocess,json,re,statistics
from pathlib import Path
# Capture the unrounded result from the reporting expression only.
p=Path('main_ppo.py');s=p.read_text()
needle="round(f1_score(gt_mask[saliency_index].squeeze(-1), b_mask[saliency_index].squeeze(-1), average='samples'), 2)"
assert s.count(needle)==1
p.write_text(s.replace(needle,needle[6:-4]))
f1=[]
for fold in range(5):
 subprocess.run([sys.executable,'-u','blackbox_train.py','--model_type','tcn','--fold',str(fold),'--data','SeqCombSingle','--seed','42','--epoch','100'],check=True)
 cmd=[sys.executable,'-u','main.py','--train_type','ppo','--dataset','SeqCombSingle','--split',str(fold),'--mask_type','mean','--epochs','600','--ppo_epochs','4','--max_segment','5','--seg_dist','cat_cat','--batch_size','256','--rollout_len','1024','--weights','1.0,0.3','--threshold','0.3']
 child=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
 scores=[]
 for line in child.stdout:
  if 'Epoch :' in line or 'F1 :' in line or 'Error' in line:print(line.rstrip(),flush=True)
  m=re.match(r'^Ours \| F1 :\s+([\d.eE+-]+)',line)
  if m:scores.append(float(m[1]))
 assert child.wait()==0 and len(scores)==1,(fold,scores)
 f1+=scores;print('fold',fold,'explanation F1',scores[0],flush=True)
print('measured',json.dumps({'TimeSeg':statistics.mean(f1)}))
PY
