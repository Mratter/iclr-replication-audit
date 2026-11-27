git clone --depth=1 https://github.com/KiljaeL/LOO-StabCP release
cd release
git fetch --depth=1 origin 3b376827c77369dd3079c14734c6282c16901890
git checkout --detach FETCH_HEAD
git rev-parse HEAD
python -m venv /job/env
export PATH=/job/env/bin:$PATH
python -m pip install -r requirements.txt
python -m pip freeze
timeout 60 python -u simul.py || echo "released-run exit $?"
mkdir -p Result
python - <<'PY'
import hashlib, pathlib
src=pathlib.Path('simul.py').read_text()
lines=[]
for line in src.splitlines():
    if ' = OracleCP(' in line or ' = FullCP(' in line:
        continue
    if ' = SplitCP(' in line:
        lines.append('    np.random.choice(n, int(n * 0.7), replace=False)')
        continue
    if line.startswith('saves ='):
        break
    lines.append(line)
lines.extend(["saves = [save_lin_RLM, save_lin_SGD, save_nonlin_RLM, save_nonlin_SGD]",
              "for group, arr in zip(['Linear/RLM','Linear/SGD','Nonlinear/RLM','Nonlinear/SGD'], saves):",
              "    for k,method in [(3,'RO-StabCP'),(4,'LOO-StabCP')]:",
              "        print('times', group+'/'+method, arr[:,k,2].tolist())"])
body='\n'.join(lines)+'\n'
print('paired driver sha256',hashlib.sha256(body.encode()).hexdigest())
pathlib.Path('paired.py').write_text(body)
PY
python -u paired.py
