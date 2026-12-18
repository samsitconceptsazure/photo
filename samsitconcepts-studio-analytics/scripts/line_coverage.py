"""Dependency-free app line execution report, not branch or pytest-cov coverage."""
import dis,json,sys,types
from pathlib import Path
import pytest
root=Path("app").resolve()
hits={}
def local_trace(frame,event,arg):
    if event=="line":hits.setdefault(frame.f_code.co_filename,set()).add(frame.f_lineno)
    return local_trace
def traceline(frame,event,arg):
    # Filter at call boundaries, avoiding per-line path resolution in third-party code.
    if event=="call" and frame.f_code.co_filename.startswith(str(root)+"/"):
        return local_trace
    return None
def lines(code):
    result={line for _,line in dis.findlinestarts(code) if line>0}
    for child in code.co_consts:
        if isinstance(child,types.CodeType):result.update(lines(child))
    return result
sys.settrace(traceline)
try: result=pytest.main(["-q"])
finally: sys.settrace(None)
report={}
for p in root.rglob("*.py"):
    total=lines(compile(p.read_text(),str(p),"exec")); executed=hits.get(str(p),set())&total
    report[str(p.relative_to(root))]={"covered_lines":len(executed),"traceable_lines":len(total)}
Path(sys.argv[1]).write_text(json.dumps({"kind":"stdlib line execution, not branch coverage","files":report},indent=2)+"\n")
sys.exit(int(result))
