git init release
cd release
git remote add origin https://github.com/dyu62/3D_polyhedron
git fetch --depth=1 origin 94030b14b224e765f1c37a856ccf2291e370f0b7
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.4.1 torchvision==0.19.1 torchaudio==2.4.1
python -m pip install --only-binary=:all: --find-links https://data.pyg.org/whl/torch-2.4.0+cpu.html torch-scatter torch-sparse
python -m pip install torch-geometric pandas scikit-learn tqdm matplotlib tensorboard
python train.py
