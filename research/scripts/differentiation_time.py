"""Fit MEFISTO to the published bulk RNA time course in GSE227819.

Usage: python differentiation_time.py matrix.tab.gz results.json
Source: https://ftp.ncbi.nlm.nih.gov/geo/series/GSE227nnn/GSE227819/suppl/GSE227819_adipogenesis_rpkm_tmm.tab.gz
Requires mofapy2 0.7.5, numpy and pandas. Only aggregate results are exported.
"""
import argparse
import hashlib
import json
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
from mofapy2.run.entry_point import entry_point

GENES = "PPARG CEBPA ADIPOQ FABP4 PLIN1 LPL LGR4 RSPO3 INSR RXRA FASN SCD DGAT1 DGAT2 LEP LIPE".split()
DAYS = [-2, 0, 1, 3, 9, 15]
DEPOTS = ["A", "G"]
INPUT_HASH = "8a758e62bec003c980e88e46caf49248625199e2c980b23aed212998f059f0a7"


def read_series(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != INPUT_HASH:
        raise ValueError("GEO matrix checksum mismatch")
    frame = pd.read_csv(path, sep="\t", low_memory=False)
    frame = frame.loc[frame["gene_name"].isin(GENES)].set_index("gene_name").loc[GENES]
    if frame.shape[0] != len(GENES):
        raise ValueError("Ambiguous gene annotations")
    groups, gene_changes = [], {}
    for depot in DEPOTS:
        rows = []
        for day in DAYS:
            stage = "PROLIF" if day == -2 else f"D{day}"
            columns = [f"{stage}.{depot}.bulk_rep{i}" for i in (1, 2, 3)]
            values = frame[columns].to_numpy(dtype=float)
            if not np.isfinite(values).all() or np.any(values < 0):
                raise ValueError("Invalid normalized expression")
            rows.append(np.median(np.log2(values + 1), axis=1))
        trajectory = np.stack(rows)
        groups.append(trajectory)
        gene_changes[depot] = dict(zip(GENES, np.round(trajectory[-1] - trajectory[1], 4).tolist()))
    return groups, gene_changes


def fit(groups, seed):
    model = entry_point()
    model.set_data_options(scale_views=False, scale_groups=False)
    model.set_data_matrix([[x.copy() for x in groups]], likelihoods=["gaussian"],
                          views_names=["RNA"], groups_names=DEPOTS, features_names=[GENES])
    model.set_model_options(factors=2)
    model.set_train_options(iter=250, seed=seed, convergence_mode="medium", quiet=True)
    model.set_covariates([np.array(DAYS, dtype=float)[:, None] for _ in groups],
                         covariates_names=["culture_day"])
    model.set_smooth_options(start_opt=10, opt_freq=10, n_grid=10, model_groups=True)
    model.build()
    model.run()
    scores = model.model.nodes["Z"].getExpectation()
    if scores.shape != (len(groups)*len(DAYS), 2) or not np.isfinite(scores).all():
        raise ValueError("Invalid MEFISTO factor scores")
    # Sign and order of latent factors can vary between fits.
    return scores


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("matrix", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    groups, deltas = read_series(args.matrix)
    seeds = (23, 91)
    scores = [fit(groups, seed) for seed in seeds]
    correlation = np.abs(np.corrcoef(scores[0].T, scores[1].T)[:2, 2:])
    matched = max(([correlation[0,0], correlation[1,1]], [correlation[0,1], correlation[1,0]]), key=sum)
    results = {"source":"GSE227819","input_sha256":INPUT_HASH,"mofapy2":version("mofapy2"),
               "model":"one RNA view; exploratory fit of culture time; groups centered; no held-out efficacy endpoint",
               "days":DAYS,"depots":DEPOTS,"genes":GENES,"seeds":seeds,"bulk_profiles_used":36,
               "model_rows":12,"replicates_per_time_and_depot":3,
               "omissions":"Extra proliferation labels and floating fraction omitted to balance bulk sampling.",
               "abs_factor_correlations_between_seeds_after_matching":np.round(matched,5).tolist(),
               "factor_scores_ordered_by_depot_then_day":np.round(scores[0],5).tolist(),
               "observed_day15_minus_day0_median_log2_expression_plus1":deltas}
    args.output.write_text(json.dumps(results,indent=2,allow_nan=False)+"\n",encoding="utf-8")
