git init release
cd release
git remote add origin https://github.com/fspinna/pyrregular
git fetch --depth=1 --filter=blob:none origin ef68a051b4a3aaa76413392e862ba5434fde4ba7
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
python -m pip install pyrregular
python -c "import pyrregular; print(pyrregular.__file__); print(len(pyrregular.list_datasets()))"
python -m pip freeze
python - <<'PY'
import pandas as pd,json
t=pd.read_csv('assets/results/f1_mean.csv').drop(columns=['dataset','abbreviation'])
assert t.shape==(34,12) and t.ROCKET.notna().all()
print('missing per method',t.isna().sum().to_dict())
print('complete-case sensitivity',t.dropna().rank(axis=1,ascending=False).mean().to_dict())
r=t.rank(axis=1,ascending=False,method='average',na_option='bottom').mean()
print('all_ranks',r.to_json(double_precision=15))
print('measured',json.dumps({'ROCKET':float(r.ROCKET)}))
print('direction',int(r.ROCKET<r.drop('ROCKET').min()))
PY
