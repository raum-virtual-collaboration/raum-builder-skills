"""python3 bake_params_diff.py old.lighting new.lighting [--allow-reduced "<user quote>"] [--name <Name>] [--logs <dir>]
python3 bake_params_diff.py uniform audit.json [--range 10,20] [--factor 2] [--name <Name>] [--logs <dir>]

Compare two Unity LightingSettings (.lighting) files: no bake quality below the previous version.

Keys (serialized names verified against a real .lighting asset): m_BakeResolution, m_LightmapMaxSize,
m_PVRDirectSampleCount, m_PVRSampleCount, m_PVREnvironmentSampleCount, m_PVRBounces, m_AO, m_AOMaxDistance. A lower
value is a FAIL unless --allow-reduced carries the user's quote ("Vorschau-Bake, bewusst reduziert"). Absolute
minimums do not exist (values outside the proven lookup in lookdev/content.md are noted, not rejected) and are NOT checked here. Without a previous version there is nothing to
compare: report "kein Vergleich moeglich", do not call this script. A missing file or no common key in both files
is unusable (exit 2). A key present in only one file is listed as REVIEW (exit 3), never skipped silently.

uniform (section Lightmaps in visual-quality.md) judges the lightmap texel density of a location from the JSON of an editor snippet, no Unity run here:
  {"renderers": [{"name": "Wand1", "static": true, "lightmap_texel_per_m": 14.0}, ...]}
Only static renderers count. A static renderer whose lightmap_texel_per_m is 0 (the exporter writes 0 only when the renderer has no lightmap) or not a number is FAIL;
a missing value means "not measured" and is REVIEW with a count (exit 3 at most). The range LIGHTMAP_RANGE (10 to 20
texels per m, content guide) and the uniformity LIGHTMAP_FACTOR (largest to smallest density at most factor 2) are only REVIEW outside
(guideline value); both are overridable with --range lo,hi and --factor. A missing, unparsable or empty file, no renderers
list or no static renderer: exit 2. --name gives the report its own file <logs>/bake_params_diff_<Name>.txt (also for the comparison).
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / "shared/core/scripts/gate_common.py").is_file()) / "shared/core/scripts"))
from gate_common import finish, unusable  # noqa: E402

KEYS = ("m_BakeResolution", "m_LightmapMaxSize", "m_PVRDirectSampleCount", "m_PVRSampleCount",
        "m_PVREnvironmentSampleCount", "m_PVRBounces", "m_AO", "m_AOMaxDistance")
# Lightmaps (visual-quality.md): Bestandswert 10 bis 20 Texel je m (content guide), einheitlich = hoechstens Faktor 2; Richtwert.
LIGHTMAP_RANGE = (10.0, 20.0)
LIGHTMAP_FACTOR = 2.0
NAME_OK = re.compile(r"[A-Za-z0-9][A-Za-z0-9_\-]*")
LINE = re.compile(r"^\s{2}(m_\w+):\s*(-?\d+(?:\.\d+)?)\s*$")


def read_values(text):
    values = {}
    for line in text.splitlines():
        match = LINE.match(line)
        if match and match.group(1) in KEYS:
            values[match.group(1)] = float(match.group(2))
    return values


def reductions(old, new):
    return ["%s: %g -> %g" % (k, old[k], new[k]) for k in KEYS if k in old and k in new and new[k] < old[k]]


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def uniform_main(argv):
    parser = argparse.ArgumentParser(prog="bake_params_diff.py uniform", description="Lightmaps: Lightmap-Texeldichte der statischen Renderer")
    parser.add_argument("audit")
    parser.add_argument("--range", default="%g,%g" % LIGHTMAP_RANGE, help="Bereich in Texel je m (Standard 10,20)")
    parser.add_argument("--factor", type=float, default=LIGHTMAP_FACTOR, help="groesste zu kleinster Dichte (Standard 2)")
    parser.add_argument("--name")
    parser.add_argument("--logs")
    args = parser.parse_args(argv)
    if args.name is not None and not NAME_OK.fullmatch(args.name):
        return unusable("bake_params_diff", "Berichtsname %r ungueltig (erlaubt: Buchstaben, Ziffern, _ und -, kein Pfad)" % args.name, None)
    report = "bake_params_diff_" + (args.name or "uniform")
    try:
        low, high = (float(v) for v in args.range.split(","))
    except ValueError:
        return unusable(report, "--range muss 'unten,oben' in Texel je m sein", args.logs)
    if not 0 < low <= high or args.factor < 1:
        return unusable(report, "--range braucht 0 < unten <= oben, --factor mindestens 1", args.logs)
    try:
        data = json.loads(Path(args.audit).read_text(encoding="utf-8-sig"))
    except (ValueError, OSError) as exc:
        return unusable(report, "Audit fehlt oder ist nicht lesbar: %s" % exc, args.logs)
    renderers = data.get("renderers") if isinstance(data, dict) else None
    if not isinstance(renderers, list) or not renderers:
        return unusable(report, 'Feld "renderers" fehlt oder ist leer (Schema: scene-audit-schema.md)', args.logs)
    for index, renderer in enumerate(renderers):
        if not isinstance(renderer, dict) or not isinstance(renderer.get("name"), str) or not isinstance(renderer.get("static"), bool):
            return unusable(report, "renderers[%d] braucht name und static (true/false)" % index, args.logs)
    statics = [r for r in renderers if r["static"]]
    if not statics:
        return unusable(report, "kein statischer Renderer im Audit: Lightmaps nicht pruefbar", args.logs)
    errors, reviews, lines = [], [], ["Statische Renderer: %d von %d" % (len(statics), len(renderers))]
    dens, unmeasured = [], []
    for renderer in statics:
        value = renderer.get("lightmap_texel_per_m")
        if value is None:
            unmeasured.append(renderer["name"])  # the exporter wrote nothing: not measured, not "no lightmap"
            continue
        if not (is_number(value) and value > 0):
            errors.append("Renderer %s: statisch ohne Lightmap (lightmap_texel_per_m ist 0 oder keine Zahl)" % renderer["name"])
            continue
        dens.append(value)
        if not low <= value <= high:
            reviews.append("Renderer %s: %g Texel/m ausserhalb des Bereichs %g bis %g (Bestandswert, Richtwert)" % (renderer["name"], value, low, high))
    if unmeasured:
        reviews.append("%d statische Renderer ohne Messwert lightmap_texel_per_m (nicht gemessen, kein Beleg fuer fehlende Lightmap; z. B. %s)" % (
            len(unmeasured), ", ".join(unmeasured[:3])))
    if dens:
        factor = max(dens) / min(dens)
        lines.append("Lightmap-Dichte: kleinste %g Texel/m, groesste %g Texel/m, Faktor %g (erlaubt hoechstens %g)" % (min(dens), max(dens), round(factor, 3), args.factor))
        if factor > args.factor + 1e-9:
            reviews.append("Dichtesprung: groesste zu kleinste Dichte Faktor %g ueber %g (einheitliche Texelgroesse, Richtwert)" % (round(factor, 3), args.factor))
    return finish(report, errors, reviews, logs=args.logs, lines=lines)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "uniform":
        return uniform_main(argv[1:])
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("old")
    parser.add_argument("new")
    parser.add_argument("--allow-reduced")
    parser.add_argument("--name", help="eigener Berichtsname: <logs>/bake_params_diff_<Name>.txt")
    parser.add_argument("--logs")
    args = parser.parse_args(argv)
    if args.name is not None and not NAME_OK.fullmatch(args.name):
        return unusable("bake_params_diff", "Berichtsname %r ungueltig (erlaubt: Buchstaben, Ziffern, _ und -, kein Pfad)" % args.name, None)
    report = "bake_params_diff_" + args.name if args.name else "bake_params_diff"
    for name in (args.old, args.new):
        if not Path(name).is_file():
            return unusable(report, "Datei fehlt: " + name, args.logs)
    old = read_values(Path(args.old).read_text(encoding="utf-8-sig"))
    new = read_values(Path(args.new).read_text(encoding="utf-8-sig"))
    if not set(old) & set(new):
        return unusable(report, "kein gemeinsamer Bake-Schluessel (kein .lighting-Text-Asset?)", args.logs)
    lower = reductions(old, new)
    lines = ["NIEDRIGER: " + row for row in lower]
    if lower and (args.allow_reduced or "").strip():
        lines.append("erlaubt mit Nutzer-Zitat: " + args.allow_reduced)
        lower = []
    reviews = ["nur in alt: " + k + " (nicht verglichen)" for k in KEYS if k in old and k not in new]
    reviews += ["nur in neu: " + k + " (nicht verglichen)" for k in KEYS if k in new and k not in old]
    errors = ["Bake-Qualitaet unter der Vorversion"] if lower else []
    return finish(report, errors, reviews, logs=args.logs, lines=lines)


if __name__ == "__main__":
    sys.exit(main())
