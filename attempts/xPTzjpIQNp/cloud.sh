git init release
cd release
git remote add origin https://github.com/FMLYD/PSW-I
git fetch --depth=1 origin 60b2a02a29490a27cebf49c5d842c3034c4cf603
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
python -m pip install torch numpy pyyaml pandas pot pypots pygrinder hyperimpute
sh scripts/etth1.sh
