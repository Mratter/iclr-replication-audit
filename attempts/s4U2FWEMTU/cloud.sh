git init release
cd release
git remote add origin https://github.com/xiannanhuang/ADAPT-Z
git fetch --depth=1 origin f5b70e1127daeb0e9e07b72bf6f4c8393776bb3b
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
python -m pip install --index-url https://download.pytorch.org/whl/cpu torch
python -m pip install pandas numpy pyyaml scikit-learn
python train_basemodel.py
