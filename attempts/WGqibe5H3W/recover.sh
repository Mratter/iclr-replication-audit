#!/bin/sh
set -eu
python -m venv /job/runtime
py=/job/runtime/bin/python
"$py" -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.4.1+cpu
"$py" -m pip install --only-binary=:all: --find-links https://data.pyg.org/whl/torch-2.4.0+cpu.html torch-scatter==2.1.2+pt24cpu torch-sparse==0.6.18+pt24cpu
"$py" -m pip install 'https://codeload.github.com/TorchSpatiotemporal/tsl/tar.gz/c46a23ee1b95674cfcbb00a60cecf9c2ad06c9bc' numpy==1.26.4 pandas==2.2.3 tables==3.10.2 scipy==1.15.2 torch-geometric==2.6.1 torchmetrics==1.6.3 pytorch-lightning==2.5.1 wandb==0.19.8 scikit-learn==1.6.0 hydra-core==1.3.2 einops==0.8.1 matplotlib==3.10.1 openpyxl==3.1.5
"$py" -m pip freeze
