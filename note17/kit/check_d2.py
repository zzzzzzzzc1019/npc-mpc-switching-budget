"""Check Note 17's D2 conclusions against public per-run summaries, not raw trajectories."""
from pathlib import Path
from collections import Counter
from decimal import Decimal as D
import csv
if not __debug__:
    raise RuntimeError("Run without -O")
ROOT = Path(__file__).resolve().parent

def rows(filename):
    with (ROOT/filename).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def pair(x):
    return (int(x["v6"]),int(x["code"]))

def check():
    jobs=rows("evidence/full_checks.csv")
    assert len(jobs)==len({x["file"] for x in jobs})==138
    refs={x["file"]:x for x in jobs if x["probe"]=="0"}
    probes=rows("evidence/probes.csv")
    assert {x["file"] for x in probes}=={x["file"] for x in jobs if x["probe"]=="1"}
    assert len(probes)==19 and all(x["ok"]=="1" and x["observed"]==x["expected"] for x in probes)
    assert sorted((int(x["observed"]),int(x["gate"])) for x in probes if int(x["observed"])>=0)==[(2153,2154),(3502,3503)]
    runs=rows("evidence/observed_metrics.csv")
    metrics={x["file"]:x for x in runs if not x["file"].startswith("old_")}
    assert set(metrics)==set(refs)
    allrows=[r for r in rows("observed_limits.csv") if r["collection"]=="D2"]
    assert len(allrows)==len(set(map(pair,allrows)))==51
    used=[]
    results={}
    for x in allrows:
        names=x["files"].split()
        used.extend(names)
        src=[refs[s] for s in names]
        assert len(src)==int(x["n"])==len(set(t["ell"] for t in src))
        assert all(pair(t)==pair(x) and D(t["ell"]) in (D(".7"),D("1"),D("1.3")) for t in src)
        for key in ("maxM","peakV","rmseA"):
            assert max(D(t[key]) for t in src)==D(x[key])
        for key in ("peak_turns","single_kHz","thd40_pct","pf","max_ierr_A","ripple_bus_V","max_out_err_V","cap_nom_V"):
            assert (min if key=="pf" else max)(D(metrics[s][key]) for s in names)==D(x[key])
        assert D(x["single_kHz"])*20==D(x["peak_turns"])
        # For tighter specifications, an early failure cannot be undone by missing runs.
        passed=int(x["maxM"])<=1777 and D(x["peakV"])<=8
        if passed:assert len(src)==3
        results[pair(x)]=passed
    # H022 through H036 are isolated H7 diagnostic runs outside both ranking grids.
    diag={f'H{i:03d}' for i in range(22,37)}
    assert len(used)==len(set(used))==104 and set(used)==set(refs)-diag
    assert diag<=set(refs) and all(pair(refs[s]) not in results for s in diag)
    h8=rows("evidence/h8_transfer.csv")
    assert len(h8)==42 and set(map(pair,h8))=={pair(x) for x in allrows if x["grid42"]=="1"}
    assert sum(3-int(x["n"]) for x in h8)==49
    assert Counter((int(t["red_pass"]),int(results[pair(t)])) for t in h8)=={(0,0):25,(1,1):13,(0,1):2,(1,0):2}
    def test(B,volts,count,winner,turns=None,dev=None,r=None):
        valid=[t for t in allrows if results[pair(t)] and int(t["maxM"])<=B and D(t["peakV"])<=D(volts)
            and (turns is None or int(t["peak_turns"])<=turns)
            and (dev is None or D(t["cap_nom_V"])<=D(dev))
            and (r is None or D(t["rmseA"])<=D(r))]
        assert len(valid)==count,(B,volts,count,len(valid))
        if valid:
            assert pair(min(valid,key=lambda t:D(t["rmseA"])))==winner
    test(1777,8,19,(888680,7166))
    test(1776,8,18,(888680,7166))
    test(1700,8,8,(888680,7678))
    test(1777,"7.5",14,(1110850,7678))
    test(1777,7,9,(1333020,7678))
    test(1776,7,8,(1777933,8531))
    test(1777,7,1,(1333020,7678),r="2.25")
    test(1776,7,0,None,r="2.25")
    test(1777,8,8,(888680,7678),turns=148)
    test(1777,8,6,(1110850,7678),dev=21)
    test(1777,8,2,(1110850,8190),turns=148,dev=21)
    test(1777,8,0,None,turns=148,dev=21,r="2.25")
    print("D2: 104 ranking records, 15 separate diagnostics, 19 probes, 51 weight pairs, 12 tests passed.")
    print("42 shared pairs: 13 pass both, 25 fail both, 2 disagreements each way.")

if __name__=="__main__":
    check()
