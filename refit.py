"""Independent Gaussian spatial random-intercept ML and paired sensitivity runs.
Python 3.10+, NumPy and SciPy. All inputs for this step are beside this file.
"""
import csv,json,sys
from pathlib import Path
import numpy as np
import scipy
from scipy.optimize import minimize_scalar
from scipy.stats import norm
from decimal import Decimal as D
H=Path(__file__).resolve().parent
def load(f):
    with (H/f).open(encoding='utf-8-sig',newline='') as g:return list(csv.DictReader(g))
def save(f,rows):
    with (H/f).open('w',encoding='utf-8',newline='') as g:
        w=csv.DictWriter(g,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
Wrows=load('W_primary_2015_2023_available.csv')
names=[r['Country'] for r in Wrows]
W=np.array([[float(r[c]) for c in names] for r in Wrows])
N,T=len(W),7
assert N==37 and np.allclose(W.sum(1),1) and np.allclose(W.diagonal(),0)
def arrange(filename):
    rows=load(filename)
    keys={(r['Country'],int(r['Year'])):r for r in rows}
    assert len(keys)==len(rows)
    return [keys[c,t] for t in range(2017,2024) for c in names]
p=arrange('model_inputs.csv')
q=arrange('governance_comparison.csv')
def col(v,k):return np.array([float(r[k]) for r in v]).reshape(T,N)
G=col(p,'Gov')
A=np.array([[float(r[k]) for k in ('va','pv','ge','rq','rl','cc')] for r in q])
full=A.mean(axis=1).reshape(T,N)
assert np.array_equal(G,np.round(full,2))
assert np.array_equal(G,col(q,'Gov_panel')) and np.array_equal(G,col(q,'Gov_after'))
early=np.round(A.round(2).mean(1),2).reshape(T,N)
rounds=[]
for r,e,a in zip(q,early.ravel(),A):
    vals=[D(r[k]).quantize(D('.01')) for k in ('va','pv','ge','rq','rl','cc')]
    v=sum(vals)/6
    rounds.append(dict(Country=r['Country'],Year=r['Year'],Gov=r['Gov_panel'],after=r['Gov_after'],early_numpy=e,
                       early_decimal_even=v.quantize(D('.01')),early_decimal_away=r['Gov_before'],halfway=int(abs(v*100)%1==D('.5'))))
save('rounding_check.csv',rounds)
for key in list(rounds[0])[3:]:
    print(key,sum(int(r[key]) if key=='halfway' else float(r[key])==float(r['Gov']) for r in rounds))
dfi=col(p,'DFI_Index');income=col(p,'Income_Level')
y=np.log(col(p,'GDPpc'))
assert np.all(income==income[0]) and np.isfinite(y).all()
# The random-intercept covariance has two eigenspaces, with eigenvalues
# sigma_e^2 (within) and sigma_e^2 + T*sigma_a^2 (between). Centred year
# indicators absorb no intercept, so both regressions can be profiled exactly.
I=np.eye(N)
L=np.linalg.eigvals(W)
def demean(x):return x-x.mean(axis=0)
def design(g):
    d=demean(dfi)
    time=np.repeat(demean(np.eye(T)[:,1:]),N,axis=0)
    xw=np.column_stack((d.ravel(),(d@W.T).ravel(),demean(g).ravel(),time))
    xb=np.column_stack((np.ones(N),dfi.mean(axis=0),g.mean(axis=0),income[0]))
    return xw,np.linalg.pinv(xw),xb,np.linalg.pinv(xb)
def fit(Y,des,info=False):
    xw,pw,xb,pb=des
    xy=np.column_stack((Y.ravel(),(Y@W.T).ravel())).reshape(T,N,2)
    yw=demean(xy).reshape(T*N,2);yb=xy.mean(axis=0)
    bw=pw@yw;bb=pb@yb
    ew=yw-xw@bw;eb=yb-xb@bb
    ss=[ew.T@ew/(N*(T-1)),eb.T@eb/N]
    nn=[N*(T-1),N]
    def objective(rho):
        z=np.array([1.,-rho])
        return sum(n*.5*np.log(z@s@z) for s,n in zip(ss,nn))-T*np.log(np.abs(1-rho*L)).sum()
    opt=minimize_scalar(objective,bounds=(-.98,.98),method='bounded',options={'xatol':1e-11})
    if not opt.success or abs(opt.x)>=.979999:raise ValueError(opt.message)
    r=opt.x;z=np.array([1.,-r])
    assert T*(z@ss[1]@z)>z@ss[0]@z, 'Random-intercept boundary'
    bw0,bb0=bw@z,bb@z
    coef=np.r_[r,bw0[:3],bb0[1:]]
    if not info:return coef
    # Inverse observed Hessian using the profile curvature and db/drho.
    curvature=T*np.real(((L/(1-r*L))**2).sum())
    errors=[]
    for s,n,x,b in zip(ss,nn,[xw,xb],[bw,bb]):
        v=z@s@z
        curvature+=n*(s[1,1]/v-2*((s@z)[1]/v)**2)
        errors.append(v*np.diag(np.linalg.inv(x.T@x)))
    dr=np.r_[1,-bw[:3,1],-bb[1:,1]]
    se=np.sqrt(np.r_[0,errors[0][:3],errors[1][1:]]+dr**2/curvature)
    fitted=(xw@bw0).reshape(T,N)+(xb@bb0)
    residual=Y-r*(Y@W.T)-fitted
    return coef,se,fitted,residual
seed=20261009
B=399
draws=np.random.default_rng(seed).integers(0,N,(B,N))
terms=['rho','DFI_within','W_DFI_within','Gov_within','DFI_between','Gov_between','Income_Level']
records=[];boot=[]
for label,g in [('panel',G),('unrounded',full),('2024_archive',col(q,'Gov_2024'))]:
    des=design(g)
    est,se,fitted,residual=fit(y,des,True)
    multiplier=np.linalg.inv(I-est[0]*W)
    assert np.allclose(y,(fitted+residual)@multiplier.T)
    bs=np.array([fit((fitted+residual[:,idx])@multiplier.T,des) for idx in draws])
    lo,hi=np.quantile(bs,[.025,.975],axis=0)
    for b,vec in enumerate(bs):boot.append(dict(version=label,draw=b+1,**dict(zip(terms,vec))))
    for j,t in enumerate(terms):
        row=dict(version=label,term=t,estimate=est[j],se=se[j],p=2*norm.sf(abs(est[j]/se[j])),lower=lo[j],upper=hi[j])
        records.append(row)
        print(label,t,*[round(float(x),7) for x in list(row.values())[2:]])
save('wgi_model_results.csv',records)
save('trajectory_draws.csv',boot)
(H/'run_info.json').write_text(json.dumps(dict(python=sys.version.split()[0],numpy=np.__version__,scipy=scipy.__version__,seed=seed,replications=B,order=names),indent=2)+'\n')
