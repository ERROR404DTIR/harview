import json, tempfile, unittest
from pathlib import Path
from main import load_entries, summarize, write_html
class HarTests(unittest.TestCase):
    def test_summary_and_redaction(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.har'; p.write_text(json.dumps({'log':{'entries':[{'request':{'method':'GET','url':'https://a.test/x?token=secret'},'response':{'status':200,'content':{'size':12,'mimeType':'text/plain'}},'time':42}]}}))
            rows=load_entries(p); s=summarize(rows); self.assertEqual(s['requests'],1); self.assertEqual(s['bytes'],12)
            out=Path(d)/'r.html'; write_html(rows,s,out); self.assertNotIn('secret',out.read_text())
    def test_invalid_har(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.json'; p.write_text('{}')
            with self.assertRaises(ValueError): load_entries(p)
if __name__=='__main__': unittest.main()
