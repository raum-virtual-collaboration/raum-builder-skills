"""python3 mesh_qa.py compare old.json new.json [--allow sliverTriangles,smoothEdgesOver35deg] [--check metrics|content|budget ...] [--name <Name>] [--logs <dir>]
python3 mesh_qa.py source <Quelldatei> --sha256 <Hash vor der Arbeit> [--result <optimiertes Modell>] [--name <Name>] [--logs <dir>]
python3 mesh_qa.py asset asset.json [--tris-max N] [--name <Name>] [--logs <dir>]
python3 mesh_qa.py scene audit.json [--require reflection_probes,light_probes,audio_zones,speakers] [--scene-file <Szene>]
                                    [--check counts|rooms|room-names|room-doors|room-breakout|room-speakers|room-tools|budget|pbr|realscale|texel|static|prefab|uv1|sources ...] [--batching static|resident-drawer] [--name <Name>] [--logs <dir>]

Mesh QA numbers before/after a geometry change (modelling.md, Mesh-QA jenseits Nullflaechen).

  blender --background model.blend --python mesh_qa.py -- measure out.json     # needs bpy/bmesh (not tested here)

Metrics (none may rise against the previous version without a ledger line "bewusst"): sliverTriangles (longest
edge^2 / (2 * area) > 1000), smoothEdgesOver35deg, edgesUnder0_1mm, openEdges, nonManifold, triangles. compare exits 1
if a metric rose and is not listed in --allow; a missing, unparsable or empty metrics file is unusable (exit 2), as is a pair without a common metric.
Without a previous version there is no comparison: record the baseline with `measure` and report "kein Vergleich
moeglich". A clean mesh audit is still only PROXY for visual quality (modelling.md section 4). The triangle
budget is an open decision.

asset (C4, absolute check of ONE created or generated asset, no previous version needed; Blender, Maya or e.g. Meshy via Blender import):
  blender --background asset.blend --python mesh_qa.py -- measure-asset asset.json [blender|maya|generated] [tool]   # ungetestet, kein Host-Lauf
reads {"asset", "source" blender|maya|generated, "tool" optional, "objects": [{"name", "triangles", "flippedFaces", "overlappingFaces",
"nonManifold", "openEdges", "closed"}]} (snippets and Maya variant: reference/model-qa-snippets.md). FAIL: flippedFaces > 0 (names object and count), overlappingFaces > 0
(coplanar faces on top of each other = Z-Fighting), total triangles over --tris-max (the required value). Without --tris-max only the count
and a REVIEW line pointing to the budget (the order's budget), never FAIL. nonManifold or openEdges > 0 = REVIEW (can be intended, e.g. an open plane).
Missing keys, no objects, unreadable file or --tris-max < 1: exit 2. Report <logs>/mesh_qa_asset.txt (or --name).

compare --check selects the parts (default metrics, as before). content : old.json and new.json carry
"content": {"objects": [...], "materials": [...], "textures": [...]} (names, from an editor snippet); content of the source that is missing in
the result = FAIL, content the source does not have = REVIEW (1:1 allows only optimising). budget : "triangles" of new.json against
the order's budget, only REVIEW. A missing or empty content section for content, or no "triangles" for budget: unusable (exit 2).
source : sha256 of the source file now against --sha256 recorded before the work; a different hash = FAIL, --result equal to the
source = FAIL (the optimised model is its own file). Missing file or hash that is no SHA-256: exit 2.

scene evaluates a scene audit (JSON of an editor snippet, fields: reference/scene-audit-schema.md; no Unity run here). The
report starts with the lines "Szene:", "Szene-Hash:", "Zeit:" (count evidence is only valid with them, a gate recomputes the
hash) and prints one line "Zaehlbeleg <Name>: <n>" per count. FAIL: a required count is 0 (--require, default Reflection
Probes, Light Probes, Audio Zonen, Speaker; --require="" requires none) or a room lacks name, door, breakout room or speaker, or
--scene-file does not match "szene_sha256" (audit is stale). The budget (triangles, draw calls, memory against the order's budget) is only
REVIEW with its source, never FAIL. An empty, incomplete or unreadable audit is unusable (exit 2).

--check selects the parts that are measured (repeatable or comma separated; default: all, as before). Every criterion is
measured only by its own part, so an over-budget scene still gets a green count row and a REVIEW budget row:
  counts       the required counts (--require); a count at 0 is FAIL
  rooms        = room-names, room-doors, room-breakout, room-speakers (FAIL for the missing part of a room)
  room-tools   a room without tools is REVIEW (the fitness of the distribution is a user decision)
  budget      triangles, draw calls, memory against the order's budget: only REVIEW with its source, never FAIL
The stamp lines, the "Zaehlbeleg" lines and the --scene-file hash check (stale audit = FAIL) belong to every run.
Model parts (only with --check, never in the default run; input: materials[] and renderers[] of the audit, scene-audit-schema.md):
  pbr          complete PBR set per material (Base Color, Metallic-Smoothness, Occlusion, Emission if emissive) = FAIL if a map is
               missing; no Normal Map = REVIEW
  realscale    measured UV0 tile against the declared tile size of the material (materials[].tile_size_origin "declared");
               deviation over REALSCALE_TOLERANCE (10 %, --realscale-tolerance) = FAIL. A tile size derived from the material's own
               rows (origin "derived" or no origin) is no real size: the textured material is FAIL once, Maß nicht verifiziert, with
               its row count (no percentage against the median); a spread of the rows above the tolerance is one REVIEW line. Rows
               without any texture are out of scope (one count line), rows with textures but no known base map are REVIEW per material
  texel        texture pixels per m against the minimum of the class (head distance A-E, formula from the Quest 3 panel and
               --render-scale, no literal table; texel_minimum()); below the minimum = FAIL, class unknown = REVIEW, no upper limit
  static       static renderers against the batching path (--batching static|resident-drawer, mandatory; without it exit 2): path A
               needs the flag Batching Static (missing = FAIL), path B does not count a missing flag; a material no other static renderer
               shares = REVIEW
  prefab       Heuristic: the same mesh with the same material several times without a prefab link = REVIEW, never FAIL
  uv1          per mesh (meshes[]) exactly two UV channels and a UV1 without overlap = FAIL otherwise; the margin has no number in the
               rule text: the smallest margin is REVIEW
  sources      every material names the source of its research (quelle) = FAIL if not; exactness is a human judgement
A model part whose input is missing or empty in the audit is unusable (exit 2).
--name gives the report its own file: <logs>/mesh_qa_<Name>.txt, header "# mesh_qa_<Name> <date>" (a gate matches the header to
the script by the prefix "mesh_qa"). Without --name the file is mesh_qa.txt for all parts and mesh_qa_<part>-<part> for a subset, so
runs with different parts never overwrite each other; runs that differ only in --require need a --name.
"""
import argparse
import datetime
import hashlib
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / "shared/core/scripts/gate_common.py").is_file()) / "shared/core/scripts"))
from gate_common import finish, unusable  # noqa: E402

METRICS = ("sliverTriangles", "smoothEdgesOver35deg", "edgesUnder0_1mm", "openEdges", "nonManifold", "triangles")


def compare(old, new, allowed=()):
    return ["%s: %s -> %s" % (m, old.get(m, 0), new.get(m, 0))
            for m in METRICS if new.get(m, 0) > old.get(m, 0) and m not in allowed]


SCENE_SCHEMA = "raum-scene-audit/1"
ROOM_CHECKS = ("room-names", "room-doors", "room-breakout", "room-speakers")
SCENE_CHECKS = ("counts",) + ROOM_CHECKS + ("room-tools", "budget")
# Modell-Pruefungen (visual-quality.md): only run with --check, never part of the default run, so old audits stay green.
MODEL_CHECKS = ("pbr", "realscale", "texel", "static", "prefab", "uv1", "sources")
ALL_CHECKS = SCENE_CHECKS + MODEL_CHECKS
CHECK_ALIASES = {"rooms": ROOM_CHECKS}
NAME_OK = re.compile(r"[A-Za-z0-9][A-Za-z0-9_\-]*")
COUNT_KEYS = ("skybox", "ocean", "reflection_probes", "light_probes", "audio_zones", "speakers", "interactions",
              "event_targets_without_target")
DEFAULT_REQUIRED = ("reflection_probes", "light_probes", "audio_zones", "speakers")
# Budget aus dem Auftrag: Ziel vor der Klammer, Ablehnungsgrenze in der Klammer; only REVIEW, never FAIL.
BUDGETS = (("triangles", "Dreiecke", 75000, 1000000, ""), ("draw_calls", "Draw Calls", 100, 1500, ""),
           ("memory_mb", "Speicher", 250, 750, " MB"))


# (visual-quality.md): allowed deviation of the measured UV0 tile from the declared tile size; Annahme, noch zu bestaetigen.
REALSCALE_TOLERANCE = 0.10
# Quest 3 panel 25 pixels per degree at 2064 px per eye (horizontal); default render resolution 1680 px per eye at render scale 1.0
# (manufacturer specifications, sources in visual-quality.md). The project value of the render scale replaces RENDER_SCALE.
PANEL_PIXELS_PER_DEGREE = 25
PANEL_PIXELS_PER_EYE = 2064
RENDER_PIXELS_PER_EYE = 1680
RENDER_SCALE = 1.0
TEXEL_PX_PER_PIXEL = 2  # minimum: one texel covers at most 2 screen pixels
# class -> smallest head distance in m (table in visual-quality.md); a distance between two classes takes the stricter (nearer) class
TEXEL_CLASSES = (("A", 0.5), ("B", 1.0), ("C", 2.0), ("D", 4.0), ("E", 10.0))
PBR_MAPS = (("albedo", "Base Color"), ("metallic_smoothness", "Metallic-Smoothness"), ("occlusion", "Occlusion"), ("normal", "Normal"),
            ("emission", "Emission"))


def pixels_per_degree(render_scale=RENDER_SCALE):
    """Effective pixels per degree of the headset at the given render scale."""
    return PANEL_PIXELS_PER_DEGREE * RENDER_PIXELS_PER_EYE * render_scale / PANEL_PIXELS_PER_EYE


def texel_exact(distance_m, render_scale=RENDER_SCALE):
    """Texels per m for "1 texel = 1 screen pixel" at the head distance (pixels per degree * degrees per radian / distance)."""
    return pixels_per_degree(render_scale) * (180 / math.pi) / distance_m


def power_of_two(value):
    """The power of two nearest to value (on the log scale)."""
    return 2 ** int(round(math.log2(value)))


def texel_target(distance_m, render_scale=RENDER_SCALE):
    return power_of_two(texel_exact(distance_m, render_scale))


def texel_minimum(distance_m, render_scale=RENDER_SCALE):
    return power_of_two(texel_exact(distance_m, render_scale) / TEXEL_PX_PER_PIXEL)


def class_for_distance(distance_m):
    chosen = TEXEL_CLASSES[0][0]
    for name, nearest in TEXEL_CLASSES:
        if distance_m >= nearest:
            chosen = name
    return chosen


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0


BATCHING_PATHS = ("static", "resident-drawer")  # path A (Static Batching) or path B (GPU Resident Drawer); the project decides
DEFAULT_OPTIONS = {"tolerance": REALSCALE_TOLERANCE, "render_scale": RENDER_SCALE, "batching": None}


def parse_time(value):
    try:
        datetime.datetime.fromisoformat(re.sub(r"Z$", "+00:00", value))
        return True
    except (TypeError, ValueError):
        return False


def audit_problem(audit):
    """None if the audit has the fields of scene-audit-schema.md, else the reason it is unusable."""
    if audit.get("schema") != SCENE_SCHEMA:
        return 'Feld "schema" fehlt oder ist nicht "%s"' % SCENE_SCHEMA
    if not isinstance(audit.get("szene"), str) or not audit["szene"].strip():
        return 'Feld "szene" fehlt oder ist leer'
    if not isinstance(audit.get("szene_sha256"), str) or not re.fullmatch(r"[0-9a-fA-F]{64}", audit["szene_sha256"]):
        return 'Feld "szene_sha256" fehlt oder ist kein SHA-256 (64 Hex-Zeichen)'
    if not parse_time(audit.get("zeit")):
        return 'Feld "zeit" fehlt oder ist kein ISO-8601-Zeitstempel'
    counts = audit.get("counts")
    if not isinstance(counts, dict):
        return 'Feld "counts" fehlt'
    for key in COUNT_KEYS:
        if not is_number(counts.get(key)):
            return 'counts.%s fehlt oder ist keine Zahl >= 0' % key
    for key in ("rooms", "tools"):
        if not isinstance(audit.get(key), list):
            return 'Feld "%s" fehlt oder ist keine Liste' % key
    render = audit.get("render")
    if not isinstance(render, dict) or not is_number(render.get("triangles")) or render["triangles"] < 1:
        return "render.triangles fehlt oder ist < 1 (leere Szene ist kein Beleg)"
    return None


def parse_checks(values):
    """--check values (comma separated, repeatable, aliases like "rooms") -> tuple of parts in SCENE_CHECKS order; ValueError for an unknown part."""
    wanted, unknown = set(), []
    for value in values or []:
        for part in (v.strip() for v in value.split(",") if v.strip()):
            if part in CHECK_ALIASES:
                wanted.update(CHECK_ALIASES[part])
            elif part in ALL_CHECKS:
                wanted.add(part)
            else:
                unknown.append(part)
    if unknown:
        raise ValueError("unbekannte Pruefteile: %s (erlaubt: %s, rooms)" % (", ".join(unknown), ", ".join(ALL_CHECKS)))
    return tuple(c for c in ALL_CHECKS if c in wanted) if wanted else SCENE_CHECKS


class InputProblem(Exception):
    """The audit lacks the input a model check needs: the run is unusable (exit 2)."""


def has_map(maps, key):
    value = maps.get(key)
    return value is True or (isinstance(value, str) and bool(value.strip()))


def entries(audit, key, check):
    """The list audit[key] of objects with a name; InputProblem if it is missing, empty or malformed."""
    items = audit.get(key)
    if not isinstance(items, list) or not items:
        raise InputProblem('Feld "%s" fehlt oder ist leer (Eingabe der Pruefung %s, Schema: scene-audit-schema.md)' % (key, check))
    for index, item in enumerate(items):
        if not isinstance(item, dict) or not isinstance(item.get("name"), str) or not item["name"].strip():
            raise InputProblem("%s[%d] ist kein Objekt mit name" % (key, index))
    return items


def positive(item, key, where, check):
    value = item.get(key)
    if not (is_number(value) and value > 0):
        raise InputProblem("%s.%s fehlt oder ist keine Zahl > 0 (Eingabe der Pruefung %s)" % (where, key, check))
    return value


TEXTURE_STATES = ("textured", "none", "unknown_base")  # renderers[].texture_state: base map found / material without any texture / textures but no _BaseMap or _MainTex


def measurable_rows(audit, check, keys):
    """Splits the renderers of the audit for a check that needs the positive numbers `keys` (uv_tile_m, texture_px).
    Returns (rows, notex, reviews): rows = [(index, renderer, [values])] that carry every key; notex = number of rows
    without any texture (texture_state "none": out of scope, listed as a count, even if the row carries a value); reviews = one line per material whose rows
    lack a value although the material has textures (texture_state "unknown_base", also if the row carries a value: the base map is unknown, so the value is not trusted) or the audit does not say why (old audit
    without texture_state: the script does not guess). InputProblem (exit 2) only if no row at all is measurable."""
    renderers = entries(audit, "renderers", check)
    names = {m["name"] for m in audit["materials"]} if isinstance(audit.get("materials"), list) else set()
    rows, notex, open_by_material, first_problem = [], 0, {}, None
    for index, renderer in enumerate(renderers):
        where = "renderers[%d]" % index
        values = [renderer.get(key) for key in keys]
        state = renderer.get("texture_state")
        if state == "none":  # a flat-colour material is out of scope for every measurement, even if the exporter wrote a UV value for it
            notex += 1
            continue
        if state != "unknown_base" and all(is_number(v) and v > 0 for v in values):
            name = renderer.get("material")
            if not isinstance(name, str) or name not in names:
                raise InputProblem("%s.material %r steht nicht in materials" % (where, name))
            rows.append((index, renderer, values))
            continue
        missing = [k for k, v in zip(keys, values) if not (is_number(v) and v > 0)]
        if first_problem is None and missing:
            first_problem = "%s.%s fehlt oder ist keine Zahl > 0 (Eingabe der Pruefung %s)" % (where, missing[0], check)
        reason = ("Material hat Texturen, aber keine erkannte Basis-Map (nicht _BaseMap/_MainTex)" if state == "unknown_base"
                  else "Messwert fehlt (%s), Audit ohne texture_state: ohne Textur oder unbekannte Basis-Map nicht unterscheidbar" % ", ".join(missing))
        open_by_material.setdefault((renderer.get("material") if isinstance(renderer.get("material"), str) else "?", reason), []).append(renderer["name"])
    if not rows:
        raise InputProblem("keine Zeile messbar (%d Renderer, %d ohne Textur): %s" % (len(renderers), notex, first_problem or "keine Messwerte"))
    reviews = ["Material %s: %d Zeilen nicht geprueft, %s" % (material, len(names_), reason) for (material, reason), names_ in sorted(open_by_material.items())]
    return rows, notex, reviews


def check_pbr(audit, options):
    """every material carries a complete PBR set (Base Color, Metallic-Smoothness, Occlusion or AO baked into the albedo,
    Emission if emissive); a missing Normal Map is only REVIEW (not a Pflicht-Map in the existing documents).
    A material without any texture map (flat surface colour, Unlit, Shader Graph) is REVIEW with the reason named, not FAIL
    a partial set stays FAIL."""
    lines, errors, reviews = [], [], []
    for index, material in enumerate(entries(audit, "materials", "pbr")):
        maps = material.get("maps")
        if not isinstance(maps, dict):
            raise InputProblem("materials[%d].maps fehlt (Objekt mit den Maps des Materials)" % index)
        baked = material.get("ao_in_albedo") is True
        have = [label + (" (in Albedo gebacken)" if key == "occlusion" and not has_map(maps, key) and baked else "")
                for key, label in PBR_MAPS if has_map(maps, key) or (key == "occlusion" and baked)]
        lines.append("Material %s: %s" % (material["name"], ", ".join(have) or "keine Map"))
        if not have and not any(has_map(maps, key) for key, _ in PBR_MAPS):
            shader = material.get("shader") if isinstance(material.get("shader"), str) else ""
            reason = "Unlit" if "unlit" in shader.lower() else "Shader Graph" if "graph" in shader.lower() else "Flächenfarbe"
            reviews.append("Material %s: ohne jede Textur, %s (Gestaltungsbegründung im Bericht)" % (material["name"], reason))
            continue
        need = [(key, label) for key, label in PBR_MAPS[:3] if not (has_map(maps, key) or (key == "occlusion" and baked))]
        if material.get("emissive") is True and not has_map(maps, "emission"):
            need.append(("emission", "Emission"))
        if need:
            errors.append("Material %s: PBR-Set unvollstaendig, es fehlt %s" % (material["name"], ", ".join(label for _, label in need)))
        if not has_map(maps, "normal"):
            reviews.append("Material %s: keine Normal Map (keine Pflicht-Map in den vorhandenen Dokumenten, Nutzerentscheidung)" % material["name"])
    return lines, errors, reviews


def check_realscale(audit, options):
    """the measured UV0 tile of a renderer against the declared tile size of its material; deviation over the tolerance is FAIL.
    Only a tile size the exporter marks as declared (tile_size_origin "declared") is a real size. A size derived from the median of the
    material's own renderer rows is a consistency value: measuring a row against it would only measure the row against its siblings.
    A textured material without a declared size is FAIL once (Maß nicht verifiziert) with its row count; materials without any texture
    are out of scope (one count line); materials with textures but no recognised base map are REVIEW once per material."""
    lines, errors, reviews = [], [], []
    tolerance = options["tolerance"]
    declared = {}
    for material in entries(audit, "materials", "realscale"):
        size = material.get("tile_size_m")
        if material.get("tile_size_origin") == "declared" and is_number(size) and size > 0:
            declared[material["name"]] = size
    lines.append("Toleranz Realscale: %g %%" % (tolerance * 100))
    rows, notex, row_reviews = measurable_rows(audit, "realscale", ("uv_tile_m",))
    by_material = {}
    for index, renderer, (measured,) in rows:
        by_material.setdefault(renderer["material"], []).append((renderer, measured))
    for name in sorted(by_material):
        items = by_material[name]
        if name not in declared:
            errors.append("Material %s: keine Kachelgroesse in m (Pflichtangabe), Maß nicht verifiziert (%d Renderer-Zeilen, die abgeleitete Kachel ist nur ein Konsistenzwert)" % (name, len(items)))
            values = sorted(measured for _, measured in items)
            median = values[len(values) // 2] if len(values) % 2 else (values[len(values) // 2 - 1] + values[len(values) // 2]) / 2
            if max(abs(v - median) for v in values) / median > tolerance + 1e-9:
                reviews.append("Material %s: Streuung der UV0-Kachel zwischen %g m und %g m (%d Zeilen), Instanzen unterschiedlich skaliert, nur zur Information" % (name, values[0], values[-1], len(items)))
            continue
        for renderer, measured in items:
            deviation = abs(measured - declared[name]) / declared[name]
            lines.append("Renderer %s: UV0 %g m je Kachel, angegeben %g m, Abweichung %.1f %%" % (renderer["name"], measured, declared[name], deviation * 100))
            if deviation > tolerance + 1e-9:
                errors.append("Renderer %s: UV0-Kachel %g m weicht %.1f %% von der angegebenen Kachelgroesse %g m ab (Toleranz %g %%)" % (
                    renderer["name"], measured, deviation * 100, declared[name], tolerance * 100))
    states = {}
    for renderer in audit["renderers"]:
        states.setdefault(renderer.get("material"), set()).add(renderer.get("texture_state"))
    flat = sum(1 for material, kinds in states.items() if kinds == {"none"})
    lines.append("%d Zeilen ohne Textur, nicht geprueft%s" % (notex, " (%d Materialien ohne jede Textur)" % flat if notex else ""))
    return lines, errors, reviews + row_reviews


def check_texel(audit, options):
    """texel density (texture pixels per m on UV0) of a renderer against the minimum of its class; only a lower limit.
    The class comes from the head distance of the audit or from a stated class with a user quote, otherwise REVIEW."""
    lines, errors, reviews = [], [], []
    scale, nearest = options["render_scale"], dict(TEXEL_CLASSES)
    lines.append("Render-Scale %g, effektiv %.1f Pixel je Grad (Formel in visual-quality.md)" % (scale, pixels_per_degree(scale)))
    rows, notex, row_reviews = measurable_rows(audit, "texel", ("texture_px", "uv_tile_m"))
    reviews += row_reviews
    for index, renderer, (pixels, tile) in rows:
        name = renderer["name"]
        density = pixels / tile
        distance, stated = renderer.get("kopfabstand_m"), renderer.get("klasse")
        if is_number(distance) and distance > 0:
            klass = class_for_distance(distance)
        elif stated in nearest and isinstance(renderer.get("klasse_zitat"), str) and renderer["klasse_zitat"].strip():
            klass = stated
        else:
            reviews.append("Renderer %s: %s" % (name, "Klasse ohne Nutzer-Zitat (klasse_zitat fehlt)" if stated in nearest else
                                                "Klasse unbekannt (kein kopfabstand_m, kein klasse mit klasse_zitat)"))
            continue
        minimum, target = texel_minimum(nearest[klass], scale), texel_target(nearest[klass], scale)
        lines.append("Renderer %s: Klasse %s, %g px/m, Minimum %d px/m, Ziel %d px/m" % (name, klass, density, minimum, target))
        if density < minimum:
            errors.append("Renderer %s: %g px/m unter dem Minimum %d px/m der Klasse %s" % (name, density, minimum, klass))
    lines.append("%d Zeilen ohne Textur, nicht geprueft" % notex)
    return lines, errors, reviews


def static_renderers(audit, check):
    """The renderers of the audit with a bool "static" and a material; InputProblem if one lacks them."""
    renderers = entries(audit, "renderers", check)
    for index, renderer in enumerate(renderers):
        if not isinstance(renderer.get("static"), bool):
            raise InputProblem("renderers[%d].static fehlt (true/false, Eingabe der Pruefung %s)" % (index, check))
        if not isinstance(renderer.get("material"), str) or not renderer["material"].strip():
            raise InputProblem("renderers[%d].material fehlt (Eingabe der Pruefung %s)" % (index, check))
    return renderers


def gi_only_renderer(renderer):
    """True if a static renderer without Batching Static is static through Contribute GI only. contribute_gi false (static by another
    flag) or an unknown flag state (batching_static missing) is not GI-only; an old audit without contribute_gi wrote
    static = Batching Static or Contribute GI, so batching_static false there means Contribute GI."""
    if renderer.get("contribute_gi") is True:
        return True
    return renderer.get("contribute_gi") is None and renderer.get("batching_static") is False


def check_static(audit, options):
    """static renderers against the batching path of the project. Path A (Static Batching): flag Batching Static and a material
    shared with another static renderer (only then combinable); path B (GPU Resident Drawer): a missing flag is no error, shared materials
    are checked. A material that no other static renderer shares is only REVIEW (a one-off piece has nothing to combine with)."""
    lines, errors, reviews = [], [], []
    path = options.get("batching")
    if path not in BATCHING_PATHS:
        raise InputProblem("--batching static|resident-drawer ist Pflicht fuer die Pruefung static (Pfad des Projekts)")
    on_a = path == "static"
    lines.append("Batching-Pfad: %s" % ("Pfad A, Static Batching" if on_a else "Pfad B, GPU Resident Drawer mit SRP Batcher (Flag Batching Static ohne Wirkung, nicht gewertet)"))
    statics = [r for r in static_renderers(audit, "static") if r["static"]]
    lines.append("Statische Renderer: %d von %d" % (len(statics), len(audit["renderers"])))
    if not statics:
        reviews.append("kein statischer Renderer im Audit: nichts zusammenzufassen, Zuordnung der Static-Flags ist eine Nutzerentscheidung")
    users = {}
    for renderer in statics:
        users.setdefault(renderer["material"], []).append(renderer["name"])
    gi_only = []
    for renderer in statics:
        if on_a and renderer.get("batching_static") is not True:
            if gi_only_renderer(renderer):
                gi_only.append(renderer["name"])  # Contribute GI without Batching Static: whether that is "static" for path A is an open owner question
            else:
                errors.append("Renderer %s: statisch ohne Flag Batching Static (Pfad A)" % renderer["name"])
        if len(users[renderer["material"]]) < 2:
            reviews.append("Renderer %s: Material %s wird von keinem weiteren statischen Renderer geteilt, nicht zusammenfassbar%s" % (
                renderer["name"], renderer["material"], "" if on_a else " (Pfad B prueft gemeinsame Materialien und Instanzen)"))
    if gi_only:
        reviews.append("%d statische Renderer nur mit Contribute GI, ohne Batching Static (%s%s): ob Contribute GI fuer den Batching-Pfad A als statisch gilt, "
                       "ist eine offene Entscheidung des Auftraggebers, nicht gewertet" % (len(gi_only), ", ".join(gi_only[:3]), ", ..." if len(gi_only) > 3 else ""))
    return lines, errors, reviews


def check_prefab(audit, options):
    """Heuristic: the same mesh with the same material several times without a prefab link is a suspect (REVIEW), never FAIL;
    a one-off piece is allowed, the decision is a human one."""
    lines, errors, reviews = [], [], []
    groups = {}
    for index, renderer in enumerate(entries(audit, "renderers", "prefab")):
        for key in ("mesh", "material"):
            if not isinstance(renderer.get(key), str) or not renderer[key].strip():
                raise InputProblem("renderers[%d].%s fehlt (Eingabe der Pruefung prefab)" % (index, key))
        link = renderer.get("prefab")
        if not (isinstance(link, str) and link.strip()):
            groups.setdefault((renderer["mesh"], renderer["material"]), []).append(renderer["name"])
    lines.append("Prefab-Heuristik: %d Renderer geprueft" % len(audit["renderers"]))
    for (mesh, material), names in sorted(groups.items()):
        if len(names) > 1:
            reviews.append("Mesh %s mit Material %s kommt %d mal ohne Prefab-Verbindung vor (%s): Prefab pruefen, Heuristik ohne Beweis" % (
                mesh, material, len(names), ", ".join(names)))
    if not reviews:
        lines.append("kein Verdachtsfall (Heuristik, kein Beweis)")
    return lines, errors, reviews


def check_uv1(audit, options):
    """every mesh has exactly two UV channels (UV0 metric, UV1 Lightmap/AO) and UV1 does not overlap; the margin has no number in
    the rule text (material.md only says "Margins pruefen"), so the smallest measured margin is REVIEW, never a verdict."""
    lines, errors, reviews = [], [], []
    margins = []
    for index, item in enumerate(entries(audit, "meshes", "uv1")):
        where, name = "meshes[%d]" % index, item["name"]
        channels = item.get("uv_channels")
        if not is_number(channels) or channels < 0:
            raise InputProblem("%s.uv_channels fehlt oder ist keine Zahl >= 0 (Eingabe der Pruefung uv1)" % where)
        if channels != 2:
            lines.append("Mesh %s: %g UV-Kanaele" % (name, channels))
            errors.append("Mesh %s: %g UV-Kanaele, verlangt sind genau zwei (UV0 metrisch, UV1 Lightmap)" % (name, channels))
            continue
        for key in ("uv1_overlap_ratio", "uv1_margin_px"):
            if not is_number(item.get(key)) or item[key] < 0:
                raise InputProblem("%s.%s fehlt oder ist keine Zahl >= 0 (Eingabe der Pruefung uv1)" % (where, key))
        overlap, margin = item["uv1_overlap_ratio"], item["uv1_margin_px"]
        lines.append("Mesh %s: 2 UV-Kanaele, UV1 Ueberlappung %g, Margin %g px" % (name, overlap, margin))
        margins.append(margin)
        if overlap > 0:
            errors.append("Mesh %s: UV1 ueberlappt (Anteil %g)" % (name, overlap))
    if margins:
        reviews.append("UV1-Margin: kleinster Wert %g px, die Grenze ist im Regeltext nicht festgelegt (Nutzerentscheidung)" % min(margins))
    return lines, errors, reviews


def check_sources(audit, options):
    """every material names the source of its research ("quelle"); whether the research is exact stays a human judgement."""
    lines, errors, reviews = [], [], []
    for material in entries(audit, "materials", "sources"):
        quelle = material.get("quelle")
        if isinstance(quelle, str) and quelle.strip():
            lines.append("Material %s: Quelle %s" % (material["name"], quelle.strip()))
        else:
            errors.append("Material %s: keine Quelle der Recherche" % material["name"])
    return lines, errors, reviews


MODEL_RUNNERS = {"pbr": check_pbr, "realscale": check_realscale, "texel": check_texel, "static": check_static, "prefab": check_prefab, "uv1": check_uv1, "sources": check_sources}


def evaluate_model(audit, checks, options):
    """Returns (lines, errors, reviews, problem) of the model parts named in checks."""
    lines, errors, reviews = [], [], []
    try:
        for part in MODEL_CHECKS:
            if part in checks:
                more = MODEL_RUNNERS[part](audit, options)
                lines, errors, reviews = lines + more[0], errors + more[1], reviews + more[2]
    except InputProblem as problem:
        return [], [], [], str(problem)
    return lines, errors, reviews, None


def budget_rows(label, target, limit, unit, value):
    """The report line and the REVIEW rows of one budget value against the order's budget (target, rejection limit); never an error."""
    if not is_number(value):
        return [], ["%s nicht gemessen: Budget (Modell-Budget) ohne Messwert nicht pruefbar" % label]
    lines = ["Budget %s: %g%s (Ziel unter %d%s, Ablehnungsgrenze %d%s, Quelle Modell-Budget)" % (label, value, unit, target, unit, limit, unit)]
    if value > limit:
        return lines, ["%s %g%s ueberschreitet die Ablehnungsgrenze %d%s (Modell-Budget): Optimierung noetig oder Nutzerentscheidung" % (label, value, unit, limit, unit)]
    if value >= target:
        return lines, ["%s %g%s erreicht das Ziel %d%s nicht (Modell-Budget): transparent dokumentieren" % (label, value, unit, target, unit)]
    return lines, []


def evaluate_scene(audit, required=DEFAULT_REQUIRED, scene_file=None, checks=SCENE_CHECKS, options=None):
    """Returns (lines, errors, reviews, problem); problem is set (and nothing else) if the audit is unusable.
    Only the parts named in checks are measured; stamp, count lines and the scene-file hash belong to every run.
    options: realscale tolerance, render scale (model parts, see MODEL_CHECKS)."""
    problem = audit_problem(audit)
    if problem:
        return [], [], [], problem
    counts, errors, reviews = audit["counts"], [], []
    lines = ["Szene: " + audit["szene"], "Szene-Hash: " + audit["szene_sha256"], "Zeit: " + audit["zeit"]]
    lines += ["Zaehlbeleg %s: %d" % (key, counts[key]) for key in COUNT_KEYS]
    for key in required:
        if key not in COUNT_KEYS:
            return [], [], [], "unbekannte Pflicht-Zaehlung: %s (erlaubt: %s)" % (key, ", ".join(COUNT_KEYS))
        if "counts" in checks and counts[key] < 1:
            errors.append("%s: Zaehlbeleg 0, in der Szene nicht vorhanden" % key)
    if scene_file is not None:
        try:
            digest = hashlib.sha256(Path(scene_file).read_bytes()).hexdigest()
        except OSError as error:
            return [], [], [], "Szenendatei nicht lesbar: %s" % error
        if digest != audit["szene_sha256"].lower():
            errors.append("Audit veraltet: Szene-Hash der Datei %s weicht vom Audit ab, Audit neu erzeugen" % digest)
    lines.append("Zimmer: %d" % len(audit["rooms"]))
    for index, room in enumerate(audit["rooms"]):
        if not isinstance(room, dict):
            return [], [], [], "rooms[%d] ist kein Objekt" % index
        name = room.get("name") if isinstance(room.get("name"), str) and room["name"].strip() else ""
        label = "Zimmer %s" % (name or "#%d" % index)
        lines.append("%s: Tueren %s, Breakout Room %s, Speaker %s, Tools %s" % (
            label, room.get("doors", "?"), "ja" if room.get("breakout_room") is True else "nein", room.get("speakers", "?"), room.get("tools", "?")))
        for part, ok, text in (("room-names", bool(name), "kein Room Name"),
                               ("room-doors", is_number(room.get("doors")) and room["doors"] >= 1, "keine Tuer"),
                               ("room-breakout", room.get("breakout_room") is True, "kein Breakout Room"),
                               ("room-speakers", is_number(room.get("speakers")) and room["speakers"] >= 1, "kein Speaker")):
            if part in checks and not ok:
                errors.append("%s: %s" % (label, text))
        if "room-tools" in checks and is_number(room.get("tools")) and room["tools"] < 1:
            reviews.append("%s: keine Tools im Zimmer, Eignung der Verteilung ist eine Nutzerentscheidung" % label)
    if any(part in checks for part in MODEL_CHECKS):
        more_lines, more_errors, more_reviews, problem = evaluate_model(audit, checks, dict(DEFAULT_OPTIONS, **(options or {})))
        if problem:
            return [], [], [], problem
        lines, errors, reviews = lines + more_lines, errors + more_errors, reviews + more_reviews
    if "budget" not in checks:
        return lines, errors, reviews, None
    render = audit["render"]
    lines.append("Bezug des Budgets: %s" % (render.get("basis") or "nicht angegeben (die Budgetregel laesst die Bezugsgroesse offen)"))
    for key, label, target, limit, unit in BUDGETS:
        more_lines, more_reviews = budget_rows(label, target, limit, unit, render.get(key))
        lines, reviews = lines + more_lines, reviews + more_reviews
    return lines, errors, reviews, None


def measure():
    import math
    import bmesh  # Blender only
    import bpy
    totals = dict.fromkeys(METRICS, 0)
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH":
            continue
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        for face in bm.faces:
            totals["triangles"] += len(face.verts) - 2
            if len(face.verts) == 3 and face.calc_area() > 0:
                if max(e.calc_length() for e in face.edges) ** 2 / (2 * face.calc_area()) > 1000:
                    totals["sliverTriangles"] += 1
        for edge in bm.edges:
            if edge.calc_length() < 0.0001:
                totals["edgesUnder0_1mm"] += 1
            if len(edge.link_faces) == 1:
                totals["openEdges"] += 1
            elif len(edge.link_faces) > 2:
                totals["nonManifold"] += 1
            elif len(edge.link_faces) == 2 and edge.smooth and edge.calc_face_angle(0.0) > math.radians(35):
                totals["smoothEdgesOver35deg"] += 1
        bm.free()
    return totals


COMPARE_CHECKS = ("metrics", "content", "budget")
CONTENT_KEYS = (("objects", "Objekte"), ("materials", "Materialien"), ("textures", "Texturen"))


def parse_compare_checks(values):
    """--check values of compare (comma separated, repeatable) -> tuple in COMPARE_CHECKS order; default metrics; ValueError if unknown."""
    wanted = [part.strip() for value in values or [] for part in value.split(",") if part.strip()]
    unknown = [part for part in wanted if part not in COMPARE_CHECKS]
    if unknown:
        raise ValueError("unbekannte Pruefteile: %s (erlaubt: %s)" % (", ".join(unknown), ", ".join(COMPARE_CHECKS)))
    return tuple(c for c in COMPARE_CHECKS if c in wanted) if wanted else ("metrics",)


def content_sets(data, which):
    """{key: set of names} of data["content"] or a ValueError (unusable input) that names the file."""
    content = data.get("content")
    if not isinstance(content, dict):
        raise ValueError('%s: Feld "content" fehlt (Objekte, Materialien, Texturen)' % which)
    sets = {}
    for key, _ in CONTENT_KEYS:
        names = content.get(key)
        if not isinstance(names, list) or not all(isinstance(n, str) and n.strip() for n in names):
            raise ValueError("%s: content.%s fehlt oder ist keine Liste von Namen" % (which, key))
        sets[key] = set(names)
    return sets


def evaluate_compare(old, new, checks, allowed=()):
    """Returns (lines, errors, reviews, problem). metrics: a rising metric is FAIL; content : content of the source missing in the
    result is FAIL, content the source does not have is REVIEW; budget : triangles of the result against the order's budget, only REVIEW."""
    lines, errors, reviews = [], [], []
    if "metrics" in checks:
        if not set(old) & set(new) & set(METRICS):
            return [], [], [], "keine gemeinsame Kennzahl aus: " + ", ".join(METRICS)
        rises = compare(old, new, allowed)
        errors += ["STEIGT: " + r for r in rises]
        lines.append("mesh_qa compare: %d Kennzahl(en) gestiegen" % len(rises))
    if "content" in checks:
        try:
            before, after = content_sets(old, "Quelle (old)"), content_sets(new, "Ergebnis (new)")
        except ValueError as error:
            return [], [], [], str(error)
        if not any(before.values()):
            return [], [], [], "Quelle (old): content ist leer, kein Inhalt zum Vergleichen"
        for label, sets in (("Quelle", before), ("Ergebnis", after)):
            lines.append("Inhalt %s: %s" % (label, ", ".join("%d %s" % (len(sets[k]), name) for k, name in CONTENT_KEYS)))
        lost = ["%s %s" % (name, ", ".join(sorted(before[k] - after[k]))) for k, name in CONTENT_KEYS if before[k] - after[k]]
        added = ["%s %s" % (name, ", ".join(sorted(after[k] - before[k]))) for k, name in CONTENT_KEYS if after[k] - before[k]]
        if lost:
            errors.append("Inhalt der Quelle fehlt im Ergebnis: " + "; ".join(lost))
        if added:
            reviews.append("Inhalt nicht in der Quelle: " + "; ".join(added) + " (Optimierung wie Atlas oder Zusatz, pruefen: 1:1 verlangt nur Optimierung)")
    if "budget" in checks:
        if not is_number(new.get("triangles")):
            return [], [], [], 'Ergebnis (new): "triangles" fehlt (Budget braucht die Dreiecke)'
        key, label, target, limit, unit = BUDGETS[0]
        more_lines, more_reviews = budget_rows(label, target, limit, unit, new["triangles"])
        lines, reviews = lines + more_lines, reviews + more_reviews
    return lines, errors, reviews, None


def source_main(args):
    """The source file is unchanged (sha256 now against the hash recorded before the work) and the result is its own file."""
    name = "mesh_qa_" + args.name if args.name else "mesh_qa_source"
    source = Path(args.old)
    before = (args.sha256 or "").strip().lower()
    if not re.fullmatch(r"[0-9a-f]{64}", before):
        return unusable(name, "--sha256 fehlt oder ist kein SHA-256 (64 Hexzeichen): Hash der Quelle vor der Arbeit angeben", args.logs)
    try:
        now = hashlib.sha256(source.read_bytes()).hexdigest()
    except OSError as error:
        return unusable(name, "Quelldatei nicht lesbar: %s" % error, args.logs)
    lines, errors = ["Quelle: %s" % source.name, "Quell-Hash vorher: " + before, "Quell-Hash jetzt: " + now], []
    if now != before:
        errors.append("Quelle veraendert: Hash jetzt %s weicht vom Hash vorher ab" % now)
    if args.result:
        lines.append("Ergebnisdatei: " + args.result)
        if Path(args.result).resolve() == source.resolve():
            errors.append("das optimierte Modell ist nicht eine eigene Datei (Ergebnis ist die Quelle)")
    return finish(name, errors, logs=args.logs, lines=lines)


def load(path):
    """Returns the metrics dict or None if the file is missing, unparsable or empty."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except (ValueError, OSError):
        return None
    return data if isinstance(data, dict) and data else None


# --- asset: absolute Pruefung eines erzeugten Assets (Blender, Maya, generiert), C4 ---------------------------------------------------------------
ASSET_SOURCES = ("blender", "maya", "generated")
ASSET_KEYS = ("triangles", "flippedFaces", "overlappingFaces", "nonManifold", "openEdges")
# measure_asset(): two faces overlap if their normals differ by less than OVERLAP_ANGLE_DEG, their planes are less than OVERLAP_PLANE_M
# apart (world space, m) and their 2D projections share area; faces that only touch along an edge or a point do not count.
OVERLAP_ANGLE_DEG = 1.0
OVERLAP_PLANE_M = 0.0001


def asset_problem(audit):
    """None if the asset audit has the fields of model-qa-snippets.md, else the reason it is unusable."""
    if not isinstance(audit.get("asset"), str) or not audit["asset"].strip():
        return 'Feld "asset" fehlt oder ist leer'
    if audit.get("source") not in ASSET_SOURCES:
        return 'Feld "source" fehlt oder ist nicht %s' % "|".join(ASSET_SOURCES)
    objects = audit.get("objects")
    if not isinstance(objects, list) or not objects:
        return 'Feld "objects" fehlt oder ist leer (ein Asset ohne Objekt ist kein Beleg)'
    for index, item in enumerate(objects):
        if not isinstance(item, dict) or not isinstance(item.get("name"), str) or not item["name"].strip():
            return "objects[%d] ist kein Objekt mit name" % index
        for key in ASSET_KEYS:
            if not is_number(item.get(key)):
                return "objects[%d].%s fehlt oder ist keine Zahl >= 0" % (index, key)
        if not isinstance(item.get("closed"), bool):
            return "objects[%d].closed fehlt (true/false)" % index
    return None


def evaluate_asset(audit, tris_max=None):
    """Returns (lines, errors, reviews, problem). FAIL: flipped faces, overlapping faces (Z-Fighting), triangles over the required --tris-max.
    REVIEW: no --tris-max given (only the count, budget of the order), non-manifold or open edges (can be intended, e.g. a plane)."""
    problem = asset_problem(audit)
    if problem:
        return [], [], [], problem
    objects, errors, reviews = audit["objects"], [], []
    total = sum(o["triangles"] for o in objects)
    lines = ["Asset: %s (Quelle %s%s)" % (audit["asset"], audit["source"], ", Werkzeug " + audit["tool"] if audit.get("tool") else ""),
             "Objekte: %d, Dreiecke gesamt: %d" % (len(objects), total)]
    for o in objects:
        lines.append("Objekt %s: %d Dreiecke, umgedreht %d, ueberlappend %d, Non-Manifold %d, offene Kanten %d, %s" % (
            o["name"], o["triangles"], o["flippedFaces"], o["overlappingFaces"], o["nonManifold"], o["openEdges"], "geschlossen" if o["closed"] else "offen"))
        if o["flippedFaces"] > 0:
            errors.append("Objekt %s: %d umgedrehte Faces (Normalen zeigen nach innen oder gegen die Nachbarn)" % (o["name"], o["flippedFaces"]))
        if o["overlappingFaces"] > 0:
            errors.append("Objekt %s: %d uebereinanderliegende Faces (Z-Fighting, Flimmern)" % (o["name"], o["overlappingFaces"]))
        if o["nonManifold"] > 0 or o["openEdges"] > 0:
            reviews.append("Objekt %s: %d Non-Manifold-Kanten, %d offene Kanten (kann gewollt sein, z. B. offene Flaeche; pruefen)" % (o["name"], o["nonManifold"], o["openEdges"]))
    if tris_max is None:
        reviews.append("%d Dreiecke ohne geforderten Hoechstwert (--tris-max): Budget gegen das Modell-Budget bzw. den Auftrag pruefen" % total)
    else:
        lines.append("Geforderter Hoechstwert: %d Dreiecke" % tris_max)
        if total > tris_max:
            errors.append("%d Dreiecke ueberschreiten den geforderten Hoechstwert %d" % (total, tris_max))
    return lines, errors, reviews, None


def tri_overlap_2d(a, b):
    """True if two 2D triangles share area (separating axis test; touching edges or points do not count)."""
    for tri in (a, b):
        for i in range(3):
            ex, ey = tri[(i + 1) % 3][0] - tri[i][0], tri[(i + 1) % 3][1] - tri[i][1]
            axis = (-ey, ex)
            pa = [axis[0] * p[0] + axis[1] * p[1] for p in a]
            pb = [axis[0] * p[0] + axis[1] * p[1] for p in b]
            if max(pa) <= min(pb) + 1e-9 or max(pb) <= min(pa) + 1e-9:
                return False
    return True


def measure_asset(name="asset", source="blender", tool=None):
    """Blender (bmesh, world space), one entry per mesh object; not run here (ungetestet, no host run). Returns the asset audit dict.
    flippedFaces: closed manifold mesh = faces whose normal changes when bmesh.ops.recalc_face_normals runs on a copy (inward-pointing);
    open mesh = faces next to a manifold edge that both neighbours traverse in the same direction (inconsistent orientation).
    overlappingFaces: triangulated faces that are coplanar (OVERLAP_ANGLE_DEG, OVERLAP_PLANE_M) and share area (BVH overlap + 2D test)."""
    import bmesh  # Blender only
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    cos_limit = math.cos(math.radians(OVERLAP_ANGLE_DEG))
    result = []
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH":
            continue
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bm.normal_update()
        manifold = all(len(e.link_faces) == 2 for e in bm.edges)
        flipped = set()
        if manifold and len(bm.faces):
            copy = bm.copy()
            bmesh.ops.recalc_face_normals(copy, faces=list(copy.faces))
            copy.faces.ensure_lookup_table()
            flipped = {f.index for f in bm.faces if f.normal.dot(copy.faces[f.index].normal) < 0}
            copy.free()
        else:
            for e in bm.edges:
                if len(e.link_faces) == 2:
                    l1, l2 = e.link_loops[0], e.link_loops[1]
                    if l1.vert == l2.vert:  # same direction on a shared edge = inconsistent orientation
                        flipped.update(f.index for f in e.link_faces)
        triangles = len(bm.faces) and sum(len(f.verts) - 2 for f in bm.faces)
        bmesh.ops.triangulate(bm, faces=list(bm.faces))
        bm.faces.ensure_lookup_table()
        bm.normal_update()
        tree = BVHTree.FromBMesh(bm, epsilon=OVERLAP_PLANE_M)
        overlapping = set()
        for i, j in tree.overlap(tree):
            if i >= j:
                continue
            fa, fb = bm.faces[i], bm.faces[j]
            if abs(fa.normal.dot(fb.normal)) < cos_limit:
                continue
            if abs((fb.calc_center_median() - fa.calc_center_median()).dot(fa.normal)) > OVERLAP_PLANE_M:
                continue
            axis = fa.normal.orthogonal().normalized()
            other = fa.normal.cross(axis)
            flat = lambda f: [(v.co.dot(axis), v.co.dot(other)) for v in f.verts]  # noqa: E731
            if tri_overlap_2d(flat(fa), flat(fb)):
                overlapping.update((i, j))
        result.append({"name": obj.name, "triangles": triangles, "flippedFaces": len(flipped), "overlappingFaces": len(overlapping),
                       "nonManifold": sum(1 for e in bm.edges if len(e.link_faces) > 2), "openEdges": sum(1 for e in bm.edges if len(e.link_faces) == 1),
                       "closed": manifold})
        bm.free()
    audit = {"asset": name, "source": source, "objects": result}
    if tool:
        audit["tool"] = tool
    return audit


def asset_main(args):
    """asset: evaluates one asset audit JSON (file of the editor snippet) against absolute rules, not against a previous version."""
    name = "mesh_qa_" + args.name if args.name else "mesh_qa_asset"
    if args.tris_max is not None and args.tris_max < 1:
        return unusable(name, "--tris-max muss eine Zahl >= 1 sein", args.logs)
    audit = load(args.old)
    if audit is None:
        return unusable(name, "Asset-Audit fehlt, nicht lesbar oder leer", args.logs)
    lines, errors, reviews, problem = evaluate_asset(audit, args.tris_max)
    if problem:
        return unusable(name, "Asset-Audit unbrauchbar: " + problem, args.logs)
    return finish(name, errors, reviews, logs=args.logs, lines=lines)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    if argv and argv[0] == "measure-asset" and 2 <= len(argv) <= 4:  # measure-asset out.json [source] [tool]
        Path(argv[1]).write_text(json.dumps(measure_asset(source=argv[2] if len(argv) > 2 else "blender", tool=argv[3] if len(argv) > 3 else None), indent=2), encoding="utf-8")
        return 0
    if argv and argv[0] == "measure" and len(argv) == 2:
        Path(argv[1]).write_text(json.dumps(measure(), indent=2), encoding="utf-8")
        return 0
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("command", choices=["compare", "scene", "source", "asset"])
    parser.add_argument("old", metavar="old.json|audit.json")
    parser.add_argument("new", nargs="?")
    parser.add_argument("--allow", default="")
    parser.add_argument("--sha256", help="source: SHA-256 der Quelle vor der Arbeit")
    parser.add_argument("--result", help="source: Pfad des optimierten Modells (muss eine eigene Datei sein)")
    parser.add_argument("--require", default=",".join(DEFAULT_REQUIRED))
    parser.add_argument("--scene-file")
    parser.add_argument("--check", action="append", metavar="TEIL", help="scene: Pruefteile (counts, rooms, room-names, room-doors, room-breakout, room-speakers, room-tools, budget; Modell: pbr, realscale, texel, static, prefab, uv1, sources); Standard: counts, rooms, room-tools, budget. compare: metrics (Standard), content, budget")
    parser.add_argument("--realscale-tolerance", type=float, default=REALSCALE_TOLERANCE, help="realscale: erlaubte Abweichung als Anteil (Standard 0.10)")
    parser.add_argument("--batching", help="static: Batching-Pfad des Projekts, static (Static Batching) oder resident-drawer (GPU Resident Drawer); Pflicht bei --check static")
    parser.add_argument("--render-scale", type=float, default=RENDER_SCALE, help="texel: Render-Scale des Projekts (Standard 1.0)")
    parser.add_argument("--tris-max", type=int, help="asset: geforderter Hoechstwert der Dreiecke (Ueberschreitung = FAIL; ohne Wert nur REVIEW)")
    parser.add_argument("--name", help="eigener Berichtsname: <logs>/mesh_qa_<Name>.txt")
    parser.add_argument("--logs")
    args = parser.parse_args(argv)
    if args.name is not None and not NAME_OK.fullmatch(args.name):
        return unusable("mesh_qa", "Berichtsname %r ungueltig (erlaubt: Buchstaben, Ziffern, _ und -, kein Pfad)" % args.name, None)
    if args.command == "scene":
        try:
            checks = parse_checks(args.check)
        except ValueError as error:
            return unusable("mesh_qa", str(error), args.logs)
        name = "mesh_qa_" + args.name if args.name else "mesh_qa" if checks == SCENE_CHECKS else "mesh_qa_" + "-".join(checks)
        audit = load(args.old)
        if audit is None:
            return unusable(name, "Szenen-Audit fehlt, nicht lesbar oder leer", args.logs)
        if not (0 < args.realscale_tolerance < 1 and args.render_scale > 0):
            return unusable(name, "--realscale-tolerance muss zwischen 0 und 1 liegen, --render-scale groesser 0 sein", args.logs)
        if "static" in checks and args.batching not in BATCHING_PATHS:
            return unusable(name, "--batching static|resident-drawer ist Pflicht fuer --check static (Batching-Pfad des Projekts erfragen)", args.logs)
        options = {"tolerance": args.realscale_tolerance, "render_scale": args.render_scale, "batching": args.batching}
        lines, errors, reviews, problem = evaluate_scene(audit, tuple(k for k in args.require.split(",") if k), args.scene_file, checks, options)
        if problem:
            return unusable(name, "Szenen-Audit unbrauchbar: " + problem, args.logs)
        return finish(name, errors, reviews, logs=args.logs, lines=lines)
    if args.command == "source":
        return source_main(args)
    if args.command == "asset":
        return asset_main(args)
    try:
        checks = parse_compare_checks(args.check)
    except ValueError as error:
        return unusable("mesh_qa", str(error), args.logs)
    name = "mesh_qa_" + args.name if args.name else "mesh_qa" if checks == ("metrics",) else "mesh_qa_compare-" + "-".join(checks)
    if args.new is None:
        return unusable(name, "compare braucht old.json und new.json", args.logs)
    old, new = load(args.old), load(args.new)
    if old is None or new is None:
        return unusable(name, "Kennzahlen-Datei fehlt, nicht lesbar oder leer", args.logs)
    lines, errors, reviews, problem = evaluate_compare(old, new, checks, [m for m in args.allow.split(",") if m])
    if problem:
        return unusable(name, problem, args.logs)
    return finish(name, errors, reviews, logs=args.logs, lines=lines)


if __name__ == "__main__":
    sys.exit(main())
