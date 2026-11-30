from io import StringIO
import unittest
from vcf_panel import extract

class VCF(unittest.TestCase):
    def test_ref_allele_and_missing(self):
        vcf=StringIO("#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\td1\td2\td3\n1\t10\trs1\tA\tG\t.\tPASS\t.\tGT\t0|0\t./.\t1/1\n")
        panel=[dict(gene="KLF14",rsid="rs1",build="GRCh38",effect_allele="A")]
        self.assertEqual(list(extract(vcf,panel,"GRCh38",{"d1","d2"})),[["d1","KLF14","rs1","GRCh38","A",2,"1"]])
