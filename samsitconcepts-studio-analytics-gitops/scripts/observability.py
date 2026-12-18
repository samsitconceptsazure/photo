"""Reviewed CMP opt-in: telemetry never bypasses existing release gates."""
import json,re
import yaml
from release_contract import require

def inject(rendered,root,env,release):
    p=root/"runtime_security"/"observability.json"
    if not p.exists(): # Compatibility with reviewed pre-M10 bundles.
        return rendered
    conf=json.loads(p.read_text())
    require(set(conf)=={"enabled","approved_source_commit","environment"} and type(conf["enabled"]) is bool
            and conf["environment"]=="dev","Invalid observability profile")
    if not conf["enabled"]:
        require(conf["approved_source_commit"] is None,"Disabled profile must not pin a release")
        return rendered
    require(re.fullmatch("[a-f0-9]{40}",conf["approved_source_commit"] or "") is not None,"Reviewed telemetry source required")
    if env!="dev":
        return rendered
    require(conf["approved_source_commit"]==release["source_commit"],"Telemetry source not approved; review new or rollback release")
    docs=list(yaml.safe_load_all(rendered))
    for obj in docs:
        if obj["kind"]!="Deployment":
            continue
        for c in obj["spec"]["template"]["spec"]["containers"]:
            for component, ref in release["images"].items():
                if c["image"]==ref["repository"]+"@"+ref["digest"]:
                    values={"M10_TELEMETRY":"true","M10_ENV":env,"M10_IMAGE_DIGEST":ref["digest"]}
                    entries=c.setdefault("env",[])
                    require(not ({e["name"] for e in entries}&values.keys()),"Duplicate telemetry configuration")
                    entries.extend({"name":k,"value":v} for k,v in values.items())
    return yaml.safe_dump_all(docs,sort_keys=False)
