echo "stage: fetch release" >&3
git init release
cd release
git remote add origin https://github.com/RobertoNeglia/reservoir-conformal-prediction
git fetch --depth=1 --filter=blob:none origin 1d8e560b77890ee1fc7acad591d33b7b3e4b694f
git sparse-checkout set --no-cone /environment.yaml /README.md /data/solar/ '/reservoir_conformal_prediction/*.py' /reservoir_conformal_prediction/configs/ /reservoir_conformal_prediction/src/ /reservoir_conformal_prediction/logs/base/solar/rnn/2025-07-16/17-55-58/
git checkout --detach FETCH_HEAD
git rev-parse HEAD
git ls-tree -r HEAD data/solar reservoir_conformal_prediction/logs/base/solar/rnn/2025-07-16/17-55-58
cd /job
curl -fsSL https://conda.anaconda.org/conda-forge/linux-64/micromamba-2.10.0-0.tar.bz2 -o micromamba.tar.bz2
echo '9a97976244929bbae28fb1fae504e74a3e7e6d1932870e3a03321f01b7fbd07b  micromamba.tar.bz2' | sha256sum -c -
tar -xjf micromamba.tar.bz2 bin/micromamba
export MAMBA_ROOT_PREFIX=/job/mamba
py=/job/env/bin/python
cd /job/release/reservoir_conformal_prediction
export PYTHONPATH=/job/release
run_paper() {
 "$py" run_RExCP_sampling.py src_dir=/job/release/reservoir_conformal_prediction/logs/base/solar/rnn/2025-07-16/17-55-58 dataset=solar add_exogenous=False conformal_predictor=rexcp_sampling_solar_rnn sampler=solar_rnn +seed=0
}
echo "stage: released environment" >&3
if timeout 270 /job/bin/micromamba --no-rc create -y -p /job/env -f /job/release/environment.yaml && run_paper; then exit 0; fi
echo "stage: runtime-only recovery" >&3
python -m venv /job/runtime
py=/job/runtime/bin/python
"$py" -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.4.1+cpu
"$py" -m pip install --only-binary=:all: --find-links https://data.pyg.org/whl/torch-2.4.0+cpu.html torch-scatter==2.1.2+pt24cpu torch-sparse==0.6.18+pt24cpu
"$py" -m pip install 'https://codeload.github.com/TorchSpatiotemporal/tsl/tar.gz/c46a23ee1b95674cfcbb00a60cecf9c2ad06c9bc' numpy==1.26.4 pandas==2.2.3 tables==3.10.2 scipy==1.15.2 torch-geometric==2.6.1 torchmetrics==1.6.3 pytorch-lightning==2.5.1 wandb==0.19.8 scikit-learn==1.6.0 hydra-core==1.3.2 einops==0.8.1 matplotlib==3.10.1 openpyxl==3.1.5
"$py" -m pip freeze
run_paper
