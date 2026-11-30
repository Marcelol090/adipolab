"""Offline analysis of pre-aggregated paired assays. No outbound requests.
CSV columns shown in README.md. All thresholds and variants must be prespecified.
"""
import argparse
import csv
import itertools
import json
import math
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import t, nct

LOCI = "KLF14 PPARG RSPO3 TBX15 WARS2 COBLL1 GRB14 IRS1 INHBE ACVR1C ESR1 PTHLH CCDC91 MYEOV CYP19A1 IGF1 PRLR".split()
FACTORS = tuple(itertools.product((0,1), repeat=3))
SITES = ("gluteal","femoral","abdominal_subcutaneous")

def rows(path):
    with open(path, newline="",encoding="utf8") as f:
        return list(csv.DictReader(f))

def num(v):
    x=float(v)
    if not math.isfinite(x): raise ValueError("Nonfinite value")
    return x

def analyze(manifest, calls, assay, panel, locus, region, e2, tau, effect, combined_phenotype=False):
    if tau<0 or effect<=0 or locus not in LOCI or region not in SITES[:2] or e2 not in (0,1):
        raise ValueError("Invalid contrast specification")
    eligible={}
    specimens={}
    for r in manifest:
        d=r["donor"]
        if not d or d in eligible or len({r["dna_id"],r["target_id"],r["abd_id"]})!=3:
            raise ValueError("Duplicate donor or specimen")
        for k in ("dna_id","target_id","abd_id"):
            sid=r[k]
            if not sid or sid in specimens: raise ValueError("Ambiguous specimen")
            specimens[sid]=(d,k)
        eligible[d]=(r["consent"]=="1" and r["link_verified"]=="1" and
                     r["exposure_verified"]=="1" and r["target_site"]==region and
                     r["abd_site"]=="abdominal_subcutaneous" and (not combined_phenotype or
                     (r.get("diagnosis_confirmed")=="1" and r.get("central_adiposity_documented")=="1" and
                      r.get("phenotype_link_verified")=="1")))
    variants={}
    for r in panel:
        gene=r["gene"]
        if gene not in LOCI or gene in variants or not all(r[k] for k in ("rsid","build","effect_allele")):
            raise ValueError("Expected one prespecified variant per represented locus")
        variants[gene]=(r["rsid"],r["build"],r["effect_allele"])
    if len({v[0] for v in variants.values()})!=len(variants): raise ValueError("Repeated panel rsID")
    if locus not in variants: raise ValueError("Missing prespecified variant")
    genotypes={}
    for r in calls:
        d,k=specimens[r["dna_id"]]
        if k!="dna_id": raise ValueError("Genotype requires verified DNA specimen")
        gene=r["gene"]
        if gene not in variants: continue
        key=d,gene
        if key in genotypes: raise ValueError("Duplicate genotype")
        if (r["rsid"],r["build"],r["effect_allele"])!=variants[gene]:
            raise ValueError("Unharmonized allele or genome build")
        dose=int(r["dosage"])
        if dose not in (0,1,2): raise ValueError("Invalid diploid dosage")
        genotypes[key]=dose if r["qc_pass"]=="1" else None
    data=defaultdict(dict)
    for r in assay:
        d,k=specimens[r["sample_id"]]
        if k=="dna_id": raise ValueError("Tissue specimen required")
        if int(r["e2"]) not in (0,1): raise ValueError("e2 must encode absent/present")
        if int(r["e2"])!=e2: continue
        f=tuple(int(r[v]) for v in ("A","B","C"))
        if f not in FACTORS or (k,f) in data[d]: raise ValueError("Invalid or duplicate assay cell")
        data[d][k,f]=np.array([num(r[v]) for v in ("new_small","adipoq","il6","mcp1","viability_pct")])
    groups=[[],[]]
    coverage=[]
    gates=[]
    margins=[]
    scores=[]
    weights={r["gene"]:num(r["weight"]) for r in panel if r.get("weight","")!=""}
    if weights and (len(weights)!=len(panel) or not all(r.get("weight_source") for r in panel)):
        raise ValueError("Every panel weight requires a prespecified external source")
    excluded=defaultdict(int)
    for d,ok in eligible.items():
        dose=genotypes.get((d,locus))
        if not ok or dose is None:
            excluded["unverified_or_missing_call"]+=1
            continue
        cells=data[d]
        if len(cells)!=16 or any(v[4]<85 or v[4]>100 for v in cells.values()):
            excluded["incomplete_or_failed_viability"]+=1
            continue
        coverage.append(sum(genotypes.get((d,g)) is not None for g in LOCI)/len(LOCI))
        def delta(k,f): return cells[k,f]-cells[k,(0,0,0)]
        full=(1,1,1)
        g=delta("target_id",full); a=delta("abd_id",full)
        margins.append([g[0]-tau,g[1],g[0]-a[0],-g[2],-g[3],-a[2],-a[3]])
        gates.append(bool(min(margins[-1][:3])>0 and min(margins[-1][3:])>=0))
        if weights and all(genotypes.get((d,gene)) is not None for gene in weights):
            scores.append(sum(weight*genotypes[d,gene] for gene,weight in weights.items()))
        def did(f): return delta("target_id",f)[0]-delta("abd_id",f)[0]
        # Compare full vs A, B, C alone and vs AB to isolate the matrix addition.
        groups[int(dose>0)].append([did(full)-did(f) for f in [(1,0,0),(0,1,0),(0,0,1),(1,1,0)]])
    result={"eligible_group_sizes":[len(v) for v in groups],"excluded":dict(excluded),
            "mean_panel_call_coverage":float(np.mean(coverage)) if coverage else None,
            "descriptive_two_gate_passes":sum(gates),"units":"new small adipocytes per prespecified assay unit"}
    result["panel_score_summary"]={"n_complete":len(scores),"mean":float(np.mean(scores)) if scores else None}
    if len(margins)>=2:
        vals=np.array(margins)
        lower=vals.mean(axis=0)-t.isf(.05/7,len(vals)-1)*vals.std(axis=0,ddof=1)/np.sqrt(len(vals))
        result["lower_bounds_gate_margins"]=lower.tolist()
        result["cohort_passes_both_gates"]=bool(min(lower[:3])>0 and min(lower[3:])>=0)
    if min(map(len,groups))<2:
        result["status"]="insufficient independent donors";return result
    results=[]
    for i,label in enumerate(("A","B","C","AB")):
        x,y=(np.array(g)[:,i] for g in groups)
        vx,vy=x.var(ddof=1),y.var(ddof=1)
        se2=vx/len(x)+vy/len(y)
        out={"comparator":label,"noncarrier_mean":x.mean(),"carrier_mean":y.mean(),
             "interaction":y.mean()-x.mean(),"variances":[vx,vy]}
        all_subjects=np.concatenate((x,y))
        out["pooled_superiority_lower_bound"]=float(all_subjects.mean()-t.isf(.05/4,len(all_subjects)-1)*all_subjects.std(ddof=1)/np.sqrt(len(all_subjects)))
        if se2>0:
            df=se2**2/((vx/len(x))**2/(len(x)-1)+(vy/len(y))**2/(len(y)-1))
            crit=t.isf(.05/(2*4),df)
            out["simultaneous_ci_bonferroni_four"]=[out["interaction"]-crit*np.sqrt(se2),out["interaction"]+crit*np.sqrt(se2)]
            def power(n):
                df=(vx+vy)**2*(n-1)/(vx**2+vy**2)
                c=t.isf(.05/8,df);nc=effect/np.sqrt((vx+vy)/n)
                return nct.sf(c,df,nc)+nct.cdf(-c,df,nc)
            lo,hi=2,2
            while hi<1000000 and power(hi)<.8:hi*=2
            if power(hi)>=.8:
                while lo<hi:
                    mid=(lo+hi)//2
                    if power(mid)>=.8:hi=mid
                    else:lo=mid+1
                out["approx_n_per_stratum_80pct"]=lo
        results.append(out)
    return result | {"comparisons":results}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("manifest","calls","assay","panel"): p.add_argument(key,type=Path)
    p.add_argument("--locus",required=True,choices=LOCI)
    p.add_argument("--region",required=True,choices=SITES[:2])
    p.add_argument("--combined-phenotype",action="store_true",help="Require documented central adiposity and confirmed gigantomastia linked to this donor")
    p.add_argument("--e2",type=int,required=True)
    p.add_argument("--tau",type=float,required=True)
    p.add_argument("--interaction-effect",type=float,required=True)
    a=p.parse_args()
    print(json.dumps(analyze(*(rows(getattr(a,k)) for k in ("manifest","calls","assay","panel")),a.locus,a.region,a.e2,num(a.tau),num(a.interaction_effect),a.combined_phenotype),indent=2))
