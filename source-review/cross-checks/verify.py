"""Additional release checks for printed Tables 20 and 30–32. Python standard library."""
import csv
from collections import Counter
from pathlib import Path
from math import log
from statistics import mean, stdev
H=Path(__file__).resolve().parent
S=H.parent
ROOT=S.parent

def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

def table(path):
    return [[v.strip() for v in line.rstrip().rstrip(chr(92)).split("&")]
            for line in (ROOT/path).read_text(encoding="utf-8").splitlines() if "&" in line]

def coverage():
    flags=read(H/"coverage_flags.csv")
    totals=read(S/"OIC17-Coverage-2015-2023.csv")
    assert len(flags)==102 and len(totals)==17
    counts={}
    for r in flags:
        values=[int(r[str(y)]) for y in range(2015,2024)]
        assert set(values)<={0,1}
        counts[r["Economy"],r["Indicator"]]=sum(values)
    assert len(counts)==102
    for row in totals:
        cols=list(row)[1:-1]
        assert all(counts[row["Economy"],k]==int(row[k]) for k in cols)
        assert 54-sum(int(row[k]) for k in cols)==int(row["Missing_cells_out_of_54"])
    assert sum(int(r["Missing_cells_out_of_54"]) for r in totals)==686
    print("Table 30: 17 economies, 918 cells, 686 gaps.")

def panel():
    key=lambda r:(r["Country"],r["Year"])
    model=read(S/"governance/model_inputs.csv")
    trade=read(H/"trade_extract.csv")
    assert len(trade)==len(model)==len(set(map(key,model)))==259
    assert set(map(key,trade))==set(map(key,model))
    assert Counter(r["Year"] for r in trade if not r["Trade_Op_pct"])=={"2022":3,"2023":13}
    summary=table("chapters/essay3/tables/table-04.tex")
    changes=0
    for k,row in zip(("GDPpc","DFI_Index","Gov","Trade_Op_pct","Income_Level"),summary,strict=True):
        x=[float(r[k]) for r in (trade if k=="Trade_Op_pct" else model) if r[k]]
        if k=="GDPpc":
            x=list(map(log,x))
        for v,w in zip((len(x),mean(x),stdev(x),min(x),max(x)),row[1:],strict=True):
            reported=float(w.replace(chr(92)+"(","").replace(chr(92)+")",""))
            assert abs(v-reported)<.001
            changes+=int(round(v,3)!=reported)
    assert changes==6
    print("Table 20: 19 of 25 entries match at displayed precision. Six differ by less than 0.001.")

def zeros():
    ledger=read(S/"zero-audit/13_zero_ledger.csv")
    data=read(S/"governance/OIC_Data_Cleaned_Imputed.csv")
    idx={(r["Country"],r["Year"],k) for r in data for k in list(r)[2:] if float(r[k])==0}
    assert len(idx)==len(ledger)==334
    assert idx=={(r["Country"],r["Year"],r["indicator"]) for r in ledger}
    assert Counter(r["older_status"]for r in ledger)==dict(no_numeric=290,outside_window=32,positive_review=7,**{"below_0.005":5})
    assert Counter(r["later_status"]for r in ledger)==dict(no_numeric=308,positive_review=20,**{"below_0.005":6})
    print("Table 31: 334 zeros reconciled across two releases.")
    estimates={(r["model"],r["term"]):r for r in read(S/"zero-audit/10_spatial_refits.csv")}
    for k,row in zip(("baseline","FAS20","ATM22","mask32"),table("back/zero-sensitivity.tex"),strict=True):
        a,b=estimates[k,"DFI_within"],estimates[k,"Gov_between"]
        for value,s in zip((a["estimate"],a["p_value"],b["estimate"],b["p_value"]),row[1:],strict=True):
            assert format(float(value),"."+str(len(s.split(".")[1]))+"f")==s
    print("Table 32: all 16 entries match the four archived specifications.")

if __name__=="__main__":
    if not __debug__: raise RuntimeError("Checks require assertions.")
    coverage()
    panel()
    zeros()
