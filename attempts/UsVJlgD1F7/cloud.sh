git init release
cd release
git remote add origin https://github.com/tianyao-aka/LIRS
git fetch --depth=1 origin 2888040801cf17ee68f0d48fa1b716a6db847a26
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
python -m pip install -r requirements.txt
cd LIRS/dataset_gen
python gen_struc.py --bias 0.90 --nb_num 3
cd ..
python run_ood_GOOD.py --dataset SPMotif-0.90 --epochs 100 --nlayers 4 --device 0 --ood_path ood_results_GOOD/ --seed 1
