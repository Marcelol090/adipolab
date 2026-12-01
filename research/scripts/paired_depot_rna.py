"""Descriptive paired regional RNA analysis. Run with Python 3 and openpyxl.

Usage: python paired_depot_rna.py CACHE_DIR > result.json
Public GEO source workbooks and SOFT metadata are downloaded into CACHE_DIR.
The output contains aggregate data only. Subject labels are series-local.
"""
import argparse
from collections import defaultdict
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
from statistics import median
from urllib.request import urlopen

from openpyxl import load_workbook

PANEL = ("PPARG", "CEBPA", "ADIPOQ", "LPL", "KLF14", "HOXA10", "HOXC13", "RSPO3")
SERIES = {"GSE176603": "preadipocytes", "GSE143448": "adipocytes"}


def fetch(directory, series, subpath):
    url = f"https://ftp.ncbi.nlm.nih.gov/geo/series/{series[:-3]}nnn/{series}/{subpath}"
    path = directory / subpath.split("/")[-1]
    if not path.exists():
        with urlopen(url, timeout=120) as response:
            data = response.read()
        path.write_bytes(data)
    return path, {"url": url, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def read_metadata(path, cell_type):
    samples = {}
    with gzip.open(path, "rt") as stream:
        records = re.split(r"^\^SAMPLE = ", stream.read(), flags=re.M)[1:]
    for record in records:
        title = re.search(r"^!Sample_title = (.+)$", record, re.M)[1].strip()
        match = re.fullmatch(r"RNAseq_Sub(\d+)_(ABD|GF)(?:_(apple|pear))?", title, re.I)
        if not match:
            raise ValueError(f"Unexpected sample title {title}")
        subject, depot, title_shape = match.groups()
        char = dict(re.findall(r"^!Sample_characteristics_ch1 = ([^:\n]+): (.+)$", record, re.M))
        shape = char.get("body type", char.get("shape"))
        key = int(subject), depot.upper()
        tissue = char.get("fat depot", char.get("cell source"))
        expected = {"GF": "gluteofemoral", "ABD": "abdominal"}[key[1]]
        if (shape not in {"apple", "pear"} or (title_shape and title_shape != shape)
                or char.get("cell type") != cell_type or expected not in tissue or key in samples):
            raise ValueError(f"Sample metadata conflict in {title}")
        samples[key] = shape
    if not samples:
        raise ValueError("No matched samples")
    return samples


def analyze(directory, series, cell_type):
    matrix, matrix_source = fetch(directory, series, f"suppl/{series}_ExonTPMUniqueGene_Id.xlsx")
    soft, soft_source = fetch(directory, series, f"soft/{series}_family.soft.gz")
    samples = read_metadata(soft, cell_type)
    wb = load_workbook(matrix, read_only=True, data_only=True)
    sheet = wb.active
    # Some files have large formatted empty areas. Only visit the gene and sample columns.
    header = next(sheet.iter_rows(max_row=1, values_only=True))
    columns = {}
    for index, field in enumerate(header):
        match = re.fullmatch(r"Sub(\d+)_(ABD|GF|A|G)", str(field), re.I)
        if match:
            label = match[2].upper()
            key = int(match[1]), {"A": "ABD", "G": "GF"}.get(label, label)
            if key in columns:
                raise ValueError("Duplicate matrix key")
            columns[key] = index
    if samples.keys() != columns.keys():
        raise ValueError("Sample labels differ between matrix and SOFT")
    subjects = defaultdict(list)
    for subject in sorted({key[0] for key in samples}):
        group = samples[(subject, "ABD")]
        if samples[(subject, "GF")] != group:
            raise ValueError("Inconsistent paired phenotype")
        subjects[group].append(subject)

    panel_rows = defaultdict(list)
    for row in sheet.iter_rows(min_row=2, max_col=max(columns.values()) + 1, values_only=True):
        gene = str(row[0]).split("_chr", 1)[0]
        if gene in PANEL:
            panel_rows[gene].append(row)
    wb.close()
    estimates = []
    for gene in PANEL:
        rows = panel_rows[gene]
        if len(rows) != 1:
            estimates.append({"gene": gene, "annotation_rows": len(rows), "status": "unresolved"})
            continue
        row = rows[0]
        for group, ids in sorted(subjects.items()):
            deltas = []
            above_one = 0
            for subject in ids:
                abd, gf = (row[columns[subject, depot]] for depot in ("ABD", "GF"))
                if any(not isinstance(x, (int, float)) or not math.isfinite(x) or x < 0 for x in (abd, gf)):
                    raise ValueError("Invalid TPM for panel gene")
                above_one += max(abd, gf) >= 1
                deltas.append(math.log2(1 + gf) - math.log2(1 + abd))
            estimates.append({"gene": gene, "phenotype": group, "pairs": len(ids),
                              "higher_gf": sum(x > 0 for x in deltas),
                              "equal": sum(x == 0 for x in deltas),
                              "pairs_with_either_tpm_ge1": above_one,
                              "lower_gf": sum(x < 0 for x in deltas),
                              "median_delta_log2_tpm1": round(median(deltas), 5)})
    return {"series": series, "cell_type": cell_type, "sources": [matrix_source, soft_source],
            "matched_columns": len(columns), "paired_by_shape": {shape: len(ids) for shape, ids in subjects.items()},
            "estimates": estimates}


def audit_atac_design(directory):
    """Cross-check the study's RNA and ATAC labels, without joining signal values."""
    rna, _ = fetch(directory, "GSE143448", "soft/GSE143448_family.soft.gz")
    atac, source = fetch(directory, "GSE143449", "soft/GSE143449_family.soft.gz")
    pairs = read_metadata(rna, "adipocytes")
    repeats = defaultdict(set)
    with gzip.open(atac, "rt") as stream:
        content = stream.read()
    with gzip.open(rna, "rt") as stream:
        if not all("SubSeries of: GSE143450" in data for data in (stream.read(), content)):
            raise ValueError("Unexpected parent study")
    for record in re.split(r"^\^SAMPLE = ", content, flags=re.M)[1:]:
        match = re.search(r"^!Sample_title = ATACseq_Sub(\d+)_(ABD|GF)_rep(\d+)$", record, re.M)
        if not match:
            raise ValueError("Incomplete ATAC sample title")
        key = int(match[1]), match[2]
        shape = re.search(r"^!Sample_characteristics_ch1 = body type: (apple|pear)$", record, re.M)[1]
        if pairs.get(key) != shape or match[3] in repeats[key]:
            raise ValueError("Discordant body type or duplicated ATAC label")
        repeats[key].add(match[3])
    if repeats.keys() != pairs.keys() or any(ids != {"1", "2"} for ids in repeats.values()):
        raise ValueError("Incomplete RNA to ATAC design")
    return {"series": "GSE143449", "rna_series": "GSE143448", "parent": "GSE143450",
            "matched_donor_depot_labels": len(repeats), "atac_records": sum(map(len, repeats.values())),
            "source": source, "status": "study label concordance only; TDF signal not quantified"}


def correct_panel_tests(series_results):
    rows = [r for series in series_results for r in series["estimates"] if "pairs" in r]
    for row in rows:
        n = row["higher_gf"] + row["lower_gf"]
        tail = min(row["higher_gf"], row["lower_gf"])
        row["exact_sign_p"] = min(1.0, 2 * sum(math.comb(n, k) for k in range(tail + 1)) / 2**n)
    adjusted = 0.0
    for index, row in enumerate(sorted(rows, key=lambda r: r["exact_sign_p"])):
        adjusted = max(adjusted, min(1.0, (len(rows) - index) * row["exact_sign_p"]))
        row["holm_p"] = adjusted


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache_directory", type=Path)
    directory = parser.parse_args().cache_directory
    directory.mkdir(exist_ok=True, parents=True)
    results = [analyze(directory, series, cell_type) for series, cell_type in SERIES.items()]
    correct_panel_tests(results)
    print(json.dumps({"rna": results, "atac_design": audit_atac_design(directory)}, indent=2))
