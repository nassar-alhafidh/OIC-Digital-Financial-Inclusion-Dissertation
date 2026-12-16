"""Read-only verification of the WGI estimates against two vintages and Essay III.
Run: python compare.py supplied.xlsx 2025.xlsx 2024.xlsx path/to/replication-root
"""
import csv, json, hashlib, sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from statistics import mean,stdev,correlation
from openpyxl import load_workbook
import itertools
here=Path(__file__).resolve().parent
dims='va pv ge rq rl cc'.split()
codes='ALB DZA BHR BGD BEN BFA CMR TCD COM CIV DJI EGY GMB GIN GNB GUY IDN IRQ JOR MYS MDV MLI MRT MAR MOZ NER NGA PAK PSE QAT SAU SEN TGO TUN TUR UGA ARE'.split()
countries="Albania|Algeria|Bahrain|Bangladesh|Benin|Burkina Faso|Cameroon|Chad|Comoros|Cote d'Ivoire|Djibouti|Egypt|Gambia|Guinea|Guinea-Bissau|Guyana|Indonesia|Iraq|Jordan|Malaysia|Maldives|Mali|Mauritania|Morocco|Mozambique|Niger|Nigeria|Pakistan|Palestine|Qatar|Saudi Arabia|Senegal|Togo|Tunisia|Türkiye|Uganda|United Arab Emirates".split('|')
mapping=dict(zip(countries,codes))
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(fn,rr):
    with (here/fn).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rr[0].keys());w.writeheader();w.writerows(rr)
def read(p,old=False):
    wb=load_workbook(p,read_only=True,data_only=True)
    print(p.name,wb.properties.modified,flush=True)
    data={}
    for sh in wb:
        block=sh.iter_rows(values_only=True,max_col=6 if old else 9)
        h=next(block)
        assert (h[5]=='estimate' if old else 'Governance estimate' in h[8])
        for r in block:
            if old:
                code,y,dim,v=r[1],r[3],r[4],r[5]
                if code=='WBG':code='PSE'
            else:
                code,y,dim,v=r[2],r[5],r[6],r[8]
                assert dim==sh.title
            key=(code,int(y),dim)
            assert key not in data
            data[key]=v
    wb.close()
    print(len(data),min(k[1] for k in data),max(k[1]for k in data),flush=True)
    return data
def rnd(v):return v.quantize(Decimal('.01'),rounding=ROUND_HALF_UP)
def avg(a):return sum(a)/len(a)
def main(paths):
    f,new,old,repo=paths
    master=repo/'OIC_Master_Data_with_DFI.xlsx'
    panel=repo/'python/combined_panel_with_trade_income.csv'
    W=repo/'python/W_primary_2015_2023_available.csv'
    data=read(f);arch=read(new);prev=read(old,True)
    diffs=[k for k,v in data.items() if arch.get(k)!=v]
    print('All-field estimate differences',len(diffs),diffs[:6],len(set(data)^set(arch)))
    facts={'sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [f,new,old,master,panel,W]},'upload_rows':len(data),'archive_rows':len(arch),'key_symmetric_diff':len(set(data)^set(arch)),'estimate_diffs':len(diffs)}
    wb=load_workbook(master,read_only=True,data_only=True)
    rr=wb.active.values
    assert next(rr)[4]=='Gov'
    mastervals={(r[0],int(r[1])):r[4] for r in rr}
    wb.close()
    panelrows=rows(panel);panelvals={(r['Country'],int(r['Year'])):float(r['Gov'])for r in panelrows}
    assert len(panelrows)==len(panelvals)==259 and set(panelvals)==set(itertools.product(countries,range(2017,2024)))
    output=[]
    for name,c in mapping.items():
        for year in range(2015,2024):
            group=(name,year)
            def get(s):return [Decimal(str(s[c,year,k])) for k in dims]
            vals=get(data);hist=get(prev);cur=get(arch)
            gov=Decimal(str(mastervals[group]))
            if year>=2017:assert Decimal(str(panelvals[group]))==gov
            late=rnd(avg(vals));early=rnd(avg([rnd(x)for x in vals]))
            output.append(dict(Country=name,Code=c,Year=year,**dict(zip(dims,vals)),Mean=avg(vals),Gov_after=late,Gov_before=early,
              Gov_master=gov,Gov_panel=panelvals.get(group,''),Gov_2025=rnd(avg(cur)),Gov_2024=rnd(avg(hist)),same_dims_2025=int(vals==cur),
              **{'old_'+k:x for k,x in zip(dims,hist)}))
    write('governance_comparison.csv',output)
    for y0 in (2015,2017):
        sub=[r for r in output if r['Year']>=y0];n=len(sub)
        scores=[float(r['Gov_master']) for r in sub];raw=[float(r['Mean'])for r in sub]
        m={k:sum(r[k]==r['Gov_master']for r in sub) for k in ['Gov_after','Gov_before','Gov_2025','Gov_2024']}
        m.update(rows=n,matched_all_6_vs2025=sum(r['same_dims_2025'] for r in sub),corr=correlation(raw,scores),mean=mean(scores),sd=stdev(scores),minimum=min(scores),maximum=max(scores),max_rounding_error=max(abs(a-b) for a,b in zip(raw,scores)))
        facts[str(y0)]=m;print(y0,m)
    print([x for x in output if x['Country']=='Iraq'and x['Year']==2023])
    write('model_inputs.csv',[{k:r[k] for k in ['Country','Year','DFI_Index','Gov','GDPpc','Income_Level']} for r in panelrows])
    (here/W.name).write_bytes(W.read_bytes())
    (here/'data_checks.json').write_text(json.dumps(facts,indent=2)+'\n')
if __name__=='__main__':main(list(map(Path,sys.argv[1:])))
