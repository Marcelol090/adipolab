"""Gera condições por bloco de material e por doadora. Não contém participantes."""
import csv
import itertools
import sys

def conditions():
    for site, e2 in itertools.product(("target", "abdominal_subcutaneous"), (0, 10)):
        for a, b, c in itertools.product((0, 1), repeat=3):
            yield site, e2, a, b, c, "factorial"
        for c in (0, 1):
            for control in ("pioglitazone", "GW9662", "pioglitazone+GW9662", "AB+GW9662"):
                ab = int(control == "AB+GW9662")
                yield site, e2, ab, ab, c, control

if __name__ == "__main__":
    writer = csv.writer(sys.stdout)
    writer.writerow(("site", "estradiol_nM", "A", "B", "C", "condition"))
    writer.writerows(conditions())
