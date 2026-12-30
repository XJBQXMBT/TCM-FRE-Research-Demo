"""Compare only the Lean build target independently of the frozen version and commit."""
import re
def check_manifest(reference,actual):
    header=r"Lean \(version 4\.24\.0, ([A-Za-z0-9_.-]+), commit [0-9a-f]{40}, Release\)"
    def normalized(doc):
        lines=doc.split("\n")
        match=re.fullmatch(header,lines[2])
        if not match:raise ValueError("unexpected Lean release metadata")
        lines[2]=lines[2][:match.start(1)]+"<platform>"+lines[2][match.end(1):]
        return lines
    if normalized(reference)!=normalized(actual):
        raise ValueError("Lean build identity or proof manifest mismatch")
