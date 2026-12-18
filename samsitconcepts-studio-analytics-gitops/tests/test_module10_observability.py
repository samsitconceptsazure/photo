import json, tempfile, unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from observability import inject
import yaml

class Tests(unittest.TestCase):
    def test_profile(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p=root/"runtime_security";p.mkdir()
            f=p/"observability.json"
            record={"source_commit":"a"*40,"images":{"backend":{"repository":"example","digest":"sha256:"+"b"*64}}}
            rendered=yaml.safe_dump({"kind":"Deployment","spec":{"template":{"spec":{"containers":[{"image":"example@sha256:"+"b"*64}]}}}})
            def write(enabled,commit): f.write_text(json.dumps({"enabled":enabled,"approved_source_commit":commit,"environment":"dev"}))
            write(False,None); self.assertEqual(inject(rendered,root,"dev",record),rendered)
            write(True,"b"*40)
            with self.assertRaises(ValueError):inject(rendered,root,"dev",record)
            write(True,"a"*40)
            self.assertIn("M10_IMAGE_DIGEST",inject(rendered,root,"dev",record))
            self.assertEqual(inject(rendered,root,"prod",record),rendered)
