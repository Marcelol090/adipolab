"""Analyse a paired GSE47511 TSV and enumerate a finite synthetic outcome grid."""
import argparse
import csv
import json
from collections import defaultdict, Counter
from itertools import product, combinations
from statistics import median, mean


def paired_results(path):
    probes = defaultdict(dict)
    with open(path, newline="", encoding="utf8") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            key = row["gene"], row["donor"], row["probe"]
            if row["depot"] in probes[key]:
                raise ValueError(f"Duplicate measurement {key}")
            probes[key][row["depot"]] = float(row["expression"])
    donors = defaultdict(list)
    for (gene, donor, _), values in probes.items():
        if set(values) != {"abdominal", "gluteal"}:
            raise ValueError("Incomplete pair")
        donors[gene, donor].append(values["gluteal"] - values["abdominal"])
    result = {}
    for gene in ("PPARG", "HOXA10", "HOXC13"):
        effects = [median(values) for (symbol, _), values in donors.items() if symbol == gene]
        if len(effects) != 10:
            raise ValueError("Expected ten donors")
        triples = [mean(group) for group in combinations(effects, 3)]
        result[gene] = dict(mean_delta=mean(effects), positive=sum(x > 0 for x in effects),
                            triple_min=min(triples), triple_max=max(triples), triples=len(triples))
    return result


def enumerate_grid():
    counts = Counter()
    for target, abdomen in product(range(-4, 5), repeat=2):
        if target - abdomen <= 0:
            counts["no_positive_contrast"] += 1
        elif target <= 0:
            counts["positive_contrast_without_gain"] += 1
        elif abdomen > 0:
            counts["positive_contrast_both_growing"] += 1
        else:
            counts["target_gain_abdomen_nonpositive"] += 1
    return dict(counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("geo_tsv")
    args = parser.parse_args()
    print(json.dumps(dict(paired=paired_results(args.geo_tsv), synthetic=enumerate_grid()), indent=2))
