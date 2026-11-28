"""Verify every published asset against its Git blob hash and safe local SVG structure."""
import hashlib,json,re,unittest,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/"assets/adipolab-v4/"
class TestAssets(unittest.TestCase):
 def test_inventory(self):
  items=json.loads((ASSETS/"manifest-svg.json").read_text())["assets"]
  self.assertEqual(len(items),78)
  self.assertEqual(len({x["path"] for x in items}),78)
  self.assertEqual(sum(x["path"].endswith(".svg") for x in items),74)
  self.assertEqual(sum(x["path"].endswith(".webp") for x in items),4)
  page=(ROOT/"design-library.html").read_text()
  for item in items:
   f=(ASSETS/item["path"]).resolve()
   self.assertTrue(f.is_relative_to(ASSETS.resolve()))
   data=f.read_bytes()
   self.assertEqual(hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest(),item["sha"],item["path"])
   self.assertIn('src="./assets/adipolab-v4/'+item["path"]+'"',page)
   if f.suffix==".svg":
    root=ET.fromstring(data)
    self.assertTrue(root.tag.endswith("svg"))
    self.assertIn("viewBox",root.attrib)
    self.assertNotRegex(data.decode(),r'(?i)<(?:script|foreignObject)\b|\bon\w+\s*=|(?:href|src)\s*=')
 def test_tokens_linked(self):
  for name in ("index.html","cycle-review.html","evidence.html","design-library.html"):
   self.assertIn('href="./design-tokens.css"',(ROOT/name).read_text())
if __name__=="__main__":unittest.main()
