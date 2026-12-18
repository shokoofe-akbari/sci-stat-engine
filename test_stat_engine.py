import tempfile, unittest
from pathlib import Path
from stat_engine import analyze
class StatTests(unittest.TestCase):
    def test_known_values_and_missing(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "test.csv"
            p.write_text("n,group\n1,A\n2,B\n3,A\n,B\n", encoding="utf-8")
            report = analyze(p)
            a, b = report["columns"]
            self.assertEqual((a["mean"], a["missing"], a["sample_sd"]), (2, 1, 1))
            self.assertEqual(sum(a["histogram"]["counts"]), 3)
            self.assertEqual(b["distinct"], 2)
            p.write_text("x,x\n1,2\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                analyze(p)
