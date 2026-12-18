"""Evaluate collider_audit.json written by the ColliderAudit editor snippet.

  python3 collider_audit_check.py collider_audit.json [--logs <dir>]

Input: {"colliders": [{"path", "isTrigger", "layer", "hasRenderer"}],
        "allowList": [{"path", "reason"}],
        "rayProbe": {"defaultMask": {"rays": n, "blockedByInvisible": n}, "allLayersMask": {"rays": n, "blockedByInvisible": n}}}
Prints the three numbers that belong into the checklist and the report. FAIL if triggersOnDefaultLayer,
renderlessSolidNotAllowed or blockedByInvisible is not 0. Empty input is never green: no colliders, a missing
mask or a probe that shot no ray (rays == 0) is unusable. Exit codes: see gate_common.py.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / "shared/core/scripts/gate_common.py").is_file()) / "shared/core/scripts"))
from gate_common import finish, unusable  # noqa: E402

MASKS = ("defaultMask", "allLayersMask")


def is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def evaluate(data):
    problems = []
    allow_rows = data.get("allowList", [])
    if not isinstance(allow_rows, list) or not all(isinstance(r, dict) and isinstance(r.get("path"), str) for r in allow_rows):
        problems.append("allowList-Eintrag ohne path oder kein Objekt")
        allow_rows = []
    allowed = {row["path"] for row in allow_rows if str(row.get("reason") or "").strip()}
    colliders = data.get("colliders", [])
    if not isinstance(colliders, list) or not all(isinstance(c, dict) and isinstance(c.get("path"), str) for c in colliders):
        problems.append("Collider-Eintrag ohne path oder kein Objekt")
        colliders = []
    triggers = [c["path"] for c in colliders
                if c.get("isTrigger") and c.get("layer") == "Default" and c["path"] not in allowed]
    renderless = [c["path"] for c in colliders
                  if not c.get("isTrigger") and not c.get("hasRenderer") and c["path"] not in allowed]
    probe = data.get("rayProbe", {})
    probe = probe if isinstance(probe, dict) else {}
    blocked = 0
    if not colliders and not problems:
        problems.append("leeres Collider-Inventar ist kein Beleg")
    for mask in MASKS:
        row = probe.get(mask)
        if not isinstance(row, dict):
            problems.append("Strahlprobe fehlt fuer " + mask)
            continue
        rays, count = row.get("rays"), row.get("blockedByInvisible")
        if not is_int(rays) or rays <= 0:
            problems.append("Strahlprobe %s: rays muss eine ganze Zahl > 0 sein" % mask)
        elif not is_int(count) or not 0 <= count <= rays:
            problems.append("Strahlprobe %s: blockedByInvisible fehlt oder ausserhalb 0..rays" % mask)
        else:
            blocked += count
    return {"triggersOnDefaultLayer": len(triggers), "renderlessSolidNotAllowed": len(renderless),
            "blockedByInvisible": blocked, "problems": problems, "offenders": triggers + renderless}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("audit")
    parser.add_argument("--logs")
    args = parser.parse_args(argv)
    path = Path(args.audit)
    if not path.is_file():
        return unusable("collider_audit_check", "Audit-Datei fehlt: " + args.audit, args.logs)
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as error:
        return unusable("collider_audit_check", "Audit-Datei kein JSON: %s" % error, args.logs)
    if not isinstance(data, dict):
        return unusable("collider_audit_check", "Audit-Datei ist kein JSON-Objekt", args.logs)
    result = evaluate(data)
    line = "triggersOnDefaultLayer %d, renderlessSolidNotAllowed %d, blockedByInvisible %d" % (
        result["triggersOnDefaultLayer"], result["renderlessSolidNotAllowed"], result["blockedByInvisible"])
    errors = list(result["problems"]) + ["offender: " + p for p in result["offenders"]]
    if result["blockedByInvisible"]:
        errors.append("%d Strahl(en) von unsichtbaren Collidern blockiert" % result["blockedByInvisible"])
    code = finish("collider_audit_check", errors, logs=args.logs, lines=[line])
    return 2 if result["problems"] else code


if __name__ == "__main__":
    sys.exit(main())
