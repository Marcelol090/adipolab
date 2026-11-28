"""Validate the replacement functional icon family independently of archived artwork."""
import unittest,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class GlyphCraft(unittest.TestCase):
 def test_geometry(self):
  files=list((ROOT/"assets/glyphs-v7").glob("*.svg"))
  self.assertEqual(len(files),18)
  for f in files:
   root=ET.parse(f).getroot()
   self.assertEqual(root.attrib["viewBox"],"0 0 24 24")
   self.assertEqual(root.attrib["stroke-width"],"1.65")
   self.assertEqual(root.attrib["stroke-linecap"],"round")
   self.assertEqual(root.attrib["stroke-linejoin"],"round")
   self.assertEqual(root.attrib["stroke"],"currentColor")
   self.assertTrue(all(el.tag.rsplit("}",1)[-1] in ("svg","path","rect","circle") for el in root.iter()))
   self.assertIn(f"./assets/glyphs-v7/{f.name}",(ROOT/"design-craft.css").read_text())
 def test_functional_navigation(self):
  for name in ("index.html","cycle-review.html","evidence.html"):
   page=(ROOT/name).read_text().split("const encrypted=")[0]
   self.assertNotIn("/generated/",page)
   self.assertIn('href="./phosphor-icons.css"',page)
if __name__=="__main__":unittest.main()
