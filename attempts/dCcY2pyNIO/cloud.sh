git init release
cd release
git remote add origin https://github.com/LJC-FVNR/In-context-Time-Series-Predictor
git fetch --depth=1 origin 91da21052adaf8c993745d751250b94dc340ed61
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
cd ICTSP
python -m pip install -r requirements.txt
bash scripts/ICTSP/ictsp_full.sh
