git init release
cd release
git remote add origin https://github.com/rxu0112/WR-CP
git fetch --depth=1 --filter=blob:none origin 1800f607cf48cc860d3ff9c232121df7fcc496dc
git sparse-checkout set --no-cone /README.md /main/plot_main_result.py /main/main_result/
git checkout --detach FETCH_HEAD
git rev-parse HEAD
git ls-tree -r HEAD main/main_result
test "$(git ls-tree -r HEAD main/main_result | wc -l)" -eq 60
python -m venv /job/env
/job/env/bin/pip install numpy==1.26.4 matplotlib==3.9.4
/job/env/bin/pip freeze
/job/env/bin/python main/plot_main_result.py
