"""Check the saved analysis against source columns and the thesis text (standard library)."""
from pathlib import Path
import csv,math
h=Path(__file__).resolve().parent
def read(f):
    with (h/f).open(encoding='utf-8-sig',newline='') as s:return list(csv.DictReader(s))
rows=read('matches.csv')
keys={(r['code'],int(r['year'])):r for r in rows}
assert len(keys)==len(rows)==160
raw={(r['codewb'],int(r['year'])):r['g20_any'] for r in read('findex_extract.csv')}
assert len(raw)==99
ind={(r['Country'],int(r['Year'])):r for r in read('../zero-audit/09_rank_details.csv')if r['scenario']=='baseline'}
assert len(ind)==400 and int(ind['Malaysia',2024]['rank'])==20
for (c,y),r in keys.items():
    assert abs(float(ind[r['economy'],y]['score'])-float(r['dfi']))<1e-9
    if (c,y)not in raw:assert r['status']=='no_row'
    elif raw[c,y]=='NA':assert r['status']=='missing_item'
    else:
        assert r['status']=='matched'
        assert abs(100*float(raw[c,y])-float(r['payment_percent']))<1e-10
    if r['status']!='matched':assert r['payment_percent']==r['payment_rank']==r['dfi_rank']==''
def sample(year):
    return {c:(float(r['dfi']),float(r['payment_percent']))for(c,y),r in keys.items()if year==y and r['status']=='matched'}
def rank(values):
    assert len(set(values))==len(values)
    return [1+sum(v>x for v in values)for x in values]
def rho(data):
    a,b=[rank(v)for v in zip(*data.values())]
    n=len(a)
    return 1-6*sum((i-j)**2 for i,j in zip(a,b))/(n**3-n)
x,y,z=map(sample,[2017,2021,2024])
cm=x.keys()&y.keys()&z.keys()
d={c:(z[c][0]-x[c][0],z[c][1]-x[c][1])for c in x.keys()&z.keys()}
assert len(cm)==25
assert set(sample(2022))=={'TCD','COM','GMB','MRT','NER'}
assert {c for (c,yr),r in keys.items()if r['status']=='missing_item'}=={'BHR','ARE'}
for r in read('changes.csv'):
    assert math.dist(d[r['code']],(float(r['dfi_points']),float(r['payment_percentage_points'])))<1e-10
stats=read('correlations.csv')
summary=(h/'summary.tex').read_text().splitlines()
for i,a in enumerate([x,y,z,d,y|sample(2022),{c:v for c,v in z.items() if c!='PSE'},{c:v for c,v in d.items() if c!='PSE'}]):
    s=stats[i]
    assert len(a)==int(s['n']) and abs(rho(a)-float(s['rho']))<1e-12
    b={c:a[c]for c in cm if c in a}
    assert len(b)==int(s['common_n']) and abs(rho(b)-float(s['common_rho']))<1e-12
    loo=[rho({c:v for c,v in a.items() if c!=j}) for j in a]
    assert all(abs(float(s[k])-v)<1e-12 for k,v in [('omit_one_min',min(loo)),('omit_one_max',max(loo))])
    if i<4: assert f"& {len(a)} & {rho(a):.3f} & {rho(b):.3f}" in summary[i]
assert [round(float(s['rho']),3)for s in stats]==[.752,.680,.730,.598,.791,.715,.602]
assert [round(float(s['common_rho']),3)for s in stats[:4]]==[.550,.656,.544,.545]
lines=(h/'ranks.tex').read_text().splitlines()
assert len(lines)==len(z)==31
gaps={}
for c,i,j in zip(z,rank([v[0]for v in z.values()]),rank([v[1]for v in z.values()])):
    r=keys[c,2024]
    assert (i,j,i-j)==tuple(int(r[k])for k in ('dfi_rank','payment_rank','rank_gap'))
    assert f'& {z[c][0]:.2f} & {z[c][1]:.2f} & {i} & {j} &' in lines[i-1]
    if r['essay2_screen']=='1':gaps[c]=i-j
assert gaps=={'SAU':12,'JOR':3,'TUR':6,'MYS':16}
assert keys['UGA',2024]['rank_gap']=='14'
assert round(z['MYS'][1],2)==77.47 and round(z['SEN'][1],2)==73.48
print('Reconciled all 160 cells, 7 comparisons, 31 rank pairs and 4 matched screen cases.')
