import json, re
from pathlib import Path
p=Path('results/aJ3tiX1Tu4')
log=next(p.glob('aJ*-*.log')); job=json.loads(log.with_suffix('.json').read_text())
reg=json.loads(Path('attempts/aJ3tiX1Tu4/registration.json').read_text())
data={k.replace(' ','_'):float(v) for k,v in re.findall(r'^(coverage gap|size reduction):([\d.eE+-]+)$',log.read_text().split('raw_log_bytes=')[-1],re.M)}
assert job['exit_code']==0 and data.keys()==reg['published'].keys()
ok={k:abs(v-reg['published'][k])<=reg['tolerance'][k] for k,v in data.items()}
out='not reproduced' if data['size_reduction']<=0 else 'reproduced' if all(ok.values()) else 'partially reproduced'
(p/'outcome.json').write_text(json.dumps(dict(id=p.name,outcome=out,claimed=reg['published'],measured=data,within_tolerance=ok,seconds=job['client_elapsed_s'],cost_estimate_usd=job['gross_cost_estimate_usd'],log=log.name,deviations=['Aggregation of released split records. No retraining.','Agg backend, NumPy 1.26.4 and Matplotlib 3.9.4 in isolated Python 3.11 on CPU.']),indent=2)+'\n')
