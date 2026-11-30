"""Local export of PASS, biallelic diploid SNVs from normalized, forward-strand VCF."""
import argparse
import csv
import gzip
import sys

def extract(handle, panel, build, allowed):
    lookup = {}
    for marker in panel:
        if marker["build"] != build or marker["rsid"] in lookup:
            raise ValueError("Panel build mismatch or ambiguous rsID")
        lookup[marker["rsid"]] = marker
    seen = set()
    samples = None
    for line in handle:
        if line.startswith("##"):
            continue
        fields = line.rstrip("\r\n").split("\t")
        if fields[0] == "#CHROM":
            samples = fields[9:]
            if len(samples) != len(set(samples)) or not allowed.issubset(samples):
                raise ValueError("DNA sample IDs missing or duplicated")
            continue
        if samples is None:
            raise ValueError("Missing VCF header")
        if len(fields) != 9 + len(samples):
            raise ValueError("Malformed genotype columns")
        markers = [lookup[rs] for rs in fields[2].split(";") if rs in lookup]
        if not markers:
            continue
        ref, alt = fields[3:5]
        if fields[6] != "PASS" or ref not in ("A","C","G","T") or alt not in ("A","C","G","T") or ref==alt:
            continue
        for marker in markers:
            if marker["rsid"] in seen:
                raise ValueError("Duplicate matching variant")
            seen.add(marker["rsid"])
            if marker["effect_allele"] not in (ref, alt):
                raise ValueError("Allele mismatch")
            if "GT" not in fields[8].split(":"):
                continue
            idx = fields[8].split(":").index("GT")
            allele = str(int(marker["effect_allele"] == alt))
            for sample, value in zip(samples, fields[9:]):
                if sample not in allowed:
                    continue
                call = value.split(":")
                if len(call)<=idx:
                    continue
                pair = call[idx].replace("|","/").split("/")
                if len(pair)==2 and all(v in ("0","1") for v in pair):
                    yield [sample,marker["gene"],marker["rsid"],build,marker["effect_allele"],pair.count(allele),"1"]
    if samples is None:
        raise ValueError("Missing VCF header")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("vcf"); p.add_argument("panel"); p.add_argument("manifest"); p.add_argument("--build",required=True)
    args=p.parse_args()
    with open(args.manifest) as mf,open(args.panel) as pf:
        allowed={r["dna_id"] for r in csv.DictReader(mf) if r["consent"]=="1" and r["link_verified"]=="1"}
        opener=gzip.open if args.vcf.endswith(".gz") else open
        with opener(args.vcf,"rt") as v:
            output=csv.writer(sys.stdout)
            output.writerow(("dna_id","gene","rsid","build","effect_allele","dosage","qc_pass"))
            output.writerows(extract(v,csv.DictReader(pf),args.build,allowed))
