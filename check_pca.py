"""Audit printed weights and archived scores (Python 3.9+, standard library).

Run from any directory. Outputs go beside this script. The raw 400 x 6
indicator panel is not an input. No PCA or econometric model is re-fitted.
"""
from pathlib import Path
from decimal import Decimal as D, getcontext
import csv
import json
getcontext().prec = 36
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = HERE.parent / "zero-audit"
TOL = D("1e-9")


def require(test, message):
    if not test:
        raise ValueError(message)


def table(essay, number):
    path = ROOT / "chapters" / ("essay%d" % essay) / "tables" / ("table-%02d.tex" % number)
    for row in path.read_text(encoding="utf-8").splitlines():
        if "&" in row and row.strip().endswith(r"\\") and not row.startswith("\\"):
            yield [cell.strip().replace(r"\(-\)", "-") for cell in row.strip()[:-2].split("&")]


def records(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def norm(values):
    total = sum(values)
    return [v/total for v in values]


def check():
    names = ["Internet_Penetration", "ATMs_per_100k", "Mobile_Transactions_per_1k",
             "Value_of_Transactions_GDP", "Mobile_Accounts_per_1k", "Mobile_Agents_per_100k"]
    eig = [D(row[1]) for row in table(1,6) if row[0] in ("PC1","PC2")]
    load = list(table(1,7))
    require([r[0].split()[0] for r in load] == ["Internet","ATMs","Mobile","Mobile","Mobile","Value"], "Table 7 order")
    require([r[0] for r in load[2:5]] == ["Mobile Agents","Mobile Accounts","Mobile Transactions"], "Loadings out of sequence")
    sq = [[D(load[i][k])**2 for i in (0,1,4,5,3,2)] for k in (1,2)]
    a = norm(eig)
    direct = norm([sum(ak*x for ak,x in zip(a,col)) for col in zip(*sq)])
    within = [sum(ak*x for ak,x in zip(a,col)) for col in zip(*map(norm,sq))]
    printed = [D(row[2]) for row in table(1,8)]
    third = [D(row[2]) for row in table(3,3)]
    base, = [r for r in records("08_pca.csv") if r["scenario"]=="baseline"]
    require(printed == third == [D(base[n]) for n in names], "Weights differ from the six archived coefficients")
    require(sum(printed)==D("0.9999"), "Unexpected total of rounded coefficients")
    require(len(eig)==2 and all(abs(sum(v)-1)<D('1e-29') for v in (direct,within)), "Bad normalisation")
    output = []
    appendix = (ROOT/"back/pca-check.tex").read_text(encoding="utf-8")
    for name,d,w,t in zip(names,direct,within,printed):
        require(f"& {d:.6f} & {w:.6f} & {t:.4f}" in appendix, "Appendix G differs at "+name)
        output.append([name,f"{d:.12f}",f"{w:.12f}",str(t),f"{abs(d-t):.12f}",f"{abs(w-t):.12f}"])
    scores = records("19_scores.csv")
    countries = {r["Country"] for r in scores}
    keys = {(r["Country"],int(r["Year"])) for r in scores}
    require(len(scores)==400 and len(countries)==40 and keys=={(c,t) for c in countries for t in range(2015,2025)}, "Panel is incomplete or duplicated")
    raw = [D(r["archived_raw"]) for r in scores]
    lo,hi = min(raw),max(raw)
    require(hi>lo, "Raw series is constant")
    recorded = [D(r["absolute_difference"]) for r in scores]
    paired = [abs(D(r["archived"])-D(r["reproduced"])) for r in scores]
    scaled = [abs(D(r["archived"])-100*(x-lo)/(hi-lo)) for r,x in zip(scores,raw)]
    require(min(recorded)>=0 and max(recorded+paired+scaled)<=TOL, "Score check failed")
    summary = {
        "scope":"Uses printed eigenvalues and loadings, archived weights and score pairs. No new PCA fit.",
        "column_sums_squared_loadings":[str(sum(v)) for v in sq],
        "largest_absolute_difference_eq3": str(max(abs(d-t) for d,t in zip(direct,printed))),
        "largest_absolute_difference_eq14": str(max(abs(w-t) for w,t in zip(within,printed))),
        "sum_weights_as_displayed":str(sum(printed)),
        "archived_variance_fraction":base["variance_fraction"],
        "countries":len(countries),"period":"2015-2024","observations":len(scores),
        "tolerance_index_points":str(TOL),"max_difference_logged_in_archive":str(max(recorded)),
        "max_difference_exported_score_pairs":str(max(paired)),
        "max_difference_rescaling_exported_raw":str(max(scaled)),
        "pass_count":sum(max(v)<=TOL for v in zip(recorded,paired,scaled))
    }
    with (HERE/"weight_check.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["indicator","eq3_printed_inputs","eq14_printed_inputs","archived_weight","abs_diff_eq3","abs_diff_eq14"])
        writer.writerows(output)
    report=json.dumps(summary,indent=2)
    (HERE/"score_check.json").write_text(report+"\n",encoding="utf-8")
    print(report)


if __name__=="__main__":
    check()
