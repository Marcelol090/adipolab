"""Classify documented data availability for the joint AdipoLab hypothesis.
False means that this public source did not establish the field.
No participant records or cross-source linkage are used.
"""
import csv
from pathlib import Path

FIELDS = ("individual_genotype_accessible", "diagnosis_confirmed",
          "central_adiposity_documented", "same_participant_linkage",
          "regional_subcutaneous_baseline", "regional_subcutaneous_followup",
          "documented_exposure", "comparison_available")

def assess(values):
    if len(values) != len(FIELDS) or any(type(x) is not bool for x in values):
        raise ValueError("Each evidence field must be explicitly documented")
    missing = [key for key, present in zip(FIELDS, values) if not present]
    return not missing, missing

def main():
    with Path(__file__).with_name("joint_cohort_sources.csv").open() as f:
        for row in csv.DictReader(f):
            values = [{"0": False, "1": True}[row[k]] for k in FIELDS]
            eligible, missing = assess(values)
            print(row["source"], "eligible" if eligible else "incomplete", ",".join(missing))
    assert assess([True]*8)[0]
    for i in range(8):
        values = [True]*8
        values[i] = False
        assert assess(values) == (False,[FIELDS[i]])

if __name__ == "__main__":
    main()
