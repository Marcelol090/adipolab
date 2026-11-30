import tempfile
import unittest
from pathlib import Path
from paired_depot_audit import gates, contrasts, planning

class TestDepot(unittest.TestCase):
    def test_gates(self):
        for point, expected in [((1,0,1),(False,True)), ((2,2,1),(True,False)),
                                ((2,1,1),(True,True)), ((0,-4,0),(False,True))]:
            self.assertEqual(gates(*point),expected)
        with self.assertRaises(ValueError):
            gates(float("nan"),0,1)
    def test_blocks(self):
        rows=["a,gluteal,treated,4","a,gluteal,vehicle,1","a,abdominal_subcutaneous,treated,3",
              "a,abdominal_subcutaneous,vehicle,2"]
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"intervention.csv"
            for data,valid in [(rows,True),(rows[:-1],False),(rows+[rows[0]],False)]:
                path.write_text("donor,site,arm,value\n"+"\n".join(data))
                if valid:
                    self.assertEqual(contrasts(path,"gluteal"),[2.0])
                else:
                    with self.assertRaises(ValueError):
                        contrasts(path,"gluteal")
    def test_variance(self):
        result=planning([0,1,2],1)
        self.assertEqual(result["variance"],1.0)
        self.assertEqual(result["n80"],10)
if __name__=="__main__":
    unittest.main()
