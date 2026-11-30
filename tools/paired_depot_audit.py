"""Run: python paired_depot_audit.py geo_gse47511.tsv [--did intervention.csv]
Intervention CSV: donor,site,arm,value; one pre-aggregated row per cell.
Use gluteal or femoral explicitly and abdominal_subcutaneous as comparator.
"""
import argparse
import csv
import itertools
import json
import numpy as np
from scipy.stats import nct, t


def planning(deltas, target=None):
    x = np.asarray(deltas, dtype=float)
    if len(x) < 2 or not np.isfinite(x).all():
        raise ValueError("At least two finite paired contrasts required")
    mean = float(x.mean())
    sd = float(x.std(ddof=1))
    out = {"mean": mean, "variance": sd**2, "pairs": len(x)}
    if not sd or (target is None and not mean):
        return out
    dz = abs(mean if target is None else target) / sd
    def power(n):
        c = t.isf(.025,n-1)
        return nct.sf(c,n-1,dz*np.sqrt(n)) + nct.cdf(-c,n-1,dz*np.sqrt(n))
    for goal in (.8,.9):
        n = 2
        while power(n)<goal:
            n *= 2
        lo, hi = 2, n
        while lo < hi:
            mid = (lo+hi)//2
            if power(mid)>=goal:
                hi=mid
            else:
                lo=mid+1
        out[f"n{int(goal*100)}"] = lo
    rng = np.random.default_rng(42)
    out["dz"] = dz
    out["bootstrap_sign_change"] = {str(n): float(np.mean(np.sign(rng.choice(x,(10000,n)).mean(axis=1))!=np.sign(mean))) for n in (3,5,6,8,10,12)}
    return out


def contrasts(path, region):
    values = {}
    with open(path) as f:
        for r in csv.DictReader(f):
            key=r["donor"],r["site"],r["arm"]
            if not key[0] or key in values or key[1] not in (region,"abdominal_subcutaneous") or key[2] not in ("treated","vehicle"):
                raise ValueError("Duplicate or invalid cell")
            values[key]=float(r["value"])
    effects=[]
    for donor in sorted({k[0] for k in values}):
        try:
            g,a=[values[donor,site,"treated"]-values[donor,site,"vehicle"] for site in (region,"abdominal_subcutaneous")]
        except KeyError as exc:
            raise ValueError("Incomplete block") from exc
        effects.append(g-a)
    return effects


def gates(g,a,tau):
    if not np.isfinite([g,a,tau]).all() or tau<0:
        raise ValueError("Invalid measurement or threshold")
    return g>tau, g>a


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("geo")
    p.add_argument("--did")
    p.add_argument("--region",choices=["gluteal","femoral"],default="gluteal")
    p.add_argument("--target-did",type=float)
    args=p.parse_args()
    from collections import defaultdict
    cells=defaultdict(dict)
    with open(args.geo) as f:
        for r in csv.DictReader(f,delimiter="\t"):
            sites=cells[r["gene"],r["donor"],r["probe"]]
            if r["depot"] in sites: raise ValueError("Duplicate pair member")
            sites[r["depot"]]=float(r["expression"])
    donors=defaultdict(list)
    for (gene,donor,probe),s in cells.items():
        if set(s)!={"abdominal","gluteal"}: raise ValueError("Missing anatomical pair")
        donors[gene,donor].append(s["gluteal"]-s["abdominal"])
    result={g:planning([np.median(donors[g,d]) for d in sorted((d for gene,d in donors if gene==g),key=int)]) for g in ("PPARG","HOXA10","HOXC13")}
    result["synthetic_passes_of_81"]={str(tau):sum(all(gates(g,a,tau)) for g,a in itertools.product(range(-4,5),repeat=2)) for tau in (0,1,2)}
    if args.did:
        if args.target_did is None or not np.isfinite(args.target_did) or args.target_did<=0: p.error("Provide a prespecified positive target contrast")
        result["intervention"]=planning(contrasts(args.did,args.region),args.target_did)
    print(json.dumps(result,indent=2))
