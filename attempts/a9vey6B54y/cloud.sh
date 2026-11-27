if ! command -v git >/dev/null; then apt-get update -qq && apt-get install -y -qq git curl; fi
git init release
cd release
git remote add origin https://github.com/cwang-nus/PN-Train
git fetch --depth=1 --filter=blob:none origin 7344a558ccf9b0dac275a36abcfbda98d9068b1f
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv --system-site-packages /job/env
export PATH=/job/env/bin:$PATH
python -m pip install gdown pyyaml pandas numpy==1.26.4 scikit-learn scipy einops matplotlib holidays tensorboard tqdm
mkdir -p datasets/metro-traffic checkpoints/traffic
gdown --retries 2 17nayFLjuRYmjXWWGntNkMtEo3XYNktfK -O datasets/metro-traffic/traffic.npz
gdown --retries 2 11luN1KlGdzDrRIF753PypbvChsoRNG99 -O checkpoints/traffic/checkpoint.pth
sha256sum datasets/metro-traffic/traffic.npz checkpoints/traffic/checkpoint.pth
python -u - <<'PY'
import json,re,sys,subprocess
records={}
common=['--method','pn','--data','metro-traffic','--root_path','./datasets','--save_path','results/','--checkpoint_path','./checkpoints/traffic/checkpoint.pth']
for mode in ('test','finetune'):
 run=subprocess.run([sys.executable,'-u','main.py','--mode',mode,*common],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
 print(run.stdout[-9500:],flush=True);run.check_returncode()
 for name,period in [('holiday','holiday'),('general','ordinary')]:
  label=name+' after test' if mode=='test' else name+(' data' if name=='holiday' else '')+' after finetune'
  lines=[l for l in run.stdout.splitlines() if label in l and 'mae:' in l.lower()]
  if mode=='finetune' and len(lines)>1:
   lines=[l for l in lines if 'type holiday' in l or 'type ho,' in l]
  assert len(lines)==1,(mode,label,lines)
  v=float(re.search(r'mae:\s*([-+0-9.eE]+)',lines[0],re.I)[1]);records[('pre_pno' if mode=='test' else 'pn')+'/'+period]=v
  print('cell',mode,period,v,flush=True)
print('measured',json.dumps(records))
print('direction',int(all(records['pn/'+d]<records['pre_pno/'+d] for d in ('holiday','ordinary'))))
PY
