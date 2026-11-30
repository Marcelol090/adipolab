import csv, json, time, urllib.request
base = "https://www.ebi.ac.uk/gwas/rest/api/v2/associations"
with urllib.request.urlopen("https://storage.googleapis.com/public-download-files/hgnc/tsv/tsv/hgnc_complete_set.txt",timeout=90) as resp:
    catalog=csv.DictReader(resp.read().decode().splitlines(), delimiter="\t")
    coding={r["symbol"] for r in catalog if r["status"]=="Approved" and r["locus_group"]=="protein-coding gene"}
assert len(coding)>18000
sets = []
variants = []
for trait, filename in [("EFO_0007788","whr"),("OBA_1000025","breast")]:
    genes = set()
    seen = set()
    rsids=set()
    qualified=0
    with open(filename + ".csv","w") as f:
        writer = csv.writer(f)
        writer.writerow(["trait","association_id","study","rs_id","effect_allele","mapped_genes","p_value","beta"])
        p=-1
        while True:
            p+=1
            url = f"{base}?efo_id={trait}&show_child_traits=false&page={p}&size=200"
            for attempt in range(4):
                try:
                    with urllib.request.urlopen(url,timeout=35) as response:
                        data=json.load(response)
                    break
                except OSError:
                    if attempt==3: raise
                    time.sleep(3*(attempt+1))
            for item in data["_embedded"]["associations"]:
                assert trait in {t["efo_id"] for t in item["efo_traits"]}
                uid=item["association_id"]
                if uid in seen: continue
                seen.add(uid)
                if float(item["p_value"]) >= 5e-8: continue
                qualified+=1
                mapped=sorted(coding.intersection(item.get("mapped_genes") or []))
                genes.update(g for g in mapped if g and g!="NR")
                for allele in item.get("snp_allele") or [{}]:
                    if allele.get('rs_id','').startswith('rs'): rsids.add(allele['rs_id'])
                    writer.writerow([trait,uid,item["accession_id"],allele.get("rs_id"),allele.get("effect_allele"),"|".join(mapped),item["p_value"],item.get("beta")])
            if "next" not in data["_links"]: break
            time.sleep(.65)
    print("AUDIT",trait,len(seen),"of",data["page"]["totalElements"],"genes",len(genes))
    assert len(seen)==data["page"]["totalElements"]
    print("SIGNIFICANT",trait,qualified)
    variants.append(rsids)
    sets.append(genes)
with open("shared_rsids.csv","w") as f:
    writer=csv.writer(f);writer.writerow(["rsID"]);writer.writerows([x] for x in sorted(set.intersection(*variants)))
print("SHARED_RSIDS",len(set.intersection(*variants)))
common=sorted(set.intersection(*sets))
print("OVERLAP",common)
with open("common.csv","w") as f:
    w=csv.writer(f); w.writerow(["mapped_gene"]); w.writerows([g] for g in common)
