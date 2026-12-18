"""python3 walkthrough_check.py walkthrough.json [--check walk|floors] [--tolerance <m>] [--name <Name>] [--logs <dir>]

Evaluate the result of the walkthrough run on the 3D model.

The walkthrough itself runs in the DCC tool (Blender snippet in reference/model-qa-snippets.md); this script only
judges its result file so that a lazy or empty walk cannot pass:
  {"params": {"grid": 0.25, "stepHeight": 0.2, "headClearance": 2.1, "eyeHeight": 1.62},
   "rooms": {"total": 12, "reached": 12, "unreachable": []},
   "dropEdges": {"over1m": 24, "withoutBarrier": 0}}
Optional: params.toolClearHeight (clear height in m where tools stand).
FAIL: no room walked (total < 1, reached == 0), more unreachable rooms than rooms, unreachableRooms != 0, a drop edge over 1 m
without barrier, grid > 0.25 m, stepHeight > 0.2 m, eyeHeight != 1.62 m (avatar-standard.md), headClearance < 2.10 m (clear height, measured on the walking path), missing
keys. REVIEW (warning, never FAIL): params.toolClearHeight < 4.62 m, because 4.62 m is a MINIMUM clear height
where tools stand (all tools must fit): tools can penetrate the ceiling/geometry; above 4.62 m is fine. Missing, unparsable or empty file, rooms.total/rooms.reached not int, or
reached + len(unreachable) != total: exit 2. Exit codes: see gate_common.py.

--check selects the parts (comma separated; default walk, as before). floors is the floor part (floor absolutely flat, location-rules.md):
  {"floors": {"levels": [{"name": "EG", "y_min": 0.0, "y_max": 0.002}, ...],
              "transitions": [{"from": "EG", "to": "OG", "via": "stairs|ramp|none|..."}]}}
(y_min/y_max in m: lowest and highest floor height of one level, a level = floor surfaces connected without stairs or ramp.)
--tolerance <m> is the allowed span (y_max - y_min) per level and has NO default (the owner has not named a number): without it the
result is REVIEW with the span per level, with it a span over the tolerance is FAIL. A height change between two levels whose
transition is not stairs or ramp is FAIL, as is a level that no stairs/ramp reaches from the first level. A missing or empty floors
section, a level without numeric y_min <= y_max, a transition to an unknown level or a negative tolerance: exit 2.
--name gives the report its own file <logs>/walkthrough_check_<Name>.txt (header "# walkthrough_check_<Name> <date>"); without it the
file is walkthrough_check.txt (walk) or walkthrough_check_floors.txt.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / "shared/core/scripts/gate_common.py").is_file()) / "shared/core/scripts"))
from gate_common import finish, unusable  # noqa: E402

LIMITS = (("grid", "<=", 0.25), ("stepHeight", "<=", 0.2), ("eyeHeight", "==", 1.62), ("headClearance", ">=", 2.1))
TOOL_MIN_CLEAR_HEIGHT = 4.62
CHECKS = ("walk", "floors")
RAMP_OR_STAIRS = ("stairs", "ramp")
NAME_OK = re.compile(r"[A-Za-z0-9][A-Za-z0-9_\-]*")


def is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def is_num(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def section(data, key):
    value = data.get(key)
    return value if isinstance(value, dict) else {}


def evaluate(data):
    """Returns (errors, reviews)."""
    errors, reviews = [], []
    params = section(data, "params")
    for key, op, limit in LIMITS:
        value = params.get(key)
        ok = is_num(value) and ((op == "<=" and value <= limit) or (op == ">=" and value >= limit - 1e-9)
                                or (op == "==" and abs(value - limit) < 1e-6))
        if not ok:
            errors.append("Parameter %s=%s verletzt die Vorgabe (%s %s)" % (key, value, op, limit))
    tool_height = params.get("toolClearHeight")
    if is_num(tool_height) and tool_height < TOOL_MIN_CLEAR_HEIGHT - 1e-9:
        reviews.append("toolClearHeight=%s m < %s m (Mindesthoehe): Tools koennen Decke/Geometrie durchdringen"
                       % (tool_height, TOOL_MIN_CLEAR_HEIGHT))
    rooms = section(data, "rooms")
    total, unreachable = rooms.get("total"), rooms.get("unreachable")
    if not is_int(total) or total < 1:
        errors.append("rooms.total fehlt oder < 1: eine Begehung ohne Raum ist kein Beleg")
    if rooms.get("reached") == 0:
        errors.append("rooms.reached == 0: kein Raum betreten, die Begehung belegt nichts")
    if not isinstance(unreachable, list):
        errors.append("rooms.unreachable fehlt")
    else:
        if is_int(total) and len(unreachable) > total:
            errors.append("rooms.unreachable (%d) hat mehr Eintraege als rooms.total (%d)" % (len(unreachable), total))
        if unreachable:
            errors.append("unreachableRooms == %d: %s" % (len(unreachable), ", ".join(map(str, unreachable))))
    drop = section(data, "dropEdges")
    if not is_int(drop.get("over1m")) or not is_int(drop.get("withoutBarrier")):
        errors.append("dropEdges.over1m und dropEdges.withoutBarrier fehlen")
    elif drop["withoutBarrier"]:
        errors.append("dropEdgesOver1mWithoutBarrier == %d" % drop["withoutBarrier"])
    return errors, reviews


def floors_problem(data):
    """Reason string if the floors section cannot be trusted (exit 2), else None."""
    floors = section(data, "floors")
    levels, transitions = floors.get("levels"), floors.get("transitions")
    if not isinstance(levels, list) or not levels:
        return "floors.levels fehlt oder ist leer: eine Planheit ohne Ebene ist kein Beleg"
    names = []
    for index, level in enumerate(levels):
        if not isinstance(level, dict) or not isinstance(level.get("name"), str) or not level["name"].strip():
            return "floors.levels[%d] ist kein Objekt mit name" % index
        if not is_num(level.get("y_min")) or not is_num(level.get("y_max")) or level["y_max"] < level["y_min"]:
            return "floors.levels[%d] (%s): y_min und y_max (Zahlen, y_min <= y_max) sind Pflicht" % (index, level["name"])
        names.append(level["name"])
    if len(set(names)) != len(names):
        return "floors.levels: Ebenennamen sind nicht eindeutig"
    if not isinstance(transitions, list):
        return "floors.transitions fehlt (Liste, bei nur einer Ebene leer)"
    for index, move in enumerate(transitions):
        if not isinstance(move, dict) or move.get("from") not in names or move.get("to") not in names or not isinstance(move.get("via"), str):
            return "floors.transitions[%d]: from und to muessen Ebenen aus floors.levels nennen, via ist Pflicht" % index
    return None


def evaluate_floors(data, tolerance=None):
    """Returns (lines, errors, reviews): the span (y_max - y_min) per level against the tolerance, every height change must be
    stairs or ramp, every level must be reachable over stairs or ramp from the first one."""
    levels = {level["name"]: level for level in data["floors"]["levels"]}
    lines, errors, reviews = [], [], []
    for name, level in levels.items():
        span = level["y_max"] - level["y_min"]
        lines.append("Ebene %s: Spanne %g m (Hoehe %g bis %g m)" % (name, round(span, 6), level["y_min"], level["y_max"]))
        if tolerance is not None and span > tolerance + 1e-9:
            errors.append("Ebene %s: Spanne %g m ueber der Toleranz %g m (Boden nicht plan)" % (name, round(span, 6), tolerance))
    if tolerance is None:
        reviews.append("keine Toleranz (--tolerance) angegeben: die Planheit ist nicht entschieden, Spannen siehe oben")
    joined = {next(iter(levels))}
    for move in data["floors"]["transitions"]:
        height = abs((levels[move["to"]]["y_min"] + levels[move["to"]]["y_max"]) - (levels[move["from"]]["y_min"] + levels[move["from"]]["y_max"])) / 2
        lines.append("Uebergang %s -> %s: %s, Hoehenwechsel %g m" % (move["from"], move["to"], move["via"], round(height, 2)))
        if move["via"] not in RAMP_OR_STAIRS:
            errors.append("Hoehenwechsel %s -> %s (%g m) ohne Treppe oder Rampe (via %s)" % (move["from"], move["to"], round(height, 2), move["via"]))
    grown = True
    while grown:
        grown = False
        for move in data["floors"]["transitions"]:
            if move["via"] in RAMP_OR_STAIRS and (move["from"] in joined) != (move["to"] in joined):
                joined.update((move["from"], move["to"]))
                grown = True
    errors += ["Ebene %s: von keiner Treppe oder Rampe erreichbar" % name for name in levels if name not in joined]
    return lines, errors, reviews


def inconsistent(data):
    """Reason string if the room counts cannot be trusted (exit 2), else None."""
    rooms = section(data, "rooms")
    total, reached, unreachable = rooms.get("total"), rooms.get("reached"), rooms.get("unreachable")
    if not is_int(total) or not is_int(reached) or not isinstance(unreachable, list):
        return "rooms.total, rooms.reached (int) und rooms.unreachable (Liste) sind Pflicht"
    if reached + len(unreachable) != total:
        return "rooms.reached (%d) + unreachable (%d) != rooms.total (%d)" % (reached, len(unreachable), total)
    return None


def parse_checks(value):
    """--check value (comma separated) -> tuple of parts in CHECKS order; ValueError for an unknown part."""
    parts = [v.strip() for v in (value or "walk").split(",") if v.strip()]
    unknown = [v for v in parts if v not in CHECKS]
    if unknown or not parts:
        raise ValueError("unbekannte Pruefteile: %s (erlaubt: %s)" % (", ".join(unknown) or "keine", ", ".join(CHECKS)))
    return tuple(c for c in CHECKS if c in parts)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("walkthrough")
    parser.add_argument("--check", help="Pruefteile, kommagetrennt: walk (Standard), floors ")
    parser.add_argument("--tolerance", type=float, help="floors: erlaubte Spanne je Ebene in m (kein Standard; ohne Angabe REVIEW)")
    parser.add_argument("--name", help="eigener Berichtsname: <logs>/walkthrough_check_<Name>.txt")
    parser.add_argument("--logs")
    args = parser.parse_args(argv)
    if args.name is not None and not NAME_OK.fullmatch(args.name):
        return unusable("walkthrough_check", "Berichtsname %r ungueltig (erlaubt: Buchstaben, Ziffern, _ und -, kein Pfad)" % args.name, None)
    try:
        checks = parse_checks(args.check)
    except ValueError as exc:
        return unusable("walkthrough_check", str(exc), args.logs)
    report = "walkthrough_check_" + args.name if args.name else "walkthrough_check" if checks == ("walk",) else "walkthrough_check_" + "-".join(checks)
    if args.tolerance is not None and ("floors" not in checks or args.tolerance < 0):
        return unusable(report, "--tolerance gilt nur fuer --check floors und muss >= 0 sein", args.logs)
    path = Path(args.walkthrough)
    if not path.is_file():
        return unusable(report, "Ergebnisdatei fehlt: " + args.walkthrough, args.logs)
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (ValueError, OSError) as exc:
        return unusable(report, "Ergebnisdatei nicht lesbar: %s" % exc, args.logs)
    if not isinstance(data, dict) or not data:
        return unusable(report, "Ergebnisdatei leer: keine Begehung belegt", args.logs)
    errors, reviews, lines = [], [], []
    if "walk" in checks:
        reason = inconsistent(data)
        if reason:
            return unusable(report, reason, args.logs)
        errors, reviews = evaluate(data)
        lines.append("Stichprobe, kein Capsule-Sweep: Grenze im Bericht benennen")
    if "floors" in checks:
        reason = floors_problem(data)
        if reason:
            return unusable(report, reason, args.logs)
        more = evaluate_floors(data, args.tolerance)
        lines, errors, reviews = lines + more[0], errors + more[1], reviews + more[2]
    return finish(report, errors, reviews, args.logs, lines)


if __name__ == "__main__":
    sys.exit(main())
