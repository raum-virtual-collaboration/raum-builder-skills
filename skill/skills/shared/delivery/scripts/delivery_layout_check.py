"""python3 delivery_layout_check.py Upload/<Loc>/<V> --bundle-name B [--platforms a,b] [--plan --build-dir D] [--flatten-from D] [--logs <dir>]

Delivery layout and naming check, before AND after the build.

  # before the build: plan target folder and names
  python3 delivery_layout_check.py Upload/<Loc>/<V> --plan --bundle-name raum_loc_0.21 --build-dir Upload/<Loc>/_build_<V> [--platforms android,standaloneosx]
  # 8a after the build: move pipeline output flat into the version folder, write README.md (path, bytes, SHA-256), check
# 8b later runs: same call WITHOUT --flatten-from (the build folder is gone after the flatten)
  python3 delivery_layout_check.py Upload/<Loc>/<V> --bundle-name raum_loc_0.21 [--platforms ...] [--flatten-from Upload/<Loc>/_build_<V>] [--logs <dir>]

Rules (version V = leading version token of the version folder name: <V> or <V> - sdk, see delivery_rules.folder_version): all bundles lie flat in <V>/ (no platform sub-folders), named
<bundleName>_<platform>.assetbundle (rules: delivery_rules.py), bundleName carries V; one .manifest per bundle;
README.md lists the SHA-256 of every bundle (written by the script after a successful --flatten-from); the only sub-folder is Logs/; nothing else lies in <V>/; the folder
is outside Assets/ and AssetBundles/. The platform list comes from RAUM_MODE.md ("Plattformen:") via --platforms;
without it the result is REVIEW, never a hard-coded list (Android and Windows are required, all platforms are recommended; a WIP or MVP needs one). The BUNDLE lines (absolute paths)
are the upload list: the user uploads manually. Exit codes: see gate_common.py.
"""
import argparse
import hashlib
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / "shared/core/scripts/gate_common.py").is_file()) / "shared/core/scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from delivery_rules import BUNDLE_BASE, PLATFORM, bundle_filename, folder_version, has_version, split_bundle_filename  # noqa: E402
from gate_common import finish, unusable  # noqa: E402

LOGS = "Logs"
UNITY_DIRS = {"Assets", "AssetBundles"}


def belongs_to_a_bundle(path):
    """A *.assetbundle, or a .manifest of a bundle (<bundle>.assetbundle.manifest or <bundle>.manifest next to <bundle>.assetbundle)."""
    if path.suffix == ".assetbundle":
        return True
    return path.suffix == ".manifest" and (path.name.endswith(".assetbundle.manifest") or path.with_suffix(".assetbundle").exists())


def flatten_conflicts(build_dir, version_dir):
    """Refuse overlapping folders (they would delete the delivery) -> list of reasons, empty if safe."""
    build, version = build_dir.resolve(), version_dir.resolve()
    if build == version:
        return ["flatten: Build-Ordner ist der Versionsordner"]
    if build in version.parents:
        return ["flatten: Versionsordner liegt innerhalb des Build-Ordners"]
    if version in build.parents:
        return ["flatten: Build-Ordner liegt innerhalb des Versionsordners"]
    return []


def flatten(build_dir, version_dir):
    """Move the bundles and their manifests from build_dir (any depth) into version_dir, everything else
    (for example the root manifest) to Logs/_build_rest/, then remove the emptied directories of build_dir.
    All targets are checked for collisions first: on any collision nothing is moved."""
    errors = flatten_conflicts(build_dir, version_dir)
    if errors:
        return errors
    moves, seen = [], {}
    for path in sorted(p for p in build_dir.rglob("*") if p.is_file()):
        if belongs_to_a_bundle(path):
            target = version_dir / path.name
        else:
            target = version_dir / LOGS / "_build_rest" / path.relative_to(build_dir)
        if target.exists() or target in seen:
            errors.append("flatten: Namenskonflikt %s (Ziel %s)" % (path, target))
        seen[target] = path
        moves.append((path, target))
    if errors:
        return errors
    for path, target in moves:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(path), str(target))
    for folder in sorted((p for p in build_dir.rglob("*") if p.is_dir()), key=lambda p: len(p.parts), reverse=True):
        try:
            folder.rmdir()
        except OSError:
            pass
    try:
        build_dir.rmdir()
    except OSError:
        pass
    return errors


def write_readme(version_dir):
    """README.md in the version folder: path, bytes and SHA-256 of every bundle (rule 'README.md lists the SHA-256')."""
    rows = []
    for bundle in sorted(p for p in version_dir.iterdir() if p.is_file() and p.suffix == ".assetbundle"):
        data = bundle.read_bytes()
        rows.append("- %s\n  - Pfad: %s\n  - %d Bytes\n  - SHA-256: %s" % (bundle.name, bundle.resolve(), len(data), hashlib.sha256(data).hexdigest()))
    if rows:
        (version_dir / "README.md").write_text("# Lieferung %s\n\n%s\n" % (version_dir.name, "\n".join(rows)), encoding="utf-8")


def common_errors(version_dir, bundle_name):
    errors = []
    if {"Assets", "AssetBundles"} & set(version_dir.resolve().parts):
        errors.append("Lieferordner liegt innerhalb Assets/ oder AssetBundles/ (muss ausserhalb des Unity-Projekts liegen)")
    if not BUNDLE_BASE.match(bundle_name):
        errors.append("bundleName %s entspricht nicht [a-z0-9][a-z0-9_.]*" % bundle_name)
    elif folder_version(version_dir.name) is None:
        errors.append("Versionsordner %s heisst weder <V> noch <V> - <Kuerzel> (Version zuerst, zum Beispiel 0.21 oder 0.21 - sdk)" % version_dir.name)
    elif not has_version(bundle_name, folder_version(version_dir.name)):
        errors.append("bundleName %s traegt nicht die Version %s (0.21, 021 oder 0_21 am Ende)" % (bundle_name, folder_version(version_dir.name)))
    return errors


def plan(version_dir, bundle_name, build_dir, platforms):
    errors, lines = common_errors(version_dir, bundle_name), []
    if version_dir.is_dir() and any(e.name != LOGS or not e.is_dir() for e in version_dir.iterdir()):
        errors.append("Versionsordner ist nicht leer (ausser Logs/): Version bereits geliefert?")
    if build_dir is not None:
        resolved, target = build_dir.resolve(), version_dir.resolve()
        if resolved == target or target in resolved.parents:
            errors.append("Build-Zielordner liegt in der Lieferung: ausserhalb waehlen, z. B. Upload/<Loc>/_build_<V>")
        if UNITY_DIRS & set(resolved.parts):
            errors.append("Build-Zielordner liegt innerhalb Assets/ oder AssetBundles/")
        lines.append("Build-Zielordner: " + str(resolved))
    for platform in platforms or []:
        if not PLATFORM.match(platform):
            errors.append("Plattform-Token %r entspricht nicht [a-z0-9]+" % platform)
        else:
            lines.append("geplant: " + str(version_dir.resolve() / bundle_filename(bundle_name, platform)))
    return errors, lines


def check(version_dir, bundle_name, platforms=None):
    errors, bundles = common_errors(version_dir, bundle_name), []
    if not version_dir.is_dir():
        return errors + ["Versionsordner fehlt: " + str(version_dir)], bundles
    for entry in sorted(version_dir.iterdir()):
        if entry.is_dir() and entry.name != LOGS:
            errors.append("Unterordner %s/ (nur Logs/ ist erlaubt; Plattform steht im Dateinamen)" % entry.name)
        elif entry.is_file() and entry.suffix not in (".assetbundle", ".manifest") and entry.name not in ("README.md", ".DS_Store"):
            errors.append("Datei %s gehoert nach Logs/ (oben liegen nur Bundles, Manifeste und README.md)" % entry.name)
    bundles = sorted(p for p in version_dir.iterdir() if p.is_file() and p.suffix == ".assetbundle")
    if not bundles:
        errors.append("kein *.assetbundle direkt im Versionsordner")
    found = set()
    for manifest in sorted(p for p in version_dir.iterdir() if p.is_file() and p.suffix == ".manifest"):
        stem = manifest.name[:-len(".manifest")]
        if not stem.endswith(".assetbundle"):
            stem += ".assetbundle"
        if not (version_dir / stem).is_file():
            errors.append("Manifest %s ohne Bundle %s" % (manifest.name, stem))
    for bundle in bundles:
        parts = split_bundle_filename(bundle.name)
        if parts is None or parts[0] != bundle_name:
            errors.append("Name %s entspricht nicht %s_<platform>.assetbundle" % (bundle.name, bundle_name))
        else:
            found.add(parts[1])
        if not ((version_dir / (bundle.name + ".manifest")).exists() or bundle.with_suffix(".manifest").exists()):
            errors.append("Manifest fehlt zu " + bundle.name)
    if platforms is not None and found != set(platforms):
        errors.append("Plattformen %s != verlangt %s" % (sorted(found), sorted(platforms)))
    readme = version_dir / "README.md"
    if not readme.is_file():
        errors.append("README.md fehlt (Pfade, Bytes, SHA-256 je Bundle)")
    else:
        text = readme.read_text(encoding="utf-8-sig")
        for bundle in bundles:
            digest = hashlib.sha256(bundle.read_bytes()).hexdigest()
            if digest not in text:
                errors.append("README.md nennt SHA-256 von %s nicht (%s)" % (bundle.name, digest))
    return errors, bundles


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("version_dir")
    parser.add_argument("--bundle-name", required=True)
    parser.add_argument("--platforms")
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--build-dir")
    parser.add_argument("--flatten-from")
    parser.add_argument("--logs")
    args = parser.parse_args(argv)
    version_dir = Path(args.version_dir)
    platforms = [p for p in args.platforms.split(",") if p] if args.platforms else None
    reviews = [] if platforms else ["Plattformliste offen: 'Plattformen:' aus RAUM_MODE.md uebergeben, sonst nur Muster-Pruefung"]
    if args.plan:
        errors, lines = plan(version_dir, args.bundle_name, Path(args.build_dir) if args.build_dir else None, platforms)
        return finish("delivery_layout_plan", errors, reviews, args.logs, lines)
    errors = []
    if args.flatten_from:
        build_dir = Path(args.flatten_from)
        if not build_dir.is_dir():
            return unusable("delivery_layout_check", "Build-Ordner fehlt: " + args.flatten_from, args.logs)
        errors += common_errors(version_dir, args.bundle_name)
        overlap = flatten_conflicts(build_dir, version_dir)
        if overlap:
            return unusable("delivery_layout_check", "; ".join(overlap) + " (nichts verschoben, nichts geloescht)", args.logs)
        if not errors:  # no state change before validation
            version_dir.mkdir(parents=True, exist_ok=True)
            errors += flatten(build_dir, version_dir)
            if not errors:
                write_readme(version_dir)
    elif not version_dir.is_dir():
        return unusable("delivery_layout_check", "Versionsordner fehlt: " + str(version_dir), args.logs)
    if not errors and not any(e.name not in (LOGS, "README.md", ".DS_Store") for e in version_dir.iterdir()):
        return unusable("delivery_layout_check", "Versionsordner leer oder ohne *.assetbundle (0 Elemente geprueft): " + str(version_dir), args.logs)
    more, bundles = check(version_dir, args.bundle_name, platforms)
    lines = ["BUNDLE " + str(b.resolve()) for b in bundles]
    return finish("delivery_layout_check", errors + more, reviews, args.logs, lines)


if __name__ == "__main__":
    sys.exit(main())
