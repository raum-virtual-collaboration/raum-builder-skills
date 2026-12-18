"""python3 version_gate.py --version V (--scene P | --prefab P) --definition N --bundle-name B --upload D [--logs <dir>] [--public]

Version gate before every build: freeze the final version and verify consistent naming before building platform bundles.

  python3 version_gate.py --version 0.21 --scene Assets/<Project>/0.21/Loc.unity \
      --definition AssetBundle-Loc-0.21 --bundle-name raum_loc_0.21 --upload Upload/Loc/0.21 [--logs <dir>]

The scene folder, the bundle definition, bundleName and the delivery folder (name: <V> or <V> - sdk, leading token) must carry the same version V, and V
must never have been delivered: the delivery folder is missing, empty or contains only Logs/ (and nothing else).
bundleName rules (spelling of V, dot allowed): delivery_rules.py. Prints the four names; exit 1 on any violation.

The gate needs no other file than delivery_rules.py and gate_common.py, so it runs unchanged in the public package. --public states that
explicitly: version check only, no build lock. Where an optional build lock module is present, --mode/--checklist add it;
combined with --public they are refused with exit 2, never ignored.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / "shared/core/scripts/gate_common.py").is_file()) / "shared/core/scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from delivery_rules import BUNDLE_BASE, folder_version, has_version  # noqa: E402
from gate_common import finish, unusable  # noqa: E402

try:
    import version_lock  # noqa: E402  (optional build lock; absent in the public package)
except ImportError:
    version_lock = None

VERSION_SEGMENT = re.compile(r"/(\d+(?:\.\d+)+)/")
VERSION_SUFFIX = re.compile(r"[-_](\d+(?:\.\d+)+)$")


def check(version, scene, definition, bundle_name, upload):
    errors = []
    norm_scene = scene.replace("\\", "/")
    scene_versions = VERSION_SEGMENT.findall(norm_scene)
    if scene_versions:
        if "/%s/" % version not in norm_scene:
            errors.append("Szene %s liegt nicht in einem Ordner /%s/" % (scene, version))
        if not (definition.endswith("-" + version) or has_version(definition, version)):
            errors.append("Definition %s endet nicht auf -%s" % (definition, version))
    else:
        stem_ver = VERSION_SUFFIX.search(Path(norm_scene).stem)
        if stem_ver and stem_ver.group(1) != version:
            errors.append("Szene %s traegt Version %s statt %s" % (scene, stem_ver.group(1), version))
        def_ver = VERSION_SUFFIX.search(definition)
        if def_ver and def_ver.group(1) != version:
            errors.append("Definition %s endet nicht auf -%s" % (definition, version))
    if not BUNDLE_BASE.match(bundle_name) or not has_version(bundle_name, version):
        errors.append("bundleName %s ist ungueltig oder traegt nicht die Version %s (0.21, 021 oder 0_21 am Ende)" % (bundle_name, version))
    upload_path = Path(upload)
    if folder_version(upload_path.name) != version:
        errors.append("Lieferordner %s heisst nicht %s (erlaubt: %s oder %s - <Kuerzel>)" % (upload, version, version, version))
    if upload_path.is_dir() and any(e.name != "Logs" or not e.is_dir() for e in upload_path.iterdir()):
        errors.append("Version %s wurde bereits geliefert (%s enthaelt mehr als Logs/): neue Version anlegen" % (version, upload))
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for flag in ("version", "definition", "bundle-name", "upload"):
        parser.add_argument("--" + flag, required=True)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--scene", metavar="PATH", help="scene path (Welt)")
    target.add_argument("--prefab", metavar="PATH", help="prefab path (Objekt, alias for --scene)")
    parser.add_argument("--logs")
    parser.add_argument("--public", action="store_true", help="version check only, no build lock")
    if version_lock:
        version_lock.add_arguments(parser)
    args = parser.parse_args(argv)
    asset = args.scene or args.prefab
    asset_label = "Prefab" if args.prefab else "Szene"
    if Path(args.upload).exists() and not Path(args.upload).is_dir():
        return unusable("version_gate", "Lieferordner ist eine Datei: " + args.upload, args.logs)
    use_lock = bool(version_lock and (args.mode or args.checklist))
    if args.public and use_lock:
        return unusable("version_gate", "Build-Sperre (--mode/--checklist) und --public schliessen sich aus: nur die Versionspruefung laeuft", args.logs)
    lock_lines, lock_errors, lock_code = [], [], 0
    if use_lock:
        try:
            checklist, project = version_lock.lock_target(args.mode, args.checklist, args.projekt)
        except ValueError as exc:
            return unusable("version_gate", "Build gesperrt: " + str(exc), args.logs)
        lock_code, lock_lines, lock_errors = version_lock.build_lock(checklist, project, args.logs)
    errors = lock_errors + check(args.version, asset, args.definition, args.bundle_name, args.upload)
    line = "%s: %s | Definition: %s | bundleName: %s | Lieferordner: %s | V=%s" % (
        asset_label, asset, args.definition, args.bundle_name, args.upload, args.version)
    code = finish("version_gate", errors, logs=args.logs, lines=lock_lines + [line])
    if code == 0 and use_lock:
        version_lock.record_build(project, args.version)
    return 2 if code and lock_code == 2 else code


if __name__ == "__main__":
    sys.exit(main())
