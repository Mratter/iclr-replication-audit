git init release
cd release
git remote add origin https://github.com/huangJC0429/MisD-CLIP
git fetch --depth=1 --filter=blob:none origin 02960e9058f631e2a4c2c1bb82de8246c71801ba
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
if ! timeout 180 bash -e setup.sh; then
 python -m pip install 'pip<24.1' wheel gdown
 python -m pip install torch==1.9.1+cu111 torchvision==0.10.1+cu111 -f https://download.pytorch.org/whl/torch_stable.html
 python -m pip install -r requirements.txt
 python -m pip install importlib_metadata pytorch-metric-learning
fi
python -m pip install gdown
if ! gdown 1_ns7regg8dfAAGmYcmCXa5ryuJeOoug- -O /job/framed.zip; then
 curl -fL --retry 1 'https://drive.usercontent.google.com/download?id=1_ns7regg8dfAAGmYcmCXa5ryuJeOoug-&export=download&confirm=t' -o /job/framed.zip || true
fi
python -u - <<'PY'
import shutil,zipfile,urllib.request as u
from pathlib import Path
out=Path('data/DTD');out.mkdir(parents=True,exist_ok=True)
if zipfile.is_zipfile('/job/framed.zip'):
 with zipfile.ZipFile('/job/framed.zip') as z:
  files=[n for n in z.namelist() if 'dtd' in [v.lower() for v in Path(n).parts] and '__MACOSX' not in n]
  assert files
  for n in files:
   parts=Path(n).parts;ix=next(j for j,v in enumerate(parts) if v.lower()=='dtd');p=out.joinpath(*parts[ix+1:])
   assert p.resolve().is_relative_to(out.resolve())
   if not n.endswith('/'):
    p.parent.mkdir(parents=True,exist_ok=True)
    with z.open(n) as src,p.open('wb') as dst:shutil.copyfileobj(src,dst)
else:
 # The paper specifies the original ELEVATER train/validation/test splits.
 base='https://cvinthewildeus.blob.core.windows.net/datasets/classification/dtd_20211007/'
 def fetch(name,dst):
  print('ELEVATER fetch',name,flush=True)
  with u.urlopen(base+name,timeout=40) as src,dst.open('wb') as target:shutil.copyfileobj(src,target)
 fetch('labels.txt',out/'class_names.txt')
 for split in ('train','val','test'):
  fetch(split+'.txt',out/(split+'.txt'));archive=Path('/job')/(split+'.zip');fetch(split+'.zip',archive)
  with zipfile.ZipFile(archive) as z:
   for row in (out/(split+'.txt')).read_text().splitlines():
    name=row.rsplit(' ',1)[0].split('@')[-1]
    assert name in z.namelist()
    dst=out/split/name;assert dst.resolve().is_relative_to(out.resolve())
    dst.parent.mkdir(parents=True,exist_ok=True)
    with z.open(name) as src,dst.open('wb') as f:shutil.copyfileobj(src,f)
 assert len((out/'class_names.txt').read_text().splitlines())==47
print('DTD image files',len(list(out.rglob('*.jpg'))))
PY
export VIS_ENCODER='ViT-B/32' DATASET_NAME=DTD SPLIT_SEED=500 MODEL=clip DATASET_DIR=./data OPTIM_SEED=1
python -u - <<'PY'
import re,subprocess,sys,json
from pathlib import Path
# Observe the release's actual logits and class indices at the reporting boundary.
p=Path('methods/main_CLIP.py');s=p.read_text()
mark='    model.plot_acc_predicted_class(prob_preds, numeric_testlabels)'
assert s.count(mark)==1
p.write_text(s.replace(mark,'''    from sklearn.metrics import roc_auc_score
    scores=torch.as_tensor(prob_preds).softmax(1);conf,idx=scores.max(1)
    print('baseline_auroc',roc_auc_score(idx.detach().cpu().numpy()==numeric_testlabels,conf.detach().cpu().numpy()))
'''+mark))
m={}
for name,cmd in [('clip',[sys.executable,'-u','run_main_clip.py','--model_config','clip_config.yml','--learning_paradigm','trzsl']),('lmn',['bash','scripts/our_scripts/run_ssl_cali.sh'])]:
 run=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True);print(run.stdout[-4800:],flush=True);run.check_returncode()
 pat='baseline_auroc ' if name=='clip' else 'AUROC: '
 m[name]=float(re.findall(pat+r'([-+0-9.eE]+)',run.stdout)[-1]);print('completed_method',name,m[name],flush=True)
print('measured',json.dumps(m));print('direction',int(m['lmn']>m['clip']))
PY
