if ! command -v git >/dev/null; then apt-get update -qq && apt-get install -y -qq git curl; fi
git init release
cd release
git remote add origin https://github.com/aitianma/MixLinear
git fetch --depth=1 --filter=blob:none origin 42dbb98a5bbe64c13bc75b3cc07a9dc4acf20106
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv --system-site-packages /job/env
export PATH=/job/env/bin:$PATH
mkdir -p dataset
curl -fsSL https://raw.githubusercontent.com/zhouhaoyi/ETDataset/HEAD/ETT-small/ETTh1.csv -o dataset/ETTh1.csv
echo 'f18de3ad269cef59bb07b5438d79bb3042d3be49bdeecf01c1cd6d29695ee066  dataset/ETTh1.csv' | sha256sum -c -
git clone --filter=blob:none --no-checkout https://github.com/lss-1138/SparseTSF /job/baseline
git -C /job/baseline checkout --detach 956823c43739ffd95f89d0c2b3c73897a37a1c07
python -m pip install numpy==1.26.4 pandas==1.5.3
python -m pip install -r requirements.txt
python -m pip freeze
export PYTHONUNBUFFERED=1
python - <<'PY'
import json,re,subprocess,sys,os
from pathlib import Path
from types import SimpleNamespace
import torch
assert torch.cuda.is_available()
print(torch.cuda.get_device_name(0))
measured={}
for model,repo in (('MixLinear','/job/release'),('SparseTSF','/job/baseline')):
 os.chdir(repo)
 for h,(lpf,alpha) in zip((96,192,336,720),((1,.95),(5,.95),(2,.99),(19,.99))):
  if h==720:
   code=f'from models.{model} import Model; from types import SimpleNamespace; m=Model(SimpleNamespace(seq_len=720,pred_len=720,enc_in=7,period_len=24,lpf={lpf},alpha={alpha},model_type="linear",individual=False));print(sum(p.numel() for p in m.parameters() if p.requires_grad))'
   val=subprocess.check_output([sys.executable,'-c',code],text=True)
   measured[model+'/params']=int(val.strip().splitlines()[-1])
   print('parameter count',model, measured[model+'/params'])
  args=['--is_training','1','--root_path','/job/release/dataset/','--data_path','ETTh1.csv','--model_id',f'ETTh1_720_{h}','--model',model,'--data','ETTh1','--features','M','--seq_len','720','--pred_len',str(h),'--period_len','24','--enc_in','7','--train_epochs','30','--itr','1','--batch_size','256','--num_workers','0','--gpu','0']
  args+=(['--patience','10','--learning_rate','0.03','--lpf',str(lpf),'--alpha',str(alpha)] if model=='MixLinear' else ['--patience','5','--learning_rate','0.02','--model_type','linear'])
  print('run',args,flush=True)
  run=subprocess.run([sys.executable,'-u','run_longExp.py',*args],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
  print(run.stdout[-4500:],flush=True);run.check_returncode()
  value=re.findall(r'mse:\s*([0-9.eE+-]+)',run.stdout,re.I)[-1]
  measured[model+'/'+str(h)]=float(value)
  print('cell',model,h,value,flush=True)
print('measured',json.dumps(measured))
print('direction',int(all(measured['MixLinear/'+k]<measured['SparseTSF/'+k] for k in ('96','192','336','720','params'))))
PY
