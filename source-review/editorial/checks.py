"""Check existing figure series against the archived study files. No channel analysis for 2015."""
from pathlib import Path
import csv,statistics as st,re,math
H=Path(__file__).resolve().parent
ROOT=H.parents[1]
def read(f):
    with (H.parent/f).open(encoding='utf-8-sig',newline='')as s:return list(csv.DictReader(s))
def table(n,k):
    text=(ROOT/f'chapters/essay{n}/tables/table-{k:02d}.tex').read_text()
    rows=text.split(r'\midrule')[1].split(r'\bottomrule')[0]
    return [[s.strip().replace(r'\(-\)','-')for s in line.split('\\\\')[0].split('&')]for line in rows.splitlines()if '&'in line]
ranks=read('zero-audit/09_rank_details.csv')
D={(r['Country'],int(r['Year'])):float(r['archived']) for r in read('zero-audit/19_scores.csv')}
assert len(D)==400
years=list(range(2015,2025))
R={};spearman=[]
for year in years:
    panel=sorted([r for r in ranks if r['scenario']=='baseline' and int(r['Year'])==year],key=lambda r:r['Country'])
    scores=[D[r['Country'],year] for r in panel]
    assert len(set(scores))==40
    R[year]=[1+sum(u>v for u in scores) for v in scores]
    assert R[year]==[int(float(r['rank']))for r in panel]
    rho=st.correlation(R[2015],R[year])
    assert abs(rho-(1-6*sum((a-b)**2 for a,b in zip(R[2015],R[year]))/(40*(40**2-1))))<1e-12
    spearman.append(rho)
assert round(spearman[-1],4)==0.2512
A=read('governance/OIC_Data_Cleaned_Imputed.csv')
assert len(A)==400
keys=list(A[0])[2:]
assert [s.split('_')[0]for s in keys]==['Mobile','ATMs','Internet','Mobile','Mobile','Value']
V=[[float(r[k]) for r in A] for k in keys]
C=[[float(v)for v in row[1:]]for row in table(1,11)]
assert len(C)==6 and all(len(t)==6 for t in C)
for i,x in enumerate(V):
    for j,y in enumerate(V):
        assert abs(st.correlation(x,y)-C[i][j])<.000501
weights=[float(row[2]) for row in table(1,8)]
assert len(weights)==6 and abs(sum(weights)-.9999)<1e-12
base=[r for r in read('zero-audit/11_screen_2024.csv') if r['scenario']=='baseline']
assert len(base)==40
proxy={r['Country']:(float(r['B']),float(r['M']))for r in base}
raw={r['Country']:[float(r[k])for k in keys]for r in A if r['Year']=='2024'}
assert set(proxy)==set(raw)
# Compare the file to both standard-deviation conventions to identify its scale.
def diff(sd):
    columns=list(zip(*raw.values()))
    residual=[]
    for name,obs in raw.items():
        z=[(v-st.mean(col))/sd(col) for v,col in zip(obs,columns)]
        residual.append(math.dist((st.mean(z[1:3]),st.mean([z[i]for i in [0,3,4,5]])),proxy[name]))
    return max(residual)
if __name__=='__main__':print('maximum error, sample vs population SD',diff(st.stdev),diff(st.pstdev))
assert min(diff(st.stdev),diff(st.pstdev))<1e-8
order=sorted(proxy,key=lambda c:-proxy[c][1])
gaporder=sorted(proxy,key=lambda c:proxy[c][1]-proxy[c][0])
flags={r['Country'] for r in base if r['candidate']=='True'}
assert len(flags)==8 and 'Maldives'in flags and order[10:12]==['Uganda','Cameroon']
mobile=set(order[:10])
low={c for c,(b,m)in proxy.items() if b<st.median(b for b,m in proxy.values()) and m<st.median(m for b,m in proxy.values())}
assert low=={'Chad','Sudan','Mauritania','Afghanistan'}
def proper(c):return c.replace("Cote d'Ivoire","Côte d’Ivoire")
assert [proper(c)for c in order[:10]]==[r[0]for r in table(2,3)]
assert gaporder[:10]==[r[0]for r in table(2,2)]and gaporder[10:12]==['Indonesia','Tunisia']
for r in table(2,2):
    b,m=proxy[r[0]]
    assert abs(b-m-float(r[3]))<.00051
importance=[float(r[1])for r in table(2,4)]
assert len(importance)==6 and importance==sorted(importance,reverse=True)
if __name__=='__main__':
    print('Spearman',spearman)
    print('2024 classifications',len(mobile),len(flags),len(low),len(proxy)-len(mobile|flags|low))
    print('Table 11 and tables 14–16 checked. Printed weights sum to',sum(weights))
