if ! command -v git >/dev/null; then apt-get update -qq && apt-get install -y -qq git; fi
git init release
cd release
git remote add origin https://github.com/luo-huan-123/BTTA-DG
git fetch --depth=1 --filter=blob:none origin 5932d026bbd8a7de106d31a6d264f4f4924537e4
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv --system-site-packages /job/env
export PATH=/job/env/bin:$PATH
if ! python -m pip install -r requirements.txt; then
  python -m pip install numpy==1.26.4 pandas scipy scikit-learn tqdm openpyxl moabb==1.1.1 mne einops pyriemann==0.6
fi
export MNE_DATA=/job/home/mne
mkdir -p "$MNE_DATA"
python -u - <<'PY'
from download_data import dataset_to_file
dataset_to_file('BNCI2014001',True)
from pretrain_SincAdaptNet import train_and_save
train_and_save('BNCI2014001')
PY
sed "s/\["CUDA_VISIBLE_DEVICES"\] = "1"/["CUDA_VISIBLE_DEVICES"] = "0"/" BTTA_DG.py > /job/release/audit_eval.py
python -u audit_eval.py
python - <<'PY'
import pandas as pd,json
df=pd.read_excel('BTTA-DG_BNCI2014001.xlsx')
assert set(df['Subject'])==set(range(1,10))
v=df['Accuracy'];assert v.between(0,1).all()
print('subject_accuracy',list(v))
print('measured',json.dumps({'BTTA-DG':float(v.mean())}))
PY
