"""Run after refit.py and fixed_dfi.py. Test calculations against the independent archive and manuscript."""
from pathlib import Path
import json,csv
from decimal import Decimal as D,ROUND_HALF_EVEN,ROUND_HALF_UP
H=Path(__file__).resolve().parent
def read(p):
    with (H/p).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def check():
    rows=read('governance_comparison.csv')
    assert len(rows)==333 and len(set((r['Code'],r['Year'])for r in rows))==333
    keys='va pv ge rq rl cc'.split()
    for r in rows:
        val=sum(D(r[k]) for k in keys)/6
        assert all(val.quantize(D('.01'),rounding=mode)==D(r['Gov_master']) for mode in (ROUND_HALF_UP,ROUND_HALF_EVEN))
        assert r['same_dims_2025']=='1'
        assert (sum(D(r['old_'+k])for k in keys)/6).quantize(D('.01'),rounding=ROUND_HALF_UP)==D(r['Gov_2024'])
    subset=[r for r in rows if r['Gov_panel']]
    assert len(subset)==259 and sum(D(r['Gov_2024'])==D(r['Gov_panel'])for r in subset)==15
    assert sum(D(r['Gov_after'])==D(r['Gov_panel'])for r in subset)==259
    s=read('rounding_check.csv')
    assert [sum(D(r[k])==D(r['Gov'])for r in s)for k in ('early_numpy','early_decimal_even','early_decimal_away')]==[223,225,218]
    assert sum(int(r['halfway']) for r in s)==48
    assert len(read('trajectory_draws.csv'))==3*399
    archive={r['term']:r for r in read('../zero-audit/10_spatial_refits.csv') if r['model']=='baseline'}
    bs={r['term']:r for r in read('../zero-audit/12_bootstrap.csv') if r['scenario']=='baseline'}
    model=read('wgi_model_results.csv')
    assert len(model)==21
    results={r['term']:r for r in model if r['version']=='panel'}
    errors=[]
    for t in archive:
        for src,field,key in [(archive,'estimate','estimate'),(archive,'std_error','se'),(archive,'p_value','p'),(bs,'p025','lower'),(bs,'p975','upper')]:
            errors.append(abs(float(results[t][key])-float(src[t][field])))
    assert max(errors)<1e-6
    print('Baseline comparison for 5 terms and 5 quantities, max difference:',max(errors))
    body=(H.parents[1]/'back/wgi-sensitivity.tex').read_text()
    for r in model:
        if r['term'] in ['Gov_between','Gov_within','DFI_within']:
            values=[float(r[k])for k in ('estimate','p','lower','upper')]
            assert (r"{:.6f} & {:.4f} & \([{:.5f},\,{:.5f}]\)".format(*values))in body,r
    print('Validated both rounding conventions and the nine supplementary rows.')
if __name__=='__main__':check()
