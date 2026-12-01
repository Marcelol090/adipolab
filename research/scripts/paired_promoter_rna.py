"""Quantify paired adipocyte ATAC and RNA in GSE143450 (descriptive research).
Usage: python paired_promoter_rna.py CACHE IGV_LIB > result.json
IGV_LIB is the igvtools 2.17.3 lib directory. Requires Java 21, numpy, scipy,
openpyxl. CACHE may have geo/, tdf/ and hg19 refGene.txt.gz from UCSC.
"""
import argparse
import csv
import gzip
import hashlib
import io
from itertools import permutations, product
import json
from pathlib import Path
import re
import subprocess
from urllib.request import urlopen

import numpy as np
import openpyxl
from scipy.stats import rankdata, spearmanr

from paired_depot_rna import fetch, read_metadata

ACCESSIONS = {"AR": "NM_000044", "ESR1": "NM_000125", "PGR": "NM_000926",
              "LGR4": "NM_018490", "PPARG": "NM_015869", "INSR": "NM_000208"}


def retrieve(path, url):
    if not path.exists():
        temp = path.with_suffix(path.suffix + ".part")
        with urlopen(url, timeout=150) as src, temp.open("wb") as dest:
            while chunk := src.read(1 << 20):
                dest.write(chunk)
        temp.replace(path)
    return path


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def get_windows(path):
    windows, transcripts = [], {}
    with gzip.open(path, "rt") as f:
        for row in csv.reader(f, delimiter="\t"):
            chrom, gene = row[2], row[12]
            if "_" in chrom or ACCESSIONS.get(gene) != row[1]:
                continue
            if gene in transcripts:
                raise ValueError(f"Duplicated transcript {gene}")
            tss = int(row[4]) if row[3] == "+" else int(row[5]) - 1
            transcripts[gene] = dict(transcript=row[1], chromosome=chrom, strand=row[3], tss0=tss)
            for radius in (500, 1000):
                windows.append([gene, chrom, tss-radius, tss+radius+1, radius])
    if transcripts.keys() != ACCESSIONS.keys():
        raise ValueError("Missing hg19 annotation")
    return windows, transcripts


def load_rna(geo):
    soft, soft_ref = fetch(geo, "GSE143448", "soft/GSE143448_family.soft.gz")
    samples = read_metadata(soft, "adipocytes")
    if len(samples) != 20:
        raise ValueError("Unexpected RNA sample count")
    path, matrix_ref = fetch(geo, "GSE143448", "suppl/GSE143448_ExonTPMUniqueGene_Id.xlsx")
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    rows = wb.active.iter_rows(max_col=27, values_only=True)
    columns = {}
    for n, field in enumerate(next(rows)):
        m = re.fullmatch(r"Sub(\d+)_(A|G)", str(field))
        if m:
            key = int(m[1]), {"A": "ABD", "G": "GF"}[m[2]]
            if key in columns:
                raise ValueError("Repeated RNA column")
            columns[key] = n
    if columns.keys() != samples.keys():
        raise ValueError("RNA matrix does not agree with metadata")
    values = {}
    for row in rows:
        if row[0] in ACCESSIONS:
            if row[0] in values:
                raise ValueError("Ambiguous gene")
            values[row[0]] = {key:float(row[n]) for key,n in columns.items()}
    wb.close()
    if values.keys() != ACCESSIONS.keys() or any(not np.isfinite(x) or x<0 for g in values.values() for x in g.values()):
        raise ValueError("Invalid RNA values")
    return samples, values, [soft_ref, matrix_ref]


def load_tracks(geo, tdf, samples):
    soft, source = fetch(geo, "GSE143449", "soft/GSE143449_family.soft.gz")
    listing, sizes_src = fetch(geo, "GSE143449", "suppl/filelist.txt")
    sizes = {r[1]: int(r[3]) for r in csv.reader(listing.read_text().splitlines(),delimiter="\t") if r[0]=="File"}
    tracks, checksums = {}, {}
    records = re.split(r"^\^SAMPLE = ", gzip.decompress(soft.read_bytes()).decode(), flags=re.M)[1:]
    for rec in records:
        subject, depot, rep = re.search(r"^!Sample_title = ATACseq_Sub(\d+)_(ABD|GF)_rep([12])$", rec, re.M).groups()
        shape = re.search(r"^!Sample_characteristics_ch1 = body type: (apple|pear)$", rec, re.M)[1]
        url = re.search(r"^!Sample_supplementary_file_1 = (\S+)", rec,re.M)[1].replace("ftp://","https://")
        if "Genome_build: hg19" not in rec or shape != samples[int(subject),depot]:
            raise ValueError("ATAC design conflict")
        name = url.rsplit("/",1)[1]
        key = int(subject),depot,int(rep)
        if key in tracks.values() or name in tracks:
            raise ValueError("Duplicate track")
        path = retrieve(tdf/name, url)
        if path.stat().st_size != sizes[name]:
            raise ValueError(f"Incomplete track {name}")
        tracks[name] = key
        checksums[name] = digest(path)
    if len(tracks)!=40 or set(tracks.values())!={(s,d,r) for s,d in samples for r in (1,2)}:
        raise ValueError("Incomplete ATAC design")
    return tracks, checksums, [source,sizes_src]


def summarize(signals, rna, labels, gene, radius, orders):
    keys = sorted(labels)
    keys_by_shape = {p:sorted({s for (s,d),v in labels.items() if v==p}) for p in ("apple","pear")}
    ordered_subjects = keys_by_shape["apple"] + keys_by_shape["pear"]
    tech = np.array([[signals[gene,radius,s,d,rep] for rep in (1,2)] for s,d in keys])
    access = dict(zip(keys,tech.mean(axis=1)))
    def differences(mapping):
        return np.array([np.log2(1+mapping[s,"GF"])-np.log2(1+mapping[s,"ABD"]) for s in ordered_subjects])
    x,y = differences(access), differences(rna[gene])
    a,b = rankdata(x),rankdata(y)
    a -= a.mean()
    b -= b.mean()
    denom=np.linalg.norm(a)*np.linalg.norm(b)
    if not denom:
        raise ValueError(f"Constant paired contrast for {gene}")
    rho=float(a@b/denom)
    p=float(np.mean(np.abs(b[orders]@a/denom)>=abs(rho)-1e-12))
    slice_apple = slice(0,len(keys_by_shape["apple"]))
    return {"gene":gene,"radius_bp":radius,"spearman_rho_donor_deltas":round(rho,5),
            "exact_stratified_p":p, "technical_repeat_spearman_over_20":round(float(spearmanr(tech[:,0],tech[:,1]).statistic),5),
            "median_apple_delta_log2p1":{"ATAC":round(float(np.median(x[slice_apple])),5),"RNA":round(float(np.median(y[slice_apple])),5)}}


def run(cache, libraries, model_input=None):
    tdf,geo=cache/"tdf",cache/"geo"
    for d in (tdf,geo):
        d.mkdir(parents=True,exist_ok=True)
    annotation=retrieve(cache/"refGene.txt.gz","https://hgdownload.soe.ucsc.edu/goldenPath/hg19/database/refGene.txt.gz")
    windows, transcripts = get_windows(annotation)
    winfile=cache/"promoter_windows.tsv"
    winfile.write_text("".join("\t".join(map(str,w))+"\n" for w in windows))
    labels,rna,rna_sources=load_rna(geo)
    tracks,hashes,atac_sources=load_tracks(geo,tdf,labels)
    java=Path(__file__).with_name("PromoterSignal.java")
    argv=["java","-Djava.awt.headless=true","-cp",str(libraries/"*"),str(java),str(winfile)]
    proc=subprocess.run(argv+[str(tdf/name) for name in sorted(tracks)],check=True,capture_output=True,text=True)
    signals, fraction, aliases = {}, [], {}
    for row in csv.DictReader(io.StringIO(proc.stdout),delimiter="\t"):
        s,d,rep=tracks[row["file"]]
        h=re.fullmatch(r"hs_(\w+)_(abd|glut)_(apple|pear)_rep([12])",row["track"],re.I)
        if (not h or {"abd":"ABD","glut":"GF"}[h[2].lower()]!=d or h[3].lower()!=labels[s,d] or int(h[4])!=rep or aliases.setdefault(s,h[1])!=h[1]):
            raise ValueError(f"Embedded track label conflict in {row['file']}")
        w=int(row["width"])
        radius=int(row["radius"])
        key=row["gene"],radius,s,d,rep
        if key in signals or w!=2*radius+1 or not 0<=int(row["covered_bp"])<=w:
            raise ValueError("Unexpected window")
        signals[key]=float(row["area"])/w
        fraction.append(int(row["covered_bp"])/w)
    if len(signals)!=480 or len(set(aliases.values()))!=10:
        raise ValueError("Incomplete extraction or repeated donor alias")
    if model_input is not None:
        # Study-local keyed values for use by the donor-held-out classifier.
        with model_input.open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["subject", "depot", "shape"] +
                            [view+"_"+g for view in ("rna","atac") for g in ACCESSIONS])
            for (s,d), shape in sorted(labels.items()):
                raw = [rna[g][s,d] for g in ACCESSIONS]
                raw.extend(np.mean([signals[g,1000,s,d,rep] for rep in (1,2)]) for g in ACCESSIONS)
                writer.writerow([s,d,shape]+[np.log2(1+value) for value in raw])
    # Five subjects per phenotype. Shuffle the ten paired RNA contrasts only within phenotype.
    if any(sum(v==p for v in labels.values())!=10 for p in ("apple","pear")):
        raise ValueError("Unexpected stratum sizes")
    orders=np.array([a+b for a,b in product(permutations(range(5)),permutations(range(5,10)))])
    results=[summarize(signals,rna,labels,g,r,orders) for r in (1000,500) for g in ACCESSIONS]
    primary=sorted((r for r in results if r["radius_bp"]==1000),key=lambda r:r["exact_stratified_p"])
    adj=0.
    for i,row in enumerate(primary):
        adj=max(adj,min(1.,(len(primary)-i)*row["exact_stratified_p"]))
        row["holm_p_primary"]=adj
    return {"sources":rna_sources+atac_sources,"refGene_sha256":digest(annotation),"hg19_annotations":transcripts,
            "tdf_sha256":hashes,"tracks":len(tracks),"donors":10,"tissue_samples":20,
            "window_measurements":len(signals),"min_covered_fraction":round(min(fraction),5),
            "zero_coverage_windows":sum(f==0 for f in fraction),"permutations":len(orders),"results":results,
            "method":"Single prespecified RefSeq TSS per gene. Primary +/-1000bp; +/-500bp descriptive sensitivity. Raw IGV bedGraph signal summed by base divided by full window size; absent intervals contribute zero. Average technical replicates within each donor and depot. Correlate within-donor GF minus ABD log2(1+signal) with same RNA TPM contrast. Two-sided RNA-label permutations within shape; Holm adjustment across six primary genes. No protein or intervention outcome."}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache",type=Path)
    parser.add_argument("igv_lib",type=Path)
    parser.add_argument("--model-input", type=Path)
    args=parser.parse_args()
    print(json.dumps(run(args.cache,args.igv_lib,args.model_input),indent=2,allow_nan=False))
