#!/usr/bin/env python3
"""Offline tabletop triage fixtures; no fault injection, cloud calls or real incidents."""
import argparse,csv,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def catalog():
    with (ROOT/"docs/FAULT-ROADMAP.csv").open() as f:return {x["Fault ID"]:x for x in csv.DictReader(f)}
def drill(fault,validated=False,rollback_compatible=False):
    if fault not in catalog():raise ValueError("Unknown scenario")
    r=catalog()[fault]
    if fault in ("F32","F40") and not rollback_compatible:
        decision="HOLD: DBA recovery assessment; do not roll back application blindly"
    elif not validated:decision="HOLD: corrective action and independent validation pending"
    else:decision="SIMULATED closure only; obtain actual evidence before real closure"
    return {"mode":"TABLETOP_SIMULATION","fault_id":fault,"observed_fixture":r["Fixture signal"],"timeline":["detect","notify","triage","freeze promotion","diagnose","assess remediation","validate","post-incident review"],"diagnosis":r["Diagnosis"],"remediation":r["Remediation"],"prevention":r["Prevention"],"decision":decision}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("fault");p.add_argument("--validated-fixture",action="store_true");p.add_argument("--compatible-fixture",action="store_true");a=p.parse_args()
    try:print(json.dumps(drill(a.fault,a.validated_fixture,a.compatible_fixture),indent=2))
    except ValueError as e:p.exit(2,str(e)+"\n")
