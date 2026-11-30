"""Print sample-SD CV sensitivity for predeclared quality controls in a tutorial TSV."""
import csv
import sys
from statistics import stdev,mean

for path in sys.argv[1:]:
    values=[]
    ids=set()
    with open(path) as stream:
        for row in csv.DictReader(stream,delimiter='\t'):
            if row['feature_id'] in ids: raise ValueError('Duplicate feature')
            ids.add(row['feature_id'])
            qc=[float(row[k]) for k in ('qc_1','qc_2','qc_3') if row[k]]
            if len(qc)==3 and min(qc)>0:
                values.append(stdev(qc)/mean(qc))
    print(path, len(ids),len(values),{cut:sum(x<=cut for x in values) for cut in (.15,.20,.30)})
