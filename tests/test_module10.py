import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from engineering_kpis import calculate
from incident_drill import catalog,drill
class Tests(unittest.TestCase):
    def test_all_scenarios(self):
        self.assertEqual(len(catalog()),40)
        for f in catalog():self.assertTrue(drill(f)["decision"].startswith("HOLD"))
        self.assertIn("DBA",drill("F40",True)["decision"])
        self.assertIn("SIMULATED",drill("F09",True)["decision"])
        with self.assertRaises(ValueError):drill("F41")
    def test_kpis(self):
        start="2026-01-01T00:00:00Z";end="2026-01-03T00:00:00Z"
        def row(i,k,o):return {"id":str(i),"type":k,"outcome":o,"started_at":start,"completed_at":"2026-01-01T02:00:00Z"}
        rows=[row(1,"deployment","success"),row(2,"deployment","failed"),row(3,"pipeline","success"),row(4,"pipeline","failed"),row(5,"recovery","restored"),row(6,"vulnerability","verified_fixed")]
        r=calculate(rows,start,end)
        self.assertEqual(r["deployment_frequency_per_day"],1);self.assertEqual(r["change_failure_rate"],.5)
        self.assertEqual(r["pipeline_success_rate"],.5);self.assertEqual(r["change_lead_time_hours_mean"],2)
        self.assertEqual(r["failed_deployment_recovery_hours_mean"],2);self.assertEqual(r["vulnerability_remediation_hours_mean"],2)
        self.assertIsNone(calculate([],start,end)["pipeline_success_rate"])
        with self.assertRaises(ValueError):calculate(rows+rows,start,end)

    def test_delivery_hierarchy(self):
        from build_delivery_backlog import build
        from collections import Counter
        rows=build(); lookup={r["Issue ID"]:r for r in rows}
        self.assertEqual(Counter(r["Issue Type"] for r in rows),{"Epic":10,"Story":40,"Task":40,"Subtask":60,"Bug":20})
        for r in rows:
            kind=r["Issue Type"]
            if kind=="Epic":self.assertFalse(r["Parent"])
            elif kind=="Subtask":self.assertIn(lookup[r["Parent"]]["Issue Type"],("Story","Task","Bug"))
            else:self.assertEqual(lookup[r["Parent"]]["Issue Type"],"Epic")
            if r["Linked Story"]:self.assertEqual(lookup[r["Linked Story"]]["Issue Type"],"Story")
