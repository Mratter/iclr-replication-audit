git init release
cd release
git remote add origin https://github.com/fspinna/pyrregular
git fetch --depth=1 origin ef68a051b4a3aaa76413392e862ba5434fde4ba7
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
python -c "import csv; from pathlib import Path; rows=list(csv.reader(Path('assets/results/f1_mean.csv').open())); print('header:',rows[0]); print('matrix dimensions:',len(rows)-1,len(rows[0])-1)"
python -m pip install pyrregular
python -c "from pyrregular import list_datasets; print(len(list_datasets()))"
