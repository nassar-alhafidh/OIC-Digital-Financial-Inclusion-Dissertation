"""Rebuild chapter VI and Appendix F tables using Python 3.10+ (standard library)."""
from pathlib import Path
import csv,hashlib,sys,statistics as st
from decimal import Decimal as D
from itertools import groupby
H=Path(__file__).resolve().parent
ROOT=H.parents[1]
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f)
def write(name,rows):
    with (H/name).open('w',encoding='utf-8',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
country={r['Country']:r['Code']for r in read(H/'../governance/governance_comparison.csv')}
country.update(Afghanistan='AFG',Libya='LBY',Sudan='SDN')
names={c:k for k,c in country.items()}
assert len(names)==len(country)==40
dfi={}
for r in read(H/'../zero-audit/19_scores.csv'):
    key=country[r['Country']],int(r['Year'])
    assert key not in dfi
    dfi[key]=D(r['archived'])
assert len(dfi)==400
flags={country[r['Country']] for r in read(H/'../zero-audit/11_screen_2024.csv') if r['scenario']=='baseline' and r['candidate']=='True'}
assert len(flags)==8
years=(2017,2021,2022,2024)
if len(sys.argv)>1:
    # Optional re-extraction from the original World Bank CSV.
    src=Path(sys.argv[1])
    expected=(H/'sha256.txt').read_text().split()[0]
    if hashlib.sha256(src.read_bytes()).hexdigest()!=expected:
        raise ValueError('This CSV is not the archived release. Check vintage before reusing it.')
    extract={}
    for r in read(src):
        c,y=r['codewb'],int(r['year'])
        if r['group']==r['group2']=='all' and c in names and y in years:
            assert (c,y)not in extract
            extract[c,y]={k:r[k]for k in ['countrynewwb','codewb','year','group','group2','g20_any']}
    write('findex_extract.csv',[extract[k]for k in sorted(extract)])
survey={}
for r in read(H/'findex_extract.csv'):
    key=r['codewb'],int(r['year'])
    assert key not in survey and key[0] in names and r['group']==r['group2']=='all'
    survey[key]=r['g20_any']
def status(c,y):
    if (c,y)not in survey:return 'no_row'
    return 'missing_item' if survey[c,y] in ('','NA','..') else 'matched'
def values(c,y):
    s=D(survey[c,y])
    assert 0<=s<=1
    return dfi[c,y],100*s
def ranks(pairs,j):
    ordered=sorted(pairs,key=lambda c:-pairs[c][j])
    out={}
    for _,group in groupby(ordered,lambda c:pairs[c][j]):
        block=list(group)
        place=D(len(out))+D(1+len(block))/2
        for k in block:out[k]=place
    return out
sets={y:{c:values(c,y)for c in sorted(names) if status(c,y)=='matched'} for y in years}
assert not set(sets[2021])&set(sets[2022])
common=set(sets[2017])&set(sets[2021])&set(sets[2024])
change={c:tuple(b-a for a,b in zip(sets[2017][c],sets[2024][c]))for c in sorted(set(sets[2017])&set(sets[2024]))}
def rho(p):
    x,z=ranks(p,0),ranks(p,1)
    n=len(p)
    rc=st.correlation([float(x[c])for c in p],[float(z[c])for c in p])
    if len(set(x.values()))==len(set(z.values()))==n:
        assert abs(rc-float(1-6*sum((x[c]-z[c])**2 for c in p)/(n*(n*n-1))))<1e-12
    return rc
def estimate(label,p):
    subset={c:v for c,v in p.items() if c in common}
    loo=[rho({c:v for c,v in p.items() if c!=i}) for i in p]
    return dict(comparison=label,n=len(p),rho=rho(p),common_n=len(subset),common_rho=rho(subset) if len(subset)>2 else '',omit_one_min=min(loo),omit_one_max=max(loo))
out=[]
for y,p in sets.items():
    a,b=ranks(p,0),ranks(p,1)
    for c in sorted(names):
        out.append(dict(code=c,economy=names[c],year=y,status=status(c,y),dfi=dfi[c,y],payment_percent=p[c][1] if c in p else '',dfi_rank=a.get(c,''),payment_rank=b.get(c,''),rank_gap=a[c]-b[c] if c in p else '',common_2017_2021_2024=int(c in common),essay2_screen=int(c in flags)if y==2024 else ''))
write('matches.csv',out)
a,b=ranks(change,0),ranks(change,1)
write('changes.csv',[dict(code=c,economy=names[c],dfi_points=v[0],payment_percentage_points=v[1],dfi_change_rank=a[c],payment_change_rank=b[c])for c,v in change.items()])
results=[estimate(y,sets[y]) for y in (2017,2021,2024)]+[estimate('2017-2024 change',change)]
assert len(common)==25
for desc,p in [('2021 plus 2022 matched in own year',sets[2021]|sets[2022]),('2024 excluding PSE',sets[2024]),('change excluding PSE',change)]:
    results.append(estimate(desc,{c:v for c,v in p.items() if not ('PSE' in desc and c=='PSE')}))
write('correlations.csv',results)
end=chr(92)*2
(H/'summary.tex').write_text(''.join(f"{s} & {r['n']} & {r['rho']:.3f} & {r['common_rho']:.3f} {end}\n" for s,r in zip(['2017','2021','2024','Change, 2017--2024'],results)),encoding='utf-8')
body=[]
rows=sorted([r for r in out if r['year']==2024 and r['status']=='matched'],key=lambda r:r['dfi_rank'])
for r in rows:
    name=r['economy'].replace("Cote d'Ivoire","Côte d’Ivoire")
    if r['essay2_screen']:name+=r'\textsuperscript{*}'
    gap=int(r['rank_gap'])
    body.append(f"{name} & {r['dfi']:.2f} & {r['payment_percent']:.2f} & {r['dfi_rank']} & {r['payment_rank']} & "+(f"\\({gap:+d}\\)" if gap else '0')+' '+end+'\n')
(H/'ranks.tex').write_text(''.join(body),encoding='utf-8')
print((H/'correlations.csv').read_text())
