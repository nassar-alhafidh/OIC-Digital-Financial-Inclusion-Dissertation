"""Check the fixed DFI regressor independently of the governance calculations."""
from pathlib import Path
import numpy as np
import json,csv,hashlib
H=Path(__file__).resolve().parent
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
file=H/'OIC_Data_Cleaned_Imputed.csv'
rows=read(file)
cols=list(rows[0])[2:]
assert len(cols)==6
x=np.array([[float(r[c]) for c in cols]for r in rows])
key=lambda r:(r['Country'],r['Year'])
assert len(rows)==len(set(map(key,rows)))==400
z=(x-x.mean(0))/x.std(0,ddof=0)
d,Q=np.linalg.eigh(z.T@z/(len(z)-1))
ids=np.flatnonzero(d>1)[::-1]
assert len(ids)==2
sq=(Q[:,ids]*np.sqrt(d[ids]))**2
w=sq/sq.sum(0)@(d[ids]/d[ids].sum())
w4=w.round(4)
source=next(r for r in read(H.parent/'zero-audit/08_pca.csv')if r['scenario']=='baseline')
assert np.array_equal(w4,[float(source[c])for c in cols])
raw=z@w4
scores=dict(zip(map(key,rows),100*(raw-raw.min())/np.ptp(raw)))
checks={}
for p,k,n in [(H.parent/'zero-audit/19_scores.csv','archived',400),(H/'model_inputs.csv','DFI_Index',259)]:
    rr=read(p)
    assert len(rr)==n
    diff=max(abs(scores[key(r)]-float(r[k]))for r in rr)
    assert diff<1e-9
    checks[k]={'N':n,'max_abs_difference':float(diff)}
out=dict(input_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),retained=d[ids].tolist(),
         variance_fraction=float(d[ids].sum()/d.sum()),weights=dict(zip(cols,w.tolist())),checks=checks)
print(out)
(H/'fixed_dfi.json').write_text(json.dumps(out,indent=2)+'\n')
