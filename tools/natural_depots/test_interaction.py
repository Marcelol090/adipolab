"""All genotypes and outcomes below are deliberately artificial."""
import itertools
import unittest
from interaction import analyze
from design import conditions

class Validation(unittest.TestCase):
    def setUp(self):
        self.manifest, self.calls, self.assay = [], [], []
        self.panel = [dict(gene="KLF14", rsid="rs123", build="GRCh38", effect_allele="A", weight=".2", weight_source="synthetic")]
        for donor in range(8):
            d = "synthetic" + str(donor)
            self.manifest.append(dict(donor=d, dna_id=d+"dna", target_id=d+"t", abd_id=d+"a",
                consent="1", link_verified="1", exposure_verified="1", target_site="femoral", abd_site="abdominal_subcutaneous"))
            self.calls.append(dict(self.panel[0], dna_id=d+"dna", dosage=donor//4, qc_pass="1"))
            for site, a, b, c in itertools.product("ta", (0,1), (0,1), (0,1)):
                gain = (a+b+c+a*b*c*(donor%4+4*(donor//4))) * (site=="t")
                self.assay.append(dict(sample_id=d+site,e2=0,A=a,B=b,C=c,new_small=10+gain,
                    adipoq=2+gain,il6=1,mcp1=1,viability_pct=95))

    def run_model(self, **kw):
        return analyze(self.manifest,self.calls,self.assay,self.panel,"KLF14","femoral",0,.5,2,**kw)

    def test_factorial(self):
        design = list(conditions())
        self.assertEqual(len(set(design)),64)
        self.assertEqual(sum(r[-1]=="factorial" for r in design),32)

    def test_interaction(self):
        out=self.run_model()
        self.assertEqual(out["eligible_group_sizes"],[4,4])
        self.assertEqual(out["descriptive_two_gate_passes"],8)
        self.assertAlmostEqual(out["panel_score_summary"]["mean"],.1)
        for row in out["comparisons"]:
            self.assertAlmostEqual(row["interaction"],4)
            self.assertGreater(row["approx_n_per_stratum_80pct"],2)

    def test_duplicate(self):
        self.assay.append(self.assay[0])
        with self.assertRaises(ValueError): self.run_model()

    def test_missing_and_unverified(self):
        self.assay.pop()
        self.manifest[0]["link_verified"]="0"
        self.assertEqual(self.run_model()["eligible_group_sizes"],[3,3])

    def test_missing_diagnosis(self):
        self.assertEqual(self.run_model(combined_phenotype=True)["eligible_group_sizes"],[0,0])

    def test_tissue_inflammation(self):
        next(r for r in self.assay if r["sample_id"]=="synthetic0t" and r["A"]*r["B"]*r["C"])["mcp1"]=2
        self.assertEqual(self.run_model()["descriptive_two_gate_passes"],7)

    def test_bad_call(self):
        self.calls[0]["effect_allele"]="T"
        with self.assertRaises(ValueError): self.run_model()

    def test_no_absolute_gain(self):
        for r in self.assay:
            r["new_small"]=10 if r["sample_id"].endswith("t") else 10-r["A"]
        self.assertEqual(self.run_model()["descriptive_two_gate_passes"],0)

if __name__=="__main__": unittest.main()
