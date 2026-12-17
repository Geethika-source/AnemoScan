import json, os
from pathlib import Path
p=Path("tests/reports/image-scan.json")
r=json.loads(p.read_text())
assert isinstance(r.get("Results"),list) and r["Results"], "Missing scan results"
vs=[v for result in r["Results"] for v in (result.get("Vulnerabilities") or [])]
blocked=[v for v in vs if v.get("Severity")=="CRITICAL" or (v.get("Severity")=="HIGH" and str(v.get("FixedVersion") or "").strip())]
remaining=[v for v in vs if v.get("Severity")=="HIGH" and not str(v.get("FixedVersion") or "").strip()]
lines=["# Image vulnerability gate",f"Blocking findings: {len(blocked)}",f"Unfixed HIGH findings (accepted for QA only): {len(remaining)}","", "| CVE | Package | Installed | Fixed |", "|---|---|---|---|"]
for v in vs:
    lines.append("| "+" | ".join(str(v.get(k) or "Not listed").replace("|","/") for k in ("VulnerabilityID","PkgName","InstalledVersion","FixedVersion"))+" |")
text="\n".join(lines)+"\n"
Path("tests/reports/image-policy.md").write_text(text,encoding="utf-8")
if os.getenv("GITHUB_STEP_SUMMARY"):
    with open(os.environ["GITHUB_STEP_SUMMARY"],"a",encoding="utf-8") as f: f.write(text)
print(text)
raise SystemExit(1 if blocked else 0)
