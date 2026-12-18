#!/usr/bin/env python3
"""Generate proposed Jira CSV from authoritative 40 lab scope; no Jira API writes."""
import csv,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def build():
    with (ROOT/"docs/COVERAGE-MATRIX.csv").open() as f:labs=list(csv.DictReader(f))
    with (ROOT/"docs/FAULT-ROADMAP.csv").open() as f:faults=list(csv.DictReader(f))
    names=["Architecture and Foundation","Repository and Source Control","Containerization and ECR","CI and DevSecOps","Kubernetes and Configuration","Argo CD and GitOps","Identity and Application Security","Database and Integrations","Testing and Production Readiness","Operations and Handover"]
    roles=["Cloud Architect","DevOps Engineer","DevOps Engineer","Security Engineer","Platform Engineer","Platform Engineer","Security Engineer","Database / Data Engineer","QA / Release Manager","SRE / Release Manager"]
    rows=[]
    def add(id,typ,parent,link,sprint,title,role,acceptance):
        rows.append({"Issue ID":id,"Issue Type":typ,"Parent":parent,"Linked Story":link,"Sprint":sprint,"Summary":title,"Owner role":role,"Status":"Backlog","Acceptance Criteria":acceptance})
    def sprint(i):return "Sprint "+str(1 if i<=11 else 2 if i<=20 else 3 if i<=32 else 4)
    for j,n in enumerate(names,1):
        add(f"EP-{j:02}","Epic","","","",n,roles[j-1],"All mapped labs reviewed; required live evidence and acceptance signed.")
    for i,l in enumerate(labs,1):
        j=int(l["Module"][1:]); epic=f"EP-{j:02}";story=f"US-{i:03}";task=f"TASK-{i:03}";s=sprint(i)
        add(story,"Story",epic,"",s,"As an engineer, I want "+l["Title"].lower()+" so that "+l["Business scenario"][0].lower()+l["Business scenario"][1:],roles[j-1],l["Expected evidence"])
        add(task,"Task",epic,story,s,"Implement LAB "+str(i).zfill(2)+": "+l["Title"],roles[j-1],l["Procedure / test"])
        add(f"SUB-{i:03}","Subtask",task,"",s,"Execute lab checks and capture evidence",roles[j-1],l["Expected evidence"])
        if i<=20:
            add(f"SUB-{40+i:03}","Subtask",story,"",s,"Review prerequisites and negative test for "+l["Title"],"QA Engineer","Document denied or failure path, no unsafe changes, and obtain reviewer sign-off.")
    for i,r in enumerate(faults[:20],1):
        lab=int(r["Lab"]); j=int(labs[lab-1]["Module"][1:])
        add(f"BUG-{i:03}","Bug",f"EP-{j:02}",f"US-{lab:03}",sprint(lab),"POTENTIAL ONLY: "+r["Potential failure (not real incident)"],"SRE / owning engineer","Only create incident after observation. "+r["Prevention"])
    return rows
if __name__=="__main__":
    rows=build()
    with (ROOT/"docs/JIRA.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    ids={x["Issue ID"]:str(i+1) for i,x in enumerate(rows)}
    with (ROOT/"docs/module10/JIRA-IMPORT-REVIEW.csv").open("w",newline="") as f:
        fields=["Issue ID","Issue Type","Parent","Summary","Description","Labels"]
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for r in rows:
            if r["Issue Type"]=="Bug":continue # potential scenarios never import as real bugs by default
            w.writerow({"Issue ID":ids[r["Issue ID"]],"Issue Type":r["Issue Type"],"Parent":ids.get(r["Parent"],""),"Summary":r["Summary"],"Description":"Planning ID: "+r["Issue ID"]+" | Linked story: "+r["Linked Story"]+" | "+r["Sprint"]+" | "+r["Acceptance Criteria"],"Labels":"studio-analytics-training"})
    print(json.dumps(rows))
