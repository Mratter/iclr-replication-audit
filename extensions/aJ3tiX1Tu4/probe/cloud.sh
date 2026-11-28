if ! command -v git >/dev/null; then apt-get update -qq && apt-get install -y -qq git; fi
git init release
cd release
git remote add origin https://github.com/rxu0112/WR-CP
git fetch --depth=1 --filter=blob:none origin 1800f607cf48cc860d3ff9c232121df7fcc496dc
git checkout --detach FETCH_HEAD
git rev-parse HEAD
grep -hE "^(import|from) " module.py main/WRCP_main.py | sort -u
python -m pip install -q 'numpy<2' scipy pot pandas scikit-learn matplotlib
export PYTHONPATH=$PWD
start=$(date +%s.%N)
echo "probe_start $start"
python -u main/WRCP_main.py --dataset airfoil --version v1 2>&1 | grep -vE "^ +[0-9]" | tail -40
end=$(date +%s.%N)
echo "probe_version_seconds $(python -c "print($end-$start)")"
