"""Host prerequisite check: a spawner in the scene is not a working tool.

  python3 host_prereq_check.py spawner_inventory.json workspace_config_raw.json [--flag-types woolKnot,weatherStation,workspacePoster,ladders] [--name <Name>] [--logs <dir>]
  python3 host_prereq_check.py spawner_inventory.json --require-types standard|<Typ>[|<Alternative>],... [--name <Name>] [--logs <dir>]

spawner_inventory.json: {"spawners": [{"path": "...", "type": "woolKnot"}]} for ALL spawners of the scene (written by the
editor snippet in reference/unity-audit-snippets.sdk.md, section 2); type names are compared without a "Spawner_" prefix, case and
underscores. workspace_config_raw.json: the saved raw workspace configuration as JSON (any nesting; optional, only if such a file is available; without it use --require-types).
Every config-gated spawner type (default list: placeholders-and-zones.sdk.md "Platzhalter fuer RAUM-Tools",
extend with --flag-types) must have its flag true; otherwise the line is an EXTERN checklist row (not done, concrete
change request) and no further bundle build is made for it. An empty inventory is unusable. Exit codes: see gate_common.py.

--require-types (no workspace config needed) checks that the scene HAS the required tools: every comma-separated group
needs at least one spawner whose type matches one of its "|" alternatives (same type matching as above; an entry also matches by its "prefab" name and by the group COMPONENT_GROUPS gives its component "type"). RAUM tools are placed as needed: name exactly
the types the order asks for (for example --require-types Spawner_Bin). "standard" is only a preset for orders that ask for the full tool set of the
usable area: Archive, Music Box (single or double), Ladder, Bin, Wool Ball, Weather Station. The SDK minimum (spawn point, Voice Zone) is not part of it. A missing group is a FAIL line; the report prints one line "Zaehlbeleg <Gruppe>: <n>" per group. The inventory may
be the "tools" list of a scene audit (reference/scene-audit-schema.md); its "szene", "szene_sha256", "zeit" are printed as the
lines "Szene:", "Szene-Hash:", "Zeit:" (count evidence needs them); without them the result is REVIEW.

--name gives the report its own file: <logs>/host_prereq_check_<Name>.txt, header "# host_prereq_check_<Name> <date>" (a gate matches
the header to the script by the prefix "host_prereq_check"). Without --name the file is host_prereq_check.txt. One run per
check target (for example --require-types Spawner_Bin --name place-bin) keeps the reports apart.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / "shared/core/scripts/gate_common.py").is_file()) / "shared/core/scripts"))
from gate_common import finish, unusable  # noqa: E402

DEFAULT_FLAG_TYPES = ("woolKnot", "weatherStation", "workspacePoster", "ladders")


STANDARD_REQUIRED = "Spawner_Archiv,Spawner_MusicStation|Spawner_MusicStationDouble,Spawner_Ladder,Spawner_Bin,Spawner_Woolknot,Spawner_WeatherStation"


# Component type (class name on the scene object, found through the base class ToolSpawnerBase) -> tool group name as in STANDARD_REQUIRED.
# The gate used to compare prefab names only; a tool placed as a component (BinSpawner) has no "Spawner_" prefab name in the audit.
# Names marked (F) are not documented in the SDK README (seen in scene audits); ArchiveSpawner is documented there. A component with
# no entry here (SpawnLocationSpawner, MusicSpeakerSpawner, ToolBoxSpawner, WorkspacePosterSpawner and ToolSelectorSpawner, whose concrete tool
# sits in a field the README does not name) counts for no group; the audit still lists it, and its offered tools (tools[].selector) are offers, not placed tools.
COMPONENT_GROUPS = {
    "ArchiveSpawner": "Spawner_Archiv",
    "MusicStationSpawner": "Spawner_MusicStation",             # (F)
    "MusicStationDoubleSpawner": "Spawner_MusicStationDouble",  # (F)
    "BinSpawner": "Spawner_Bin",                                 # (F)
    "WoolKnotSpawner": "Spawner_Woolknot",                       # (F)
    "WeatherStationSpawner": "Spawner_WeatherStation",           # (F)
    "LadderSpawner": "Spawner_Ladder",                           # (F) derives from the tool base class; prefab Spawner_Ladder
}


def norm(name):
    return re.sub(r"^spawner_?", "", name.lower()).replace("_", "")


def find_flag(config, key):
    """Value of the first boolean entry whose key equals `key` (normalised), searched recursively."""
    if isinstance(config, dict):
        for name, value in config.items():
            if norm(name) == norm(key) and isinstance(value, bool):
                return value
        for value in config.values():
            found = find_flag(value, key)
            if found is not None:
                return found
    elif isinstance(config, list):
        for value in config:
            found = find_flag(value, key)
            if found is not None:
                return found
    return None


def gated_counts(inventory, flag_types=DEFAULT_FLAG_TYPES):
    gated = {norm(t): t for t in flag_types}
    counts = {}
    for spawner in inventory.get("spawners", []):
        key = norm(spawner.get("type", ""))
        if key in gated:
            counts[gated[key]] = counts.get(gated[key], 0) + 1
    return counts


def evaluate(inventory, config, flag_types=DEFAULT_FLAG_TYPES):
    counts = gated_counts(inventory, flag_types)
    rows = []
    for spawner_type, count in sorted(counts.items()):
        flag = find_flag(config, spawner_type)
        if flag is not True:
            state = "false" if flag is False else "fehlt in der Rohantwort"
            rows.append("EXTERN: %d x %s im Content, Workspace-Flag %s -> Freischaltung durch Nutzer/RAUM-Support noetig" % (count, spawner_type, state))
    return rows


def required_groups(spec):
    """'a|b,c' -> [['a', 'b'], ['c']]; 'standard' is the list of the usable area."""
    spec = STANDARD_REQUIRED if spec.strip().lower() == "standard" else spec
    return [[alt.strip() for alt in group.split("|") if alt.strip()] for group in spec.split(",") if group.strip("| ")]


def check_required(inventory, groups):
    """Returns (count lines, missing group names); a group counts every spawner of any of its alternatives."""
    present = []  # per tool entry: the normalised names it answers to (component type, prefab name, the group its component type maps to)
    for entry in inventory:
        if not isinstance(entry, dict):
            continue
        names = {norm(str(entry.get("type", ""))), norm(str(entry.get("prefab", "")))}
        names.add(norm(COMPONENT_GROUPS.get(str(entry.get("type", "")), "")))
        present.append(names - {""})
    lines, missing = [], []
    for group in groups:
        wanted = {norm(alt) for alt in group}
        found = sum(1 for names in present if names & wanted)
        name = "|".join(group)
        lines.append("Zaehlbeleg %s: %d" % (name, found))
        if not found:
            missing.append(name)
    return lines, missing


NAME_OK = re.compile(r"[A-Za-z0-9][A-Za-z0-9_\-]*")


def require_types(args, report):
    try:
        data = json.loads(Path(args.inventory).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as error:
        return unusable(report, "Eingabe fehlt oder ist kein JSON: %s" % error, args.logs)
    spawners = data.get("spawners") or data.get("tools") if isinstance(data, dict) else None
    groups = required_groups(args.require_types)
    if not spawners or not isinstance(spawners, list) or not groups:
        return unusable(report, "leeres Spawner-Inventar oder keine Pflicht-Typen: kein Beleg", args.logs)
    lines, missing = check_required(spawners, groups)
    stamp = [(label, data.get(key)) for label, key in (("Szene", "szene"), ("Szene-Hash", "szene_sha256"), ("Zeit", "zeit"))]
    reviews = []
    if not all(isinstance(value, str) and value.strip() for _, value in stamp):
        reviews.append("Inventar ohne Szene, Szene-Hash und Zeit: der Zaehlbeleg ist nicht auf eine Szene festgelegt und kann nicht als frisch gelten; Szenen-Audit neu erzeugen")
        stamp = [(label, value) for label, value in stamp if isinstance(value, str) and value.strip()]
    head = ["%s: %s" % item for item in stamp]
    return finish(report, ["Pflicht-Tool fehlt: " + name for name in missing], reviews, logs=args.logs,
                  lines=head + lines + ["host prerequisites: %d von %d Pflicht-Typen vorhanden" % (len(groups) - len(missing), len(groups))])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("inventory")
    parser.add_argument("config", nargs="?")
    parser.add_argument("--flag-types")
    parser.add_argument("--require-types")
    parser.add_argument("--name", help="eigener Berichtsname: <logs>/host_prereq_check_<Name>.txt")
    parser.add_argument("--logs")
    args = parser.parse_args(argv)
    if args.name is not None and not NAME_OK.fullmatch(args.name):
        return unusable("host_prereq_check", "Berichtsname %r ungueltig (erlaubt: Buchstaben, Ziffern, _ und -, kein Pfad)" % args.name, None)
    report = "host_prereq_check_" + args.name if args.name else "host_prereq_check"
    if args.require_types is not None:
        return require_types(args, report)
    if args.config is None:
        return unusable(report, "workspace_config_raw.json fehlt (oder --require-types angeben)", args.logs)
    flag_types = tuple(args.flag_types.split(",")) if args.flag_types else DEFAULT_FLAG_TYPES
    try:
        inventory = json.loads(Path(args.inventory).read_text(encoding="utf-8-sig"))
        config = json.loads(Path(args.config).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as error:
        return unusable(report, "Eingabe fehlt oder ist kein JSON: %s" % error, args.logs)
    if not isinstance(inventory, dict) or not inventory.get("spawners"):
        return unusable(report, "leeres Spawner-Inventar ist kein Beleg", args.logs)
    rows = evaluate(inventory, config, flag_types)
    errors = ["%d Spawner-Typ(en) extern blockiert" % len(rows)] if rows else []
    checked = gated_counts(inventory, flag_types)
    reviews = []
    content_types = {norm(s.get("type", "")) for s in inventory.get("spawners", [])}
    if content_types & {"toolboxspawner", "toolbox", "toolselectorspawner", "toolspawner"}:
        reviews.append("Toolbox/Tool Selector im Inventar: die booleschen Feature-Flags der Workspace-Konfiguration belegen weder den Werkzeug-Inhalt noch die Tool-Konfiguration; gegen die Rohkonfiguration und im Host getrennt prüfen (README #ref-tool-box-spawner, #ref-tool-selector-spawner)")
    if not checked:
        reviews.append("0 gated types checked: kein Spawner eines Flag-Typs im Inventar; Typnamen/--flag-types gegen die SDK-README pruefen")
    return finish(report, errors, reviews, logs=args.logs,
                  lines=rows + ["host prerequisites: %d extern, %d gated types checked" % (len(rows), len(checked))])


if __name__ == "__main__":
    sys.exit(main())
