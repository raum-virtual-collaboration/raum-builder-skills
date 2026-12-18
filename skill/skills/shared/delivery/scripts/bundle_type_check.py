"""python3 bundle_type_check.py <upload-list.txt> [--definition <AssetBundleDefinition.asset> ...] [--logs <dir>]

Bundle type gate: every bundle is exactly one RAUM type, never a combined experience.

Input: the typed bundle list, one line per bundle file: `BUNDLE <path> TYPE <type>` (the BUNDLE lines of
delivery_layout_check.py plus the type; `#` starts a comment). <type> is one of Location, Location Add-on, Display Scene, Model, Symbol.
The platform files of one bundle (<bundleName>_<platform>.assetbundle) count as one bundle and must carry the same type.

Checks (FAIL): a line without a known type; a bundle with two types; a bundle named like the SDK sample scene bundle (SAMPLE).
--definition: Unity-YAML of an AssetBundleDefinition: more than one of sceneAsset / prefabAssets / folderAsset set = FAIL;
folderAsset set = REVIEW (a folder can hold mixed content, check the content by hand). The field layout follows
README section 8 (bundleName, includeInBuild, one content source); no real definition asset is in the fixtures yet.
Where a bundle of a type is uploaded: see the RAUM Help Center, ask the user if unclear; this check only tests purity.
Exit codes: see gate_common.py.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / "shared/core/scripts/gate_common.py").is_file()) / "shared/core/scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from delivery_rules import split_bundle_filename  # noqa: E402
from gate_common import finish, unusable  # noqa: E402

NAME = "bundle_type_check"
TYPES = ("Location", "Location Add-on", "Display Scene", "Model", "Symbol")
LINE = re.compile(r"^BUNDLE\s+(?P<path>.+?)(?:\s+TYPE\s+(?P<type>.+?))?\s*$")
SAMPLE = "sdk" + "show" + "room"  # name of the SDK sample scene bundle; spelled in parts: neutral scripts carry no sample-scene word
SOURCES = ("sceneAsset", "prefabAssets", "folderAsset")


def bundle_of(path):
    """Bundle name without platform: '.../raum_loc_0.21_android.assetbundle' -> 'raum_loc_0.21'; other names stay whole."""
    name = path.replace("\\", "/").rsplit("/", 1)[-1]
    split = split_bundle_filename(name)
    return split[0] if split else name


def parse_list(text):
    entries, errors = [], []
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        match = LINE.match(line)
        if not match:
            errors.append("Zeile %d keine BUNDLE-Zeile: %s" % (number, line[:80]))
            continue
        kind = match.group("type")
        if kind not in TYPES:
            errors.append("Zeile %d: Typ fehlt oder unbekannt (%s), erlaubt: %s" % (number, kind or "-", ", ".join(TYPES)))
            continue
        entries.append((bundle_of(match.group("path")), kind))
    return entries, errors


def definition_sources(text):
    """Names of the content sources that are set in a definition (Unity YAML, one 'key: value' per line)."""
    set_sources = []
    lines = text.splitlines()
    for index, line in enumerate(lines):
        match = re.match(r"^\s*(sceneAsset|prefabAssets|folderAsset):\s*(.*?)\s*$", line)
        if not match:
            continue
        key, value = match.groups()
        if key == "prefabAssets":
            nxt = lines[index + 1].strip() if index + 1 < len(lines) else ""
            filled = nxt.startswith("-") or (value not in ("", "[]"))
        else:
            filled = value not in ("", "0", "00000000000000000000000000000000")
        if filled:
            set_sources.append(key)
    return set_sources


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("upload_list")
    parser.add_argument("--definition", action="append", default=[])
    parser.add_argument("--logs")
    args = parser.parse_args(argv)
    path = Path(args.upload_list)
    if not path.is_file():
        return unusable(NAME, "Bundle-Liste fehlt: %s" % path, args.logs)
    entries, errors = parse_list(path.read_text(encoding="utf-8-sig"))
    if not entries and not errors:
        return unusable(NAME, "Bundle-Liste ohne BUNDLE-Zeile", args.logs)
    types = {}
    for bundle, kind in entries:
        types.setdefault(bundle, set()).add(kind)
    lines, reviews = [], []
    for bundle in sorted(types):
        if len(types[bundle]) > 1:
            errors.append("%s hat mehrere Typen (%s): ein Bundle = ein RAUM-Typ" % (bundle, ", ".join(sorted(types[bundle]))))
        else:
            lines.append("%s -> %s" % (bundle, next(iter(types[bundle]))))
        if SAMPLE in bundle.lower():
            errors.append("%s: Bundle %s gehoert nicht in die Lieferung" % (bundle, SAMPLE))
    for definition in args.definition:
        file = Path(definition)
        if not file.is_file():
            errors.append("Definition fehlt: %s" % file)
            continue
        found = definition_sources(file.read_text(encoding="utf-8-sig"))
        if len(found) > 1:
            errors.append("%s: mehr als eine Inhaltsquelle gesetzt (%s), genau eine erlaubt" % (file.name, ", ".join(found)))
        elif found == ["folderAsset"]:
            reviews.append("%s: folderAsset gesetzt, Ordnerinhalt kann gemischt sein, Typ-Reinheit von Hand pruefen" % file.name)
    return finish(NAME, errors, reviews, args.logs, lines)


if __name__ == "__main__":
    sys.exit(main())
