"""Policy checks for request files. Standard library only.

Fails (exit 1) when any requests/RITM*.tf.json breaks a rule:
- the file name and the module's request value match
- Production has no expires_on; other environments have one, not in the past
- Restricted data has encrypt_disk = true
- every required tag value is present
"""
import datetime
import json
import pathlib
import re
import sys

REQUIRED = ["request", "owner", "cost_center", "data_class", "environment", "os", "size"]
errors = []
files = sorted(pathlib.Path("requests").glob("*.tf.json"))
today = datetime.date.today()

for f in files:
    m = re.fullmatch(r"(RITM[0-9]{7})\.tf\.json", f.name)
    if not m:
        errors.append(f"{f}: file name must be RITM#######.tf.json")
        continue
    try:
        doc = json.loads(f.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        errors.append(f"{f}: not valid JSON ({e})")
        continue
    mods = doc.get("module", {})
    if list(mods) != [f"vm_{m.group(1).lower()}"]:
        errors.append(f"{f}: must contain exactly one module named vm_{m.group(1).lower()}")
        continue
    v = mods[f"vm_{m.group(1).lower()}"]
    if v.get("source") != "../modules/vm":
        errors.append(f"{f}: module source must be ../modules/vm")
    for k in REQUIRED:
        if not v.get(k):
            errors.append(f"{f}: missing {k}")
    if v.get("request") != m.group(1):
        errors.append(f"{f}: request value {v.get('request')!r} does not match the file name")
    env, exp = v.get("environment"), v.get("expires_on")
    if env == "Production" and exp is not None:
        errors.append(f"{f}: Production must not have expires_on")
    if env in ("Development", "Test"):
        if not exp:
            errors.append(f"{f}: {env} must have expires_on")
        else:
            try:
                if datetime.date.fromisoformat(exp) < today:
                    errors.append(f"{f}: expires_on {exp} is in the past")
            except ValueError:
                errors.append(f"{f}: expires_on {exp!r} is not a date")
    if v.get("data_class") == "Restricted" and v.get("encrypt_disk") is not True:
        errors.append(f"{f}: Restricted data requires encrypt_disk = true")

for e in errors:
    print(f"POLICY FAIL {e}")
print(f"checked {len(files)} request file(s), {len(errors)} problem(s)")
sys.exit(1 if errors else 0)
