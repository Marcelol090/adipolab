"""Recheck public baseline receptor RNA and Figure 3 lipid measurements.

Usage: python observed_receptors.py GEO_CACHE SOURCE_WORKBOOK > observed.json
GEO_CACHE holds the two workbooks and SOFT files used by paired_depot_rna.py.
SOURCE_WORKBOOK is the Source Data linked from DOI 10.1038/s41467-020-16592-z.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
from statistics import mean, median

import openpyxl
from paired_depot_rna import SERIES, fetch, read_metadata


def receptor_rna(directory, series, cell_type):
    soft, soft_src = fetch(directory, series, f"soft/{series}_family.soft.gz")
    path, matrix_src = fetch(directory, series, f"suppl/{series}_ExonTPMUniqueGene_Id.xlsx")
    labels = read_metadata(soft, cell_type)
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    it = wb.active.iter_rows(max_col=39 if series == "GSE176603" else 27, values_only=True)
    cols = {}
    for idx, name in enumerate(next(it)):
        m = re.fullmatch(r"Sub(\d+)_(A|ABD|G|GF)", str(name), re.I)
        if m:
            depot = "ABD" if m[2][0].upper() == "A" else "GF"
            key = (int(m[1]), depot)
            if key in cols:
                raise ValueError("Duplicate sample")
            cols[key] = idx
    if cols.keys() != labels.keys():
        raise ValueError("Mismatch between SOFT and workbook")
    genes = {"LGR4", "PPARG", "INSR"}
    counts = {}
    for row in it:
        symbol = str(row[0]).split("_chr")[0]
        if symbol not in genes:
            continue
        if symbol in counts:
            raise ValueError("Duplicate gene row")
        by_depot = {}
        for depot in ("ABD", "GF"):
            vals = [row[col] for (subject, tag), col in cols.items()
                    if tag == depot and labels[subject, tag] == "apple"]
            if not vals or any(not isinstance(x, (int, float)) or not 0 <= x < float("inf") for x in vals):
                raise ValueError("Invalid TPM")
            by_depot[depot] = {"n": len(vals), "positive": sum(x > 0 for x in vals),
                              "tpm_ge_1": sum(x >= 1 for x in vals), "median_tpm": round(median(vals), 4)}
        counts[symbol] = by_depot
    wb.close()
    if counts.keys() != genes:
        raise ValueError("Missing gene row")
    return {"series": series, "cell_type": cell_type, "sources": [soft_src, matrix_src], "apple": counts}


def lipid_panels(path):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    data = list(wb["Figure 3"].values)
    wb.close()
    if data[1][41] != "Fig. 3i" or data[1][51] != "Fig. 3l":
        raise ValueError("Figure layout differs")
    panels = {}
    for tag, offset in [("3i", 41), ("3l", 51)]:
        rows = [r for r in data if re.fullmatch(r"Exp\s*#\d+", str(r[offset]))]
        if [int(r[offset].split("#")[1]) for r in rows] != list(range(1, len(rows)+1)):
            raise ValueError("Unexpected experiment index")
        if tag == "3i":
            abd = [r[43]-r[42] for r in rows]
            glut = [r[45]-r[44] for r in rows]
        else:
            abd = [r[52] for r in rows]
            glut = [r[53] for r in rows]
        difference = [g-a for a, g in zip(abd, glut)]
        panels[tag] = {"experiments":len(rows), "female_donors":1 if tag=="3i" else 7,
                       "abdominal_median":round(median(abd),4),"gluteal_median":round(median(glut),4),
                       "median_within_experiment_gluteal_minus_abdominal_pp":round(median(difference),4),
                       "negative_gluteal":sum(v<0 for v in glut),"positive_gluteal":sum(v>0 for v in glut),
                       "definition":("Difference versus control on source percent-of-mean-control scale, per experiment."
                                     if tag=="3i" else "Source percent change relative to vehicle, per experiment.")}
    if data[1][56] != "Fig. 3m":
        raise ValueError("Unexpected serum panel")
    experiments = {}
    for row in data:
        match = re.fullmatch(r"Exp #(\d+)-(\d+)", str(row[56]))
        if match:
            wells = experiments.setdefault(int(match[1]), {})
            well = int(match[2])
            if well in wells:
                raise ValueError("Duplicated well")
            wells[well] = row[57:63]
    if set(experiments) != {1, 2} or any(set(wells) != set(range(1, 9)) for wells in experiments.values()):
        raise ValueError("Serum experiment layout mismatch")
    result = {}
    for condition, delta in [("lower",1), ("higher",2)]:
        by_depot = {}
        for depot, offset in [("abdominal",0), ("gluteal",3)]:
            effects = [mean(r[offset+delta] for r in wells.values()) - mean(r[offset] for r in wells.values())
                       for wells in experiments.values()]
            by_depot[depot] = [round(x,4) for x in effects]
        result[condition] = by_depot
    panels["3m"] = {"experiments":2,"wells_per_condition_and_experiment":8,
                     "condition_minus_vehicle_pp_per_experiment":result,
                     "unit":"Mean over wells in each arm, then subtract matched experiment vehicle; serum present."}
    return {"source":"https://doi.org/10.1038/s41467-020-16592-z","sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "panels":panels,"unit":"published experiment; repeated experiments do not add independent donors"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("source_workbook", type=Path)
    args = parser.parse_args()
    print(json.dumps({"baseline":[receptor_rna(args.cache,k,v) for k,v in SERIES.items()],
                      "lipid":lipid_panels(args.source_workbook)},indent=2))
