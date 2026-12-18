# Szenen-Audit-Exporter: Editor-Snippet fuer `raum-scene-audit/1`


Hinweis: getestet mit dem Creator SDK (Unity in genau der Version, die die SDK-README nennt, URP).

Ein Methodenrumpf fuer den Unity-Editor (Unity in der Version der SDK-README, nur UnityEngine und UnityEditor), der aus der **gespeicherten** offenen Szene die Datei schreibt, die [scene-audit-schema.md](scene-audit-schema.md) beschreibt und `mesh_qa.py scene`, `host_prereq_check.py` und `bake_params_diff.py uniform` lesen. Die Vorversion ist mit dem Creator SDK gelaufen, ihre Befunde sind eingearbeitet (Kachelherkunft, Archiv-Typliste, Auswahl-Angebot); diese Fassung ist in Unity noch nicht gelaufen; der erste Lauf im Projekt ist der Test. Das Protokoll dazu steht im Abschnitt "Erster Lauf" unten.

Der Text ist in zwei Dateien geteilt: dieser neutrale Rumpf und der Namensblock `scene-audit-exporter.sdk.md` mit den Typnamen und dem Laufbefehl. **Zum Lauf wird der Namensblock vor diesen Rumpf gesetzt** und beides zusammen als ein Methodenrumpf uebergeben. Der Rumpf deklariert die Namen nicht selbst; fehlt ein Name (leeres Feld), schreibt er das zugehoerige Feld nicht und nennt es in `not_measured`.

## Regeln des Snippets

- **Nur lesend.** Es legt keine Komponente an, aendert kein Asset, keine Importeinstellung, speichert nichts und macht nichts rueckgaengig.
- **Gespeicherte Szene.** Eine ungespeicherte Szene (`scene.isDirty`) wird abgelehnt (`save the scene first: <Pfad>`), ebenso Play Mode. `szene_sha256` ist der SHA-256 der Szenendatei auf der Platte; so passt das Audit zu genau dieser Fassung.
- **Ausgabepfad ausserhalb `Assets/`.** Parameter `outPath`, Vorgabe `Logs/scene_audit.json` im Projektordner; ein Pfad unter `Assets/` wird abgelehnt (sonst importiert der Editor die Datei).
- **Laufzeit.** Das Ergebnis geht in die Datei, nicht in die Rueckgabe. Eine Zeile je Ereignis geht in `statusPath` (Vorgabe `Logs/scene_audit.status.log`): `START` beim Beginn, am Ende `OK` oder `PARTIAL` mit Zaehlern, Dauer und Pfad. Bricht der Aufrufer wegen eines Zeitlimits ab, bleibt die Datei auswertbar, sobald die Statuszeile `OK` oder `PARTIAL` zeigt. Nach `budgetSeconds` (Vorgabe 60) laufen die teuren Durchgaenge (UV-Flaechen, UV1-Raster, Event-Suche) nicht weiter; das Audit sagt dann `"complete":false` und nennt die Luecke in `not_measured`.
- **Fake-Null-sicher.** Unity-Objekte werden mit `== null` und `TryGetComponent` geprueft, nie mit `??`; fehlende Skripte (leere Komponente) werden uebersprungen.
- **Nichts erfunden.** Jedes Feld kommt aus einer Messung oder einer ausdruecklich uebergebenen Angabe. Was der Editor nicht messen kann, fehlt im JSON und steht mit Grund in `not_measured` (siehe Tabelle unten). Das Gate meldet fehlende Pflichtfelder laut: Exit 2 oder FAIL `nicht verifiziert`, nie PASS.

## Parameter

| Parameter | Bedeutung |
|---|---|
| `outPath`, `statusPath` | Ergebnisdatei und Statuszeilen, relativ zum Projektordner, ausserhalb `Assets/` |
| `budgetSeconds` | Zeitbudget der teuren Durchgaenge |
| `skipRendererPathParts` | Renderer, deren Pfad einen dieser Teile enthaelt, bleiben aussen vor (steht in `exporter.renderers_skipped_by_caller`) |
| `declaredSource` | Material-Name zu Quelle der Recherche, wird als `quelle` geschrieben; ohne Angabe fehlt `quelle` (Gate `sources` FAIL) |
| `declaredAoInAlbedo` | Material-Namen, deren Ambient Occlusion im Albedo eingebacken ist (Angabe des Nutzers oder der Recherche); geht als `ao_in_albedo: true` ins Audit |
| `declaredTileSizeM` | Material-Name zu Kachelgroesse in m aus der Recherche; geht als `tile_size_m` ins Audit |
| `declaredClass` | Renderer-Pfad zu `Klasse\|Zitat des Nutzers`; geht als `klasse` und `klasse_zitat` ins Audit (Gate `texel` sonst REVIEW) |
| `declaredHeadDistanceM` | Renderer-Pfad zu kleinstem Kopfabstand in m; geht als `kopfabstand_m` ins Audit |

Die `declared...`-Angaben sind **keine Messung** des Editors; sie kommen aus der Recherche oder vom Nutzer und werden unveraendert uebernommen.

## Formeln

Je Renderer (nur `MeshRenderer` mit sichtbarem, aktivem Objekt; nur LOD 0; Skinned Meshes zaehlen in `render.triangles`, bekommen keine Zeile) und je Material-Slot `s`, Welt-Matrix `M` des Renderers inklusive ungleichmaessiger Skalierung:

- **Eigener Submesh-Bereich.** Statisch gebatchte Renderer teilen sich ein gemeinsames Mesh (`Combined Mesh`); welchen Bereich ein Renderer davon besitzt, steht in `m_StaticBatchInfo` (`firstSubMesh`, `subMeshCount`) und wird ueber ein nur lesendes `SerializedObject` des Renderers gelesen (nie `ApplyModifiedProperties`). Dreiecke, `A_w`, `A_uv`, `uv_tile_m`, Texeldichte und Lightmap-Dichte beziehen sich nur auf diesen Bereich, nicht auf das ganze gemeinsame Mesh; ohne Batch-Angabe ist der Bereich das ganze Mesh. Liegt der Bereich ausserhalb des Meshes, wird das ganze Mesh gemessen und `not_measured` nennt es. Ungetestet: ob `localToWorldMatrix` eines gebatchten Renderers die Eckpunkte des gemeinsamen Meshes in den Weltraum bringt; weicht die Flaeche im ersten Lauf um Groessenordnungen ab, ist das der erste Verdacht.
- `A_w(s)` = Summe ueber die Dreiecke des Submeshes von `0.5 * |(B-A) x (C-A)|` mit Eckpunkten in Weltkoordinaten (m2).
- `A_uv(s)` = Summe der 2D-Dreiecksflaechen der UV0-Koordinaten des Submeshes (UV-Einheiten2).
- `uv_unit_m(s)` = `sqrt(A_w / A_uv)`: Meter je UV-Einheit.
- `uv_tile_m` = `uv_unit_m / sqrt(|tx * ty|)` mit der Textur-Skalierung `(tx, ty)` der Haupttextur (`_BaseMap`, sonst `_MainTex`): Meter, die eine volle Kachel der Textur abdeckt. Das ist ein Flaechenmittel; bei ungleich gestreckten UV ist es das geometrische Mittel beider Richtungen.
- `texture_state` (je Zeile) unterscheidet, warum `texture_px` fehlt: `textured` (Haupttextur gefunden), `none` (das Material hat gar keine Textur, Vollfarbe, kein Befund), `unknown_base` (das Material hat Texturen, aber keine in `_BaseMap` oder `_MainTex`: unbekannte Basis-Eigenschaft). Die Gates `realscale` und `texel` zaehlen `none`-Zeilen nur und pruefen `unknown_base`-Zeilen nicht, melden sie aber als REVIEW.
- `texture_px` = `sqrt(Breite * Hoehe)` der Haupttextur, wie sie der Editor sieht (importierte Groesse nach der Max-Size-Einstellung, nicht die Quelldatei). `texture_w_px` und `texture_h_px` stehen zusaetzlich in der Zeile.
- Texeldichte, die `mesh_qa.py` daraus bildet: `texture_px / uv_tile_m` (Pixel je m auf UV0).
- `lightmap_texel_per_m` = `sqrt(A_uv1 * sx * sy * W * H / A_w)` mit der Flaeche `A_uv1` der Lightmap-UV (UV1, sonst UV0, wie sie Unity beim Backen nimmt) ueber alle Submeshes, `lightmapScaleOffset = (sx, sy, ox, oy)` und der Groesse `W x H` der zugewiesenen Lightmap; `A_w` ist die Welt-Flaeche aller Submeshes. Nur fuer Renderer mit Contribute GI geschrieben. `0` steht nur, wenn der Renderer wirklich keine Lightmap hat (`lightmapIndex < 0` oder `65534`/`65535`); ist eine Lightmap zugewiesen, die Dichte aber nicht messbar, fehlt der Wert (nicht gemessen, kein Beleg fuer fehlende Lightmap).
- `tile_size_m` (je Material) = die angegebene Groesse aus `declaredTileSizeM`; sonst der Median der `uv_tile_m` aller Renderer-Zeilen mit diesem Material, wenn es **mindestens zwei** sind; sonst **fehlt** das Feld, und `mesh_qa.py scene --check realscale` meldet `Maß nicht verifiziert`. Ein aus den UV abgeleiteter Wert beweist die echte Groesse nicht: bei zwei und mehr Zeilen prueft er nur, dass das Material ueberall gleich gekachelt ist. Die echte Groesse kommt aus der Recherche (`declaredTileSizeM`). Die Zeile traegt `tile_size_origin` (`declared` oder `derived`, das Feld, das das Skript liest) und `tile_size_source` (`declared` oder `median of N ...`, nur als Hinweis fuer Menschen), damit das im Audit sichtbar bleibt. Nur `declared` ist fuer `realscale` eine echte Groesse.
- UV1 Ueberlappung `uv1_overlap_ratio`: UV1 auf ein 512 x 512 Raster, jedes Dreieck mit Pixelmitten-Test (streng im Inneren); Anteil der Pixel, die von mehr als einem Dreieck belegt sind, an allen belegten Pixeln. Nur fuer Meshes mit genau zwei UV-Kanaelen (`uv_channels == 2`), wie das Gate sie verlangt.
- UV1 Abstand `uv1_margin_px`: Chebyshev-Abstand der Randpixel einer Insel (Dreiecke mit gemeinsamen Eckpunkten) zum naechsten Pixel einer anderen Insel, minus 1, gedeckelt bei 6 Pixeln (`uv1_margin_capped:true`). Das Raster ist 512 breit; der Wert ist in Pixeln dieses Rasters, nicht in Lightmap-Texeln. **Grenze:** der Wert ist gesaettigt (in der Praxis liegen fast alle Meshes an der Kappe von 6); ein gedeckelter Wert sagt nur "mindestens 6" und trennt Meshes nicht. Er ist nie allein ein Bestanden oder Durchgefallen: die Auswertung wertet ihn ausschliesslich als REVIEW.
- `render.triangles`: Summe aller Dreiecke der aktiven Mesh-Renderer, LOD 0, je Instanz. `render.draw_calls`: wird **nicht** geschrieben; im Edit-Modus ohne gezeichneten Game-View-Frame ist die Statistik des Editors (`UnityStats`) kein Messwert, das Feld steht mit Grund in `not_measured`; dasselbe gilt fuer jeden anderen Wert dieser Statistik. `render.memory_mb`: Laufzeitspeicher des Editors fuer die einmal gezaehlten Texturen, Meshes und Lightmaps der Szene (`Profiler.GetRuntimeMemorySizeLong`), nicht der Speicher auf dem Zielgeraet. Die Bezugsgroesse steht wortlich in `render.basis`.

## Heuristik und Grenzen

Zaehlungen nach Typnamen (Zimmer, Tueren, Lautsprecher, Audio-Zonen, Interaktionen, Tools, Ozean) sind **Heuristik**: der Rumpf sucht Komponenten, deren Typname (oder der einer Basisklasse) in den Namenslisten des Wegs steht. Er kennt keine Typen, die dort fehlen, und zaehlt zu viel, wenn ein Name mehr bedeutet als gedacht. Die Zimmer-Zuordnung von Tueren, Lautsprechern und Tools laeuft ueber die Box der Raum-Komponente (oder die Collider-Huelle darunter): ein Objekt zaehlt zum kleinsten Raum, in dessen Box es liegt. Ohne Box bleibt es unzugeordnet und der Raum steht in `not_measured`. `counts.light_probes` zaehlt Light-Probe-Gruppen und Probe-Volumes (Adaptive Probe Volumes) der Szene; `exporter.baked_light_probe_positions` nennt zusaetzlich die gebackenen Probe-Positionen. Die Event-Zaehlung `event_targets_without_target` liest ueber Reflection alle serialisierten Felder der Komponenten (Tiefe 3) und zaehlt persistente `UnityEvent`-Aufrufe ohne Ziel; bei einem Reflection-Fehler oder Zeitbudget ist der Wert eine Untergrenze, was `not_measured` sagt.

Ein Zimmer aus mehreren Zonen mit gleichem Gruppenwert (`roomGroupProp`) heisst wie der **Gruppenwert**, nicht wie das erste Zonen-Objekt. `counts.interactions` zaehlt nur aktive, eingeschaltete Komponenten; `counts.interactions_total` nennt daneben alle, auch inaktive. Tools werden ueber die Basistypen-Kette gefunden: eine Komponente ist ein Tool, wenn ein Basistyp den Namen `toolBaseTypeName` des Namensblocks traegt (nicht ueber ein Namensende wie `Spawner`: `GrabbableSpawner` ist kein Tool), oder wenn ihr Quell-Prefab einen Praefix aus `toolPrefabPrefixes` hat. Die Zeile traegt den Komponententyp (`type`) und, wenn bekannt, den Prefab-Namen (`prefab`). Ein generischer Typ aus `toolGenericTypeNames` (Auswahl-Spawner) bietet Tools an und platziert keins: er wird als Typ geschrieben, mit `tools[].selector` (`id`, `override_tool_config`, die angebotenen Tools als Enum-Namen, Werte ohne Enum-Namen als Ganzzahl in `offers_unnamed` und in `not_measured`), ohne Gruppe.

Der erste Lauf im Projekt prueft diese Listen; ein Zaehler von 0 bei einem Typ, den die Szene sicher enthaelt, ist ein Fehler der Namensliste, kein Befund.

## Was der Editor nicht messen kann

| Feld | Behandlung |
|---|---|
| `materials[].ao_in_albedo` | nicht messbar (ob Ambient Occlusion im Albedo eingebacken ist); nur `true` aus `declaredAoInAlbedo`, sonst fehlt es und steht in `not_measured`. Das Gate `pbr` verlangt dann eine Occlusion-Map (FAIL) |
| `materials[].tile_size_m` | nur angegeben oder aus mindestens zwei Zeilen abgeleitet; sonst fehlt es, Gate `realscale` meldet `nicht verifiziert` |
| `materials[].quelle` | nur aus `declaredSource`; sonst fehlt es, Gate `sources` FAIL |
| `renderers[].klasse`, `klasse_zitat`, `kopfabstand_m` | nur angegeben; sonst fehlen sie, Gate `texel` meldet REVIEW |
| `renderers[].uv_tile_m`, `texture_px` | fehlen bei nicht lesbarem Mesh (kein Lese-Zugriff), ohne UV0, ohne Haupttextur oder nach dem Zeitbudget; `texture_state` sagt, ob die Textur fehlt (`none`) oder nur die Basis-Eigenschaft unbekannt ist (`unknown_base`); die Gates brechen nur ab (Exit 2), wenn keine einzige Zeile messbar ist |
| `renderers[].lightmap_texel_per_m` | `0` nur ohne Lightmap; bei zugewiesener, aber nicht messbarer Lightmap fehlt der Wert |
| `meshes[].uv1_overlap_ratio`, `uv1_margin_px` | fehlen bei nicht lesbarem Mesh oder nach dem Zeitbudget; Gate `uv1` Exit 2 |
| `render.draw_calls` | wird nie geschrieben: im Edit-Modus ohne Game-View-Frame ist die Editor-Statistik kein Messwert; steht in `not_measured` |
| `render.memory_mb` | fehlt, wenn der Editor 0 meldet; Editor-Wert, nicht der des Zielgeraets |
| `tools[]` mit generischem Typ | Ein Auswahl-Spawner bietet Tools an und platziert keins: `tools[].selector` traegt `id`, `override_tool_config` und die angebotenen Tools (Eintraege von `toolList` mit `isActive`) als Namen des Tool-Enums; ein Wert ohne Namen im Enum steht als Ganzzahl in `offers_unnamed` und in `not_measured`. Keine Gruppe: die Pflicht-Tool-Pruefung zaehlt Angebote nicht |
| `counts.*`, `rooms`, `tools` | fehlen, wenn der Namensblock des Wegs keine Namen dafuer enthaelt |

## C#-Rumpf

Zuerst den Namensblock des Wegs, dann diesen Rumpf. Der Rumpf braucht keine `using`-Zeilen.

```csharp
// RAUM scene audit exporter (method body for eval / execute_code). Writes the raum-scene-audit/1 JSON of the SAVED scene.
// Read only: no component, asset, import setting or scene is changed. Needs the name block of the way in front of this text.
// NAMES: oceanNameParts, audioZoneTypeNames, speakerTypeNames, interactionTypeNames, roomTypeNames, roomSkipWhen, roomNameProps, roomGroupProp, roomBreakoutProp, roomCenterProp, roomSizeProp, doorTypeNames, toolPrefabPrefixes, toolComponentSuffixes, toolBaseTypeName, toolExtraTypeNames, toolGenericTypeNames

// ---- parameters (edit these) ----
string outPath = "Logs/scene_audit.json";                  // relative to the project folder, must lie outside Assets/
string statusPath = "Logs/scene_audit.status.log";         // one status line per run, written at start and at the end
double budgetSeconds = 60.0;                               // after this the expensive passes stop and the audit says complete:false
string[] skipRendererPathParts = new string[0];            // renderers whose path contains one of these are left out (written to the audit)
var declaredSource = new System.Collections.Generic.Dictionary<string, string>();        // material name -> source of the research
var declaredAoInAlbedo = new System.Collections.Generic.HashSet<string>();                // material names whose AO is baked into the albedo (user or research says so)
var declaredTileSizeM = new System.Collections.Generic.Dictionary<string, double>();     // material name -> metres one texture tile really shows
var declaredClass = new System.Collections.Generic.Dictionary<string, string>();         // renderer path -> "C|quote of the user"
var declaredHeadDistanceM = new System.Collections.Generic.Dictionary<string, double>(); // renderer path -> smallest head distance in m

// ---- gate: saved scene, edit mode, output outside Assets ----
var clock = System.Diagnostics.Stopwatch.StartNew();
var inv = System.Globalization.CultureInfo.InvariantCulture;
if (EditorApplication.isPlayingOrWillChangePlaymode) return "leave play mode first";
var scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene();
if (!scene.IsValid() || string.IsNullOrEmpty(scene.path)) return "open and save a scene first";
if (scene.isDirty) return "save the scene first: " + scene.path;
string projectRoot = System.IO.Path.GetDirectoryName(Application.dataPath);
string outFull = System.IO.Path.GetFullPath(System.IO.Path.IsPathRooted(outPath) ? outPath : System.IO.Path.Combine(projectRoot, outPath));
string statusFull = System.IO.Path.GetFullPath(System.IO.Path.IsPathRooted(statusPath) ? statusPath : System.IO.Path.Combine(projectRoot, statusPath));
string assetsRoot = System.IO.Path.GetFullPath(Application.dataPath).Replace('\\', '/').TrimEnd('/') + "/";
if (outFull.Replace('\\', '/').StartsWith(assetsRoot, System.StringComparison.OrdinalIgnoreCase) || statusFull.Replace('\\', '/').StartsWith(assetsRoot, System.StringComparison.OrdinalIgnoreCase))
    return "output path must be outside Assets/: " + outFull;
System.IO.Directory.CreateDirectory(System.IO.Path.GetDirectoryName(outFull));
System.IO.Directory.CreateDirectory(System.IO.Path.GetDirectoryName(statusFull));
System.IO.File.AppendAllText(statusFull, System.DateTime.Now.ToString("s", inv) + " START " + scene.path + "\n");

// ---- helpers ----
var notMeasured = new System.Collections.Generic.List<string>();
string Q(string s)
{
    if (s == null) return "\"\"";
    var b = new System.Text.StringBuilder("\"");
    foreach (char ch in s)
    {
        if (ch == '"') b.Append("\\\"");
        else if (ch == '\\') b.Append("\\\\");
        else if (ch == '\n') b.Append("\\n");
        else if (ch == '\r') b.Append("\\r");
        else if (ch == '\t') b.Append("\\t");
        else if (ch < ' ') b.Append("\\u" + ((int)ch).ToString("x4"));
        else b.Append(ch);
    }
    return b.Append('"').ToString();
}
string Num(double d) { return d.ToString("0.#######", inv); }
bool Finite(double d) { return !double.IsNaN(d) && !double.IsInfinity(d); }
void NM(string field, string reason) { notMeasured.Add("{\"field\":" + Q(field) + ",\"reason\":" + Q(reason) + "}"); }
string SelectorJson(MonoBehaviour mb)   // what a selector OFFERS (read only, never applied): id, overrideToolConfig, the toolList entries with isActive
{
    string at = "tools[" + PathOf(mb.transform) + "].selector";
    try
    {
        using (var so = new SerializedObject(mb))
        {
            var list = so.FindProperty("toolList");
            if (list == null || !list.isArray) { NM(at, "no toolList array on " + mb.GetType().Name + ": offered tools not read"); return ""; }
            var named = new System.Collections.Generic.List<string>(); var raw = new System.Collections.Generic.List<string>();
            for (int i = 0; i < list.arraySize; i++)
            {
                var el = list.GetArrayElementAtIndex(i);
                var active = el.FindPropertyRelative("isActive"); var tt = el.FindPropertyRelative("toolType");
                if (active == null || tt == null || tt.propertyType != SerializedPropertyType.Enum || !active.boolValue) continue;
                if (tt.enumValueIndex >= 0 && tt.enumValueIndex < tt.enumNames.Length) named.Add(Q(tt.enumNames[tt.enumValueIndex]));
                else raw.Add(tt.intValue.ToString(inv));   // a value the tool enum has no name for: kept as the raw integer and flagged
            }
            if (raw.Count > 0) NM(at + ".offers_unnamed", raw.Count + " offered tool values have no name in the tool enum: written as raw integers");
            var idProp = so.FindProperty("id"); var overrideProp = so.FindProperty("overrideToolConfig");
            return "{\"id\":" + Q(idProp != null && idProp.propertyType == SerializedPropertyType.String ? idProp.stringValue : "")
                + ",\"override_tool_config\":" + (overrideProp != null && overrideProp.propertyType == SerializedPropertyType.Boolean && overrideProp.boolValue ? "true" : "false")
                + ",\"offers\":[" + string.Join(",", named.ToArray()) + "],\"offers_unnamed\":[" + string.Join(",", raw.ToArray()) + "]}";
        }
    }
    catch (System.Exception) { NM(at, "offered tools could not be read (serialization error)"); return ""; }
}
bool Over() { return clock.Elapsed.TotalSeconds > budgetSeconds; }
string PathOf(Transform t) { return t.parent == null ? t.name : PathOf(t.parent) + "/" + t.name; }
bool NameHas(string name, string[] parts) { string low = name.ToLowerInvariant(); foreach (var p in parts) if (low.Contains(p)) return true; return false; }
bool InScene(GameObject go) { return go.scene == scene; }
double Median(System.Collections.Generic.List<double> v) { var c = new System.Collections.Generic.List<double>(v); c.Sort(); int n = c.Count; return n % 2 == 1 ? c[n / 2] : 0.5 * (c[n / 2 - 1] + c[n / 2]); }
var usedNames = new System.Collections.Generic.Dictionary<string, UnityEngine.Object>();
var uniqueKeys = new System.Collections.Generic.Dictionary<UnityEngine.Object, string>();
string UniqueName(UnityEngine.Object o)
{
    string key;
    if (uniqueKeys.TryGetValue(o, out key)) return key;
    key = o.name;
    UnityEngine.Object other;
    if (usedNames.TryGetValue(key, out other) && other != o)
    {
        string ap = AssetDatabase.GetAssetPath(o);
        key = o.name + " [" + (string.IsNullOrEmpty(ap) ? "id" + o.GetInstanceID() : ap) + "]";
    }
    usedNames[key] = o;
    uniqueKeys[o] = key;
    return key;
}

// ---- stamp ----
string sceneSha;
using (var sha = System.Security.Cryptography.SHA256.Create())
    sceneSha = System.BitConverter.ToString(sha.ComputeHash(System.IO.File.ReadAllBytes(System.IO.Path.Combine(projectRoot, scene.path)))).Replace("-", "").ToLowerInvariant();
string stamp = System.DateTime.Now.ToString("yyyy-MM-ddTHH:mm:sszzz", inv);

// ---- pass 1: components by type name (rooms, doors, speakers, audio zones, interactions, tools, event targets) ----
const int RoleRoom = 1, RoleDoor = 2, RoleAudio = 4, RoleSpeaker = 8, RoleInteraction = 16, RoleProbeVolume = 32;
var roleOfName = new System.Collections.Generic.Dictionary<string, int>();
void AddRole(string[] names, int role) { foreach (var n in names) { int old; roleOfName.TryGetValue(n, out old); roleOfName[n] = old | role; } }
AddRole(roomTypeNames, RoleRoom); AddRole(doorTypeNames, RoleDoor); AddRole(audioZoneTypeNames, RoleAudio);
AddRole(speakerTypeNames, RoleSpeaker); AddRole(interactionTypeNames, RoleInteraction); AddRole(new string[] { "ProbeVolume" }, RoleProbeVolume);
var maskOfType = new System.Collections.Generic.Dictionary<System.Type, int>();
int MaskOf(System.Type t)
{
    int mask;
    if (maskOfType.TryGetValue(t, out mask)) return mask;
    mask = 0;
    for (var b = t; b != null && b != typeof(MonoBehaviour); b = b.BaseType) { int r; if (roleOfName.TryGetValue(b.Name, out r)) mask |= r; }
    maskOfType[t] = mask;
    return mask;
}
var roleHits = new System.Collections.Generic.Dictionary<int, System.Collections.Generic.List<MonoBehaviour>>();
foreach (int role in new int[] { RoleRoom, RoleDoor, RoleAudio, RoleSpeaker, RoleInteraction, RoleProbeVolume }) roleHits[role] = new System.Collections.Generic.List<MonoBehaviour>();
var toolRows = new System.Collections.Generic.List<string[]>();   // path, component type or prefab name, x, y, z, prefab name (empty if none), selector JSON (empty if none)
var toolSeen = new System.Collections.Generic.HashSet<int>();
var interactionTotalIds = new System.Collections.Generic.HashSet<int>();   // objects with an interaction component, active or not (counts.interactions_total)
var evFields = new System.Collections.Generic.Dictionary<System.Type, System.Reflection.FieldInfo[]>();
int evCalls = 0, evNoTarget = 0, evErrors = 0;
System.Reflection.FieldInfo[] FieldsOf(System.Type t)
{
    System.Reflection.FieldInfo[] found;
    if (evFields.TryGetValue(t, out found)) return found;
    var list = new System.Collections.Generic.List<System.Reflection.FieldInfo>();
    var flags = System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.DeclaredOnly;
    for (var b = t; b != null && b != typeof(MonoBehaviour) && b != typeof(object); b = b.BaseType)
        foreach (var fi in b.GetFields(flags))
            if (!fi.IsNotSerialized && (fi.IsPublic || fi.GetCustomAttributes(typeof(SerializeField), true).Length > 0)) list.Add(fi);
    found = list.ToArray();
    evFields[t] = found;
    return found;
}
void ScanEvents(object o, int depth)
{
    if (o == null || depth > 3) return;
    var ev = o as UnityEngine.Events.UnityEventBase;
    if (ev != null)
    {
        int n = ev.GetPersistentEventCount();
        evCalls += n;
        for (int i = 0; i < n; i++) if (ev.GetPersistentTarget(i) == null) evNoTarget++;
        return;
    }
    var t = o.GetType();
    if (t.IsPrimitive || t.IsEnum || t == typeof(string) || o is UnityEngine.Object) return;
    var list = o as System.Collections.IList;
    if (list != null) { int cap = System.Math.Min(list.Count, 512); for (int i = 0; i < cap; i++) ScanEvents(list[i], depth + 1); return; }
    if (!t.IsSerializable) return;
    foreach (var fi in FieldsOf(t)) ScanEvents(fi.GetValue(o), depth + 1);
}
bool eventScanComplete = true;
foreach (var mb in UnityEngine.Object.FindObjectsByType<MonoBehaviour>(FindObjectsInactive.Include, FindObjectsSortMode.None))
{
    if (mb == null || !InScene(mb.gameObject)) continue;   // a missing script is a fake null: skipped
    var type = mb.GetType();
    int mask = MaskOf(type);
    bool live = mb.enabled && mb.gameObject.activeInHierarchy;
    foreach (var kv in roleHits) if ((mask & kv.Key) != 0 && live) kv.Value.Add(mb);
    if ((mask & RoleInteraction) != 0) interactionTotalIds.Add(mb.gameObject.GetInstanceID());
    string toolType = null;
    foreach (var suffix in toolComponentSuffixes) if (type.Name.EndsWith(suffix)) toolType = type.Name;
    if (toolBaseTypeName.Length > 0)   // the base type chain, not the type name: a type that only ends like a tool (GrabbableSpawner) is none
        for (var bt = type; bt != null && bt != typeof(MonoBehaviour); bt = bt.BaseType) if (bt.Name == toolBaseTypeName) { toolType = type.Name; break; }
    if (System.Array.IndexOf(toolExtraTypeNames, type.Name) >= 0) toolType = type.Name;   // a tool outside the base class, named in the name block (README type)
    if (toolType != null && toolSeen.Add(mb.gameObject.GetInstanceID()))
    {
        var p = mb.transform.position;
        string pf = PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(mb.gameObject);
        var prefabRoot = PrefabUtility.GetNearestPrefabInstanceRoot(mb.gameObject);
        if (prefabRoot != null) toolSeen.Add(prefabRoot.GetInstanceID());   // the prefab loop below must not list the same placeholder a second time
        string selectorJson = "";
        if (System.Array.IndexOf(toolGenericTypeNames, toolType) >= 0) selectorJson = SelectorJson(mb);   // a selector offers tools and places none: no group
        toolRows.Add(new string[] { PathOf(mb.transform), toolType, Num(p.x), Num(p.y), Num(p.z), string.IsNullOrEmpty(pf) ? "" : System.IO.Path.GetFileNameWithoutExtension(pf), selectorJson });
    }
    if (Over()) { eventScanComplete = false; continue; }
    try { foreach (var fi in FieldsOf(type)) ScanEvents(fi.GetValue(mb), 1); }
    catch (System.Exception) { evErrors++; }
}
if (!eventScanComplete) NM("counts.event_targets_without_target", "time budget reached during the event scan: count is a lower bound");
if (evErrors > 0) NM("counts.event_targets_without_target", evErrors + " components could not be scanned (reflection error): count is a lower bound");
if (toolPrefabPrefixes.Length > 0)
    foreach (var go in UnityEngine.Object.FindObjectsByType<GameObject>(FindObjectsInactive.Include, FindObjectsSortMode.None))
    {
        if (!InScene(go) || !PrefabUtility.IsAnyPrefabInstanceRoot(go)) continue;
        var src = PrefabUtility.GetCorrespondingObjectFromSource(go);
        if (src == null) continue;
        foreach (var prefix in toolPrefabPrefixes)
            if (src.name.StartsWith(prefix) && toolSeen.Add(go.GetInstanceID()))
            {
                var p = go.transform.position;
                toolRows.Add(new string[] { PathOf(go.transform), src.name, Num(p.x), Num(p.y), Num(p.z), src.name, "" });
            }
    }
{
    var sk = new string[toolRows.Count]; for (int i = 0; i < sk.Length; i++) sk[i] = toolRows[i][0];
    var sa = toolRows.ToArray(); System.Array.Sort(sk, sa, System.StringComparer.Ordinal); toolRows = new System.Collections.Generic.List<string[]>(sa);
}

// ---- counts ----
int CountObjects(System.Collections.Generic.List<MonoBehaviour> hits)
{
    var ids = new System.Collections.Generic.HashSet<int>();
    foreach (var h in hits) ids.Add(h.gameObject.GetInstanceID());
    return ids.Count;
}
int cSkybox = RenderSettings.skybox != null ? 1 : 0;
int cOcean = -1;
if (oceanNameParts.Length > 0)
{
    cOcean = 0;
    foreach (var go in UnityEngine.Object.FindObjectsByType<GameObject>(FindObjectsInactive.Include, FindObjectsSortMode.None))
        if (InScene(go) && NameHas(go.name, oceanNameParts) && (go.transform.parent == null || !NameHas(go.transform.parent.name, oceanNameParts))) cOcean++;
}
else NM("counts.ocean", "no ocean name parts in the name block");
int cReflection = 0;
foreach (var rp in UnityEngine.Object.FindObjectsByType<ReflectionProbe>(FindObjectsInactive.Include, FindObjectsSortMode.None))
    if (InScene(rp.gameObject) && rp.enabled && rp.gameObject.activeInHierarchy) cReflection++;
int cLightProbes = 0;
foreach (var lp in UnityEngine.Object.FindObjectsByType<LightProbeGroup>(FindObjectsInactive.Include, FindObjectsSortMode.None))
    if (InScene(lp.gameObject) && lp.enabled && lp.gameObject.activeInHierarchy) cLightProbes++;
cLightProbes += CountObjects(roleHits[RoleProbeVolume]);
int bakedProbePositions = LightmapSettings.lightProbes != null ? LightmapSettings.lightProbes.count : 0;
int cAudio = audioZoneTypeNames.Length > 0 ? CountObjects(roleHits[RoleAudio]) : -1;
int cSpeakers = speakerTypeNames.Length > 0 ? CountObjects(roleHits[RoleSpeaker]) : -1;
int cInteractions = interactionTypeNames.Length > 0 ? CountObjects(roleHits[RoleInteraction]) : -1;   // enabled and active components only
int cInteractionsTotal = interactionTypeNames.Length > 0 ? interactionTotalIds.Count : -1;              // all, inactive ones included
if (cAudio < 0) NM("counts.audio_zones", "no audio zone type names in the name block");
if (cSpeakers < 0) NM("counts.speakers", "no speaker type names in the name block");
if (cInteractions < 0) NM("counts.interactions", "no interaction type names in the name block");

// ---- rooms: one entry per room object (or per group), doors, speakers and tools assigned by the room box ----
var roomNames = new System.Collections.Generic.List<string>();
var roomBreakout = new System.Collections.Generic.List<int>();
var volRoom = new System.Collections.Generic.List<int>();            // flat list of room boxes: owning room index,
var volT = new System.Collections.Generic.List<Transform>();         // transform of the box (null = world space),
var volC = new System.Collections.Generic.List<Vector3>();           // centre and
var volH = new System.Collections.Generic.List<Vector3>();           // half size
var roomHasBox = new System.Collections.Generic.List<bool>();
var roomDoors = new System.Collections.Generic.List<int>();
var roomSpeakers = new System.Collections.Generic.List<int>();
var roomTools = new System.Collections.Generic.List<int>();
var roomIndexOfKey = new System.Collections.Generic.Dictionary<string, int>();
string PropString(SerializedObject so, string prop)
{
    var sp = string.IsNullOrEmpty(prop) ? null : so.FindProperty(prop);
    return (sp != null && sp.propertyType == SerializedPropertyType.String) ? sp.stringValue : "";
}
if (roomTypeNames.Length > 0)
{
    var ordered = new System.Collections.Generic.List<MonoBehaviour>(roleHits[RoleRoom]);
    var ok = new string[ordered.Count]; for (int i = 0; i < ok.Length; i++) ok[i] = PathOf(ordered[i].transform);
    var oa = ordered.ToArray(); System.Array.Sort(ok, oa, System.StringComparer.Ordinal); ordered = new System.Collections.Generic.List<MonoBehaviour>(oa);
    foreach (var rc in ordered)
    {
        using (var so = new SerializedObject(rc))
        {
            bool skip = false;
            foreach (var rule in roomSkipWhen)
            {
                int eq = rule.IndexOf('=');
                if (eq < 1) continue;
                var sp = so.FindProperty(rule.Substring(0, eq));
                if (sp != null && sp.propertyType == SerializedPropertyType.Enum && sp.enumValueIndex >= 0 && sp.enumValueIndex < sp.enumNames.Length
                    && string.Equals(sp.enumNames[sp.enumValueIndex], rule.Substring(eq + 1), System.StringComparison.OrdinalIgnoreCase)) skip = true;
            }
            if (skip) continue;
            string name = rc.gameObject.name;
            foreach (var prop in roomNameProps)
                foreach (var child in rc.GetComponentsInChildren<MonoBehaviour>(true))
                {
                    if (child == null) continue;
                    using (var cso = new SerializedObject(child)) { string v = PropString(cso, prop); if (v.Length > 0) { name = v; break; } }
                }
            string group = PropString(so, roomGroupProp);
            if (group.Length > 0) name = group;   // zones of one group are one room: it is named by the group value, not by the first zone object
            string key = group.Length > 0 ? "group:" + group : "path:" + PathOf(rc.transform);
            int index;
            if (!roomIndexOfKey.TryGetValue(key, out index))
            {
                index = roomNames.Count;
                roomIndexOfKey[key] = index;
                roomNames.Add(name); roomBreakout.Add(-1); roomHasBox.Add(false);
                roomDoors.Add(0); roomSpeakers.Add(0); roomTools.Add(0);
            }
            var bp = string.IsNullOrEmpty(roomBreakoutProp) ? null : so.FindProperty(roomBreakoutProp);
            if (bp != null && bp.propertyType == SerializedPropertyType.Boolean) roomBreakout[index] = System.Math.Max(roomBreakout[index], bp.boolValue ? 1 : 0);
            var cp = string.IsNullOrEmpty(roomCenterProp) ? null : so.FindProperty(roomCenterProp);
            var zp = string.IsNullOrEmpty(roomSizeProp) ? null : so.FindProperty(roomSizeProp);
            if (cp != null && zp != null && cp.propertyType == SerializedPropertyType.Vector3 && zp.propertyType == SerializedPropertyType.Vector3)
            {
                volRoom.Add(index); volT.Add(rc.transform); volC.Add(cp.vector3Value); volH.Add(zp.vector3Value * 0.5f);
                roomHasBox[index] = true;
            }
            else
            {
                bool any = false; Bounds hull = new Bounds();
                foreach (var col in rc.GetComponentsInChildren<Collider>(true))
                { if (col == null) continue; if (!any) { hull = col.bounds; any = true; } else hull.Encapsulate(col.bounds); }
                if (!any)
                    foreach (var rend in rc.GetComponentsInChildren<Renderer>(true))
                    { if (rend == null) continue; if (!any) { hull = rend.bounds; any = true; } else hull.Encapsulate(rend.bounds); }
                if (any) { volRoom.Add(index); volT.Add(null); volC.Add(hull.center); volH.Add(hull.extents); roomHasBox[index] = true; }
            }
        }
    }
}
int RoomAt(Vector3 world)
{
    int best = -1; double bestVolume = double.MaxValue;
    for (int i = 0; i < volRoom.Count; i++)
    {
        Transform vt = volT[i]; Vector3 vc = volC[i], vh = volH[i];
        Vector3 local = vt == null ? world - vc : vt.InverseTransformPoint(world) - vc;
        if (Mathf.Abs(local.x) > vh.x || Mathf.Abs(local.y) > vh.y || Mathf.Abs(local.z) > vh.z) continue;
        Vector3 sc = vt == null ? Vector3.one : vt.lossyScale;
        double volume = System.Math.Abs(8.0 * vh.x * vh.y * vh.z * sc.x * sc.y * sc.z);
        if (volume < bestVolume) { bestVolume = volume; best = volRoom[i]; }
    }
    return best;
}
if (roomNames.Count > 0)
{
    foreach (var d in roleHits[RoleDoor]) { int r = RoomAt(d.transform.position); if (r >= 0) roomDoors[r]++; }
    foreach (var s in roleHits[RoleSpeaker]) { int r = RoomAt(s.transform.position); if (r >= 0) roomSpeakers[r]++; }
    foreach (var t in toolRows) { int r = RoomAt(new Vector3(float.Parse(t[2], inv), float.Parse(t[3], inv), float.Parse(t[4], inv))); if (r >= 0) roomTools[r]++; }
}

// ---- pass 2: renderers, materials, meshes ----
var lodSkip = new System.Collections.Generic.HashSet<Renderer>();
foreach (var lg in UnityEngine.Object.FindObjectsByType<LODGroup>(FindObjectsInactive.Include, FindObjectsSortMode.None))
{
    var levels = lg.GetLODs();
    for (int i = 1; i < levels.Length; i++) foreach (var lr in levels[i].renderers) if (lr != null) lodSkip.Add(lr);
}
var mVerts = new System.Collections.Generic.Dictionary<Mesh, Vector3[]>();
var mUv1 = new System.Collections.Generic.Dictionary<Mesh, Vector2[]>();
var mTris = new System.Collections.Generic.Dictionary<Mesh, int[][]>();
var mUv0Area = new System.Collections.Generic.Dictionary<Mesh, double[]>();
var mLmArea = new System.Collections.Generic.Dictionary<Mesh, double[]>();   // per submesh: a statically batched renderer owns a range of a shared mesh
var meshUnreadable = new System.Collections.Generic.Dictionary<Mesh, string>();
double TriArea2D(Vector2 a, Vector2 b, Vector2 c) { return 0.5 * System.Math.Abs((double)((b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x))); }
bool ReadMesh(Mesh m)
{
    if (mVerts.ContainsKey(m)) return true;
    if (meshUnreadable.ContainsKey(m)) return false;
    var vs = new System.Collections.Generic.List<Vector3>(); m.GetVertices(vs);
    if (m.vertexCount > 0 && vs.Count == 0) { meshUnreadable[m] = "mesh data not readable (isReadable=" + m.isReadable + ")"; return false; }
    var u0 = new System.Collections.Generic.List<Vector2>(); var u1 = new System.Collections.Generic.List<Vector2>();
    if (m.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.TexCoord0)) m.GetUVs(0, u0);
    if (m.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.TexCoord1)) m.GetUVs(1, u1);
    var tris = new int[m.subMeshCount][];
    var uv0Area = new double[m.subMeshCount];
    var lmArea = new double[m.subMeshCount];
    var lmUv = u1.Count == vs.Count && u1.Count > 0 ? u1 : u0;
    for (int s = 0; s < m.subMeshCount; s++)
    {
        tris[s] = m.GetTopology(s) == MeshTopology.Triangles ? m.GetTriangles(s) : new int[0];
        for (int i = 0; i + 2 < tris[s].Length; i += 3)
        {
            int a = tris[s][i], b = tris[s][i + 1], c = tris[s][i + 2];
            if (u0.Count == vs.Count && u0.Count > 0) uv0Area[s] += TriArea2D(u0[a], u0[b], u0[c]);
            if (lmUv.Count == vs.Count && lmUv.Count > 0) lmArea[s] += TriArea2D(lmUv[a], lmUv[b], lmUv[c]);
        }
    }
    mVerts[m] = vs.ToArray(); mTris[m] = tris; mUv0Area[m] = uv0Area; mLmArea[m] = lmArea;
    if (u1.Count == vs.Count && u1.Count > 0) mUv1[m] = u1.ToArray();
    return true;
}
string TexName(Texture t) { string ap = AssetDatabase.GetAssetPath(t); return string.IsNullOrEmpty(ap) ? t.name : System.IO.Path.GetFileName(ap); }
Texture FirstTexture(Material m, string[] props, out string usedProp)
{
    foreach (var p in props)
        if (m.HasProperty(p)) { var t = m.GetTexture(p); if (t != null) { usedProp = p; return t; } }
    usedProp = null;
    return null;
}
string[] mainProps = new string[] { "_BaseMap", "_MainTex" };
var rendererRows = new System.Collections.Generic.List<string>();
var materialsUsed = new System.Collections.Generic.List<Material>();
var materialSeen = new System.Collections.Generic.HashSet<Material>();
var tilesOfMaterial = new System.Collections.Generic.Dictionary<Material, System.Collections.Generic.List<double>>();
var meshesUsed = new System.Collections.Generic.List<Mesh>();
var meshSeen = new System.Collections.Generic.HashSet<Mesh>();
long triangles = 0;
int meshRendererCount = 0, skinnedCount = 0, otherRendererCount = 0, skippedByCaller = 0, rowsWithoutTile = 0, rowsNoTexture = 0, rowsUnknownBase = 0, staticRows = 0, staticWithoutLightmap = 0, lightmapUnmeasured = 0;
bool complete = true;
var rendererList = new System.Collections.Generic.List<Renderer>();
foreach (var r in UnityEngine.Object.FindObjectsByType<Renderer>(FindObjectsInactive.Include, FindObjectsSortMode.None))
    if (r != null && InScene(r.gameObject) && r.enabled && r.gameObject.activeInHierarchy && !lodSkip.Contains(r)) rendererList.Add(r);
{
    var rk = new string[rendererList.Count]; for (int i = 0; i < rk.Length; i++) rk[i] = PathOf(rendererList[i].transform);
    var ra = rendererList.ToArray(); System.Array.Sort(rk, ra, System.StringComparer.Ordinal); rendererList = new System.Collections.Generic.List<Renderer>(ra);
}
foreach (var r in rendererList)
{
    Mesh mesh = null;
    var smr = r as SkinnedMeshRenderer;
    if (smr != null) { mesh = smr.sharedMesh; skinnedCount++; }
    else if (r is MeshRenderer) { MeshFilter mf; if (r.TryGetComponent<MeshFilter>(out mf)) mesh = mf.sharedMesh; meshRendererCount++; }
    else { otherRendererCount++; continue; }
    string rpath = PathOf(r.transform);
    if (mesh == null) { NM("renderers[" + rpath + "]", "renderer without mesh"); continue; }
    // own submesh range: a statically batched renderer shares one Combined Mesh with others and owns only the range m_StaticBatchInfo names
    int firstSub = 0, subCount = mesh.subMeshCount;
    if (smr == null)
        using (var bso = new SerializedObject(r))   // read only, never applied
        {
            var bf = bso.FindProperty("m_StaticBatchInfo.firstSubMesh"); var bc = bso.FindProperty("m_StaticBatchInfo.subMeshCount");
            if (bf != null && bc != null && bf.propertyType == SerializedPropertyType.Integer && bc.propertyType == SerializedPropertyType.Integer && bc.intValue > 0)
            {
                if (bf.intValue >= 0 && bf.intValue + bc.intValue <= mesh.subMeshCount) { firstSub = bf.intValue; subCount = bc.intValue; }
                else NM("renderers[" + rpath + "]", "m_StaticBatchInfo range lies outside the mesh: the whole mesh is measured");
            }
        }
    for (int s = firstSub; s < firstSub + subCount; s++)
        if (mesh.GetTopology(s) == MeshTopology.Triangles) triangles += mesh.GetIndexCount(s) / 3;
        else if (mesh.GetTopology(s) == MeshTopology.Quads) triangles += mesh.GetIndexCount(s) / 2;
    if (smr != null) continue;   // skinned: counted in the triangles only, no row (bind pose is no world surface)
    bool skipped = false;
    foreach (var part in skipRendererPathParts) if (part.Length > 0 && rpath.Contains(part)) skipped = true;
    if (skipped) { skippedByCaller++; continue; }
    var mats = r.sharedMaterials;
    bool haveGeo = !Over() && ReadMesh(mesh);
    if (!haveGeo) complete = complete && meshUnreadable.ContainsKey(mesh);
    double[] worldArea = null; double worldAll = 0;
    if (haveGeo)
    {
        var dv = mVerts[mesh]; var dt = mTris[mesh];
        var m4 = r.localToWorldMatrix;
        worldArea = new double[dt.Length];
        for (int s = firstSub; s < firstSub + subCount; s++)
            for (int i = 0; i + 2 < dt[s].Length; i += 3)
            {
                Vector3 a = m4.MultiplyPoint3x4(dv[dt[s][i]]), b = m4.MultiplyPoint3x4(dv[dt[s][i + 1]]), c = m4.MultiplyPoint3x4(dv[dt[s][i + 2]]);
                worldArea[s] += 0.5 * Vector3.Cross(b - a, c - a).magnitude;
            }
        foreach (var wa in worldArea) worldAll += wa;   // zero outside the own range
    }
    var flags = GameObjectUtility.GetStaticEditorFlags(r.gameObject);
    bool batching = (flags & StaticEditorFlags.BatchingStatic) != 0;
    bool contributeGI = (flags & StaticEditorFlags.ContributeGI) != 0;
    bool isStatic = batching || contributeGI;
    string prefabPath = PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(r.gameObject);
    string meshKey = UniqueName(mesh);
    if (meshSeen.Add(mesh)) meshesUsed.Add(mesh);
    double lightmapTexel = -1; bool lightmapMeasured = false;
    double lmOwn = 0;
    if (haveGeo) for (int s = firstSub; s < firstSub + subCount; s++) lmOwn += mLmArea[mesh][s];
    if (isStatic) staticRows++;
    if (contributeGI)
    {
        var maps = LightmapSettings.lightmaps;
        int li = r.lightmapIndex;
        if (li < 0 || li == 65534 || li == 65535) { lightmapTexel = 0; lightmapMeasured = true; staticWithoutLightmap++; }   // 0 only if the renderer truly has no lightmap
        else if (li < maps.Length && haveGeo && maps[li].lightmapColor != null && worldAll > 1e-12 && lmOwn > 1e-12)
        {
            var tex = maps[li].lightmapColor; var so = r.lightmapScaleOffset;
            lightmapTexel = System.Math.Sqrt(lmOwn * so.x * so.y * tex.width * tex.height / worldAll);
            lightmapMeasured = Finite(lightmapTexel);
        }
        if (!lightmapMeasured) lightmapUnmeasured++;   // a lightmap is assigned but the density is not measurable: no value, never 0
    }
    for (int slot = 0; slot < mats.Length && slot < subCount; slot++)
    {
        int subIdx = firstSub + slot;
        var mat = mats[slot];
        string rowName = slot == 0 ? rpath : rpath + "#" + slot;
        if (mat == null) { NM("renderers[" + rowName + "]", "slot without material"); continue; }
        if (materialSeen.Add(mat)) materialsUsed.Add(mat);
        string mainProp; var mainTex = FirstTexture(mat, mainProps, out mainProp);
        string scaleProp = mainProp;
        if (scaleProp == null) foreach (var p in mainProps) if (mat.HasProperty(p)) { scaleProp = p; break; }
        double tile = -1, texPx = -1;
        if (haveGeo && worldArea[subIdx] > 1e-12 && mUv0Area[mesh][subIdx] > 1e-12 && scaleProp != null)
        {
            Vector2 sc = mat.GetTextureScale(scaleProp);
            double tiling = System.Math.Sqrt(System.Math.Abs((double)sc.x * sc.y));
            if (tiling > 1e-6) tile = System.Math.Sqrt(worldArea[subIdx] / mUv0Area[mesh][subIdx]) / tiling;
        }
        if (mainTex != null) texPx = System.Math.Sqrt((double)mainTex.width * mainTex.height);
        if (!Finite(tile) || tile <= 0) { tile = -1; rowsWithoutTile++; }
        if (tile > 0) { System.Collections.Generic.List<double> tl; if (!tilesOfMaterial.TryGetValue(mat, out tl)) tilesOfMaterial[mat] = tl = new System.Collections.Generic.List<double>(); tl.Add(tile); }
        string texState = "none";   // none: the material has no texture at all (flat colour); unknown_base: it has textures but no _BaseMap or _MainTex
        if (mainTex != null) texState = "textured";
        else foreach (int tid in mat.GetTexturePropertyNameIDs()) if (mat.GetTexture(tid) != null) { texState = "unknown_base"; break; }
        if (texState == "none") rowsNoTexture++; else if (texState == "unknown_base") rowsUnknownBase++;
        var row = new System.Text.StringBuilder("{\"name\":" + Q(rowName) + ",\"material\":" + Q(UniqueName(mat)) + ",\"mesh\":" + Q(meshKey) + ",\"prefab\":" + Q(prefabPath == null ? "" : prefabPath));
        row.Append(",\"static\":" + (isStatic ? "true" : "false") + ",\"batching_static\":" + (batching ? "true" : "false") + ",\"contribute_gi\":" + (contributeGI ? "true" : "false") + ",\"texture_state\":\"" + texState + "\"");
        if (tile > 0) row.Append(",\"uv_tile_m\":" + Num(tile));
        if (texPx > 0) row.Append(",\"texture_px\":" + Num(texPx) + ",\"texture_w_px\":" + mainTex.width + ",\"texture_h_px\":" + mainTex.height);
        if (lightmapMeasured) row.Append(",\"lightmap_texel_per_m\":" + Num(lightmapTexel));
        double head; if (declaredHeadDistanceM.TryGetValue(rowName, out head) && head > 0) row.Append(",\"kopfabstand_m\":" + Num(head));
        string klass; if (declaredClass.TryGetValue(rowName, out klass) && klass.IndexOf('|') > 0) row.Append(",\"klasse\":" + Q(klass.Substring(0, klass.IndexOf('|')).Trim()) + ",\"klasse_zitat\":" + Q(klass.Substring(klass.IndexOf('|') + 1).Trim()));
        row.Append("}");
        rendererRows.Add(row.ToString());
    }
}
if (rowsWithoutTile > 0) NM("renderers[].uv_tile_m", rowsWithoutTile + " renderer rows without value (mesh not readable, no UV0, no area or time budget reached)");
if (rowsNoTexture + rowsUnknownBase > 0) NM("renderers[].texture_px", rowsNoTexture + " renderer rows of materials without any texture (texture_state none: flat colour, no finding), " + rowsUnknownBase + " rows of materials with textures but no _BaseMap or _MainTex (texture_state unknown_base)");
if (staticRows > 0) NM("renderers[].lightmap_texel_per_m", "written only for renderers with Contribute GI; 0 only if the renderer has no lightmap (lightmapIndex < 0 or 65534/65535); " + lightmapUnmeasured + " Contribute GI renderers without a value (lightmap assigned but not measurable): not measured, not 'no lightmap'");
if (skinnedCount > 0) NM("renderers", skinnedCount + " skinned mesh renderers: counted in render.triangles, not listed (no world surface of the bind pose)");
if (otherRendererCount > 0) NM("renderers", otherRendererCount + " renderers of other types (particles, lines, sprites): not listed");
foreach (var kv in meshUnreadable) NM("meshes[" + kv.Key.name + "]", kv.Value);

// ---- materials ----
var materialRows = new System.Collections.Generic.List<string>();
int tileDerived = 0, tileDeclared = 0, tileMissing = 0, sourceDeclared = 0;
foreach (var mat in materialsUsed)
{
    string mkey = UniqueName(mat), unused;
    var mapRows = new System.Collections.Generic.List<string>();
    var tAlbedo = FirstTexture(mat, new string[] { "_BaseMap", "_MainTex" }, out unused);
    var tMetal = FirstTexture(mat, new string[] { "_MetallicGlossMap" }, out unused);
    var tOcc = FirstTexture(mat, new string[] { "_OcclusionMap" }, out unused);
    var tNormal = FirstTexture(mat, new string[] { "_BumpMap" }, out unused);
    var tEmission = FirstTexture(mat, new string[] { "_EmissionMap" }, out unused);
    bool aoBaked = declaredAoInAlbedo.Contains(mat.name);
    if (tAlbedo != null) mapRows.Add("\"albedo\":" + Q(TexName(tAlbedo)));
    if (tMetal != null) mapRows.Add("\"metallic_smoothness\":" + Q(TexName(tMetal)));
    if (tOcc != null) mapRows.Add("\"occlusion\":" + Q(TexName(tOcc)));
    if (tNormal != null) mapRows.Add("\"normal\":" + Q(TexName(tNormal)));
    if (tEmission != null) mapRows.Add("\"emission\":" + Q(TexName(tEmission)));
    var row = new System.Text.StringBuilder("{\"name\":" + Q(mkey) + ",\"maps\":{" + string.Join(",", mapRows) + "}");
    row.Append(",\"shader\":" + Q(mat.shader != null ? mat.shader.name : ""));
    if (aoBaked) row.Append(",\"ao_in_albedo\":true");
    if (mat.HasProperty("_EmissionColor"))
        row.Append(",\"emissive\":" + (mat.IsKeywordEnabled("_EMISSION") && mat.GetColor("_EmissionColor").maxColorComponent > 0f ? "true" : "false"));
    double declared; System.Collections.Generic.List<double> tiles;
    if (declaredTileSizeM.TryGetValue(mat.name, out declared) && declared > 0) { row.Append(",\"tile_size_m\":" + Num(declared) + ",\"tile_size_origin\":\"declared\",\"tile_size_source\":\"declared\""); tileDeclared++; }
    else if (tilesOfMaterial.TryGetValue(mat, out tiles) && tiles.Count >= 2) { row.Append(",\"tile_size_m\":" + Num(Median(tiles)) + ",\"tile_size_origin\":\"derived\",\"tile_size_source\":\"median of " + tiles.Count + " renderer rows (consistency, not real size)\""); tileDerived++; }
    else tileMissing++;
    string quelle; if (declaredSource.TryGetValue(mat.name, out quelle) && quelle.Trim().Length > 0) { row.Append(",\"quelle\":" + Q(quelle.Trim())); sourceDeclared++; }
    row.Append("}");
    materialRows.Add(row.ToString());
}
if (tileMissing > 0) NM("materials[].tile_size_m", tileMissing + " materials without tile size (not declared, fewer than 2 renderer rows): realscale reports not verified");
if (materialsUsed.Count - sourceDeclared > 0) NM("materials[].quelle", (materialsUsed.Count - sourceDeclared) + " materials without a declared source: sources reports FAIL");
NM("materials[].ao_in_albedo", "not measurable from the editor; written as true only for materials named in declaredAoInAlbedo, otherwise the gate needs an occlusion map");

// ---- meshes: UV channels, UV1 overlap and margin (raster) ----
const int Grid = 512, MarginCap = 6;
var grid = new int[Grid * Grid];
int FindRoot(int[] parent, int x) { while (parent[x] != x) { parent[x] = parent[parent[x]]; x = parent[x]; } return x; }
double[] Uv1Stats(Vector2[] uv, int[][] tris)   // returns overlap ratio, margin in px, 1 when the margin hit the cap
{
    System.Array.Clear(grid, 0, grid.Length);
    var canon = new System.Collections.Generic.Dictionary<long, int>();
    var cid = new int[uv.Length];
    for (int i = 0; i < uv.Length; i++)
    {
        long key = ((long)Mathf.RoundToInt(uv[i].x * 8192f) << 32) + (long)(uint)Mathf.RoundToInt(uv[i].y * 8192f);
        int id; if (!canon.TryGetValue(key, out id)) { id = canon.Count; canon[key] = id; }
        cid[i] = id;
    }
    var parent = new int[canon.Count]; for (int i = 0; i < parent.Length; i++) parent[i] = i;
    foreach (var t in tris)
        for (int i = 0; i + 2 < t.Length; i += 3)
        { parent[FindRoot(parent, cid[t[i]])] = FindRoot(parent, cid[t[i + 1]]); parent[FindRoot(parent, cid[t[i + 1]])] = FindRoot(parent, cid[t[i + 2]]); }
    long covered = 0, overlapped = 0;
    foreach (var t in tris)
        for (int i = 0; i + 2 < t.Length; i += 3)
        {
            Vector2 a = uv[t[i]] * Grid, b = uv[t[i + 1]] * Grid, c = uv[t[i + 2]] * Grid;
            float area = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
            if (Mathf.Abs(area) < 1e-9f) continue;
            float sgn = area > 0 ? 1f : -1f; int island = FindRoot(parent, cid[t[i]]) + 1;
            int x0 = Mathf.Max(0, Mathf.FloorToInt(Mathf.Min(a.x, Mathf.Min(b.x, c.x)))), x1 = Mathf.Min(Grid - 1, Mathf.CeilToInt(Mathf.Max(a.x, Mathf.Max(b.x, c.x))));
            int y0 = Mathf.Max(0, Mathf.FloorToInt(Mathf.Min(a.y, Mathf.Min(b.y, c.y)))), y1 = Mathf.Min(Grid - 1, Mathf.CeilToInt(Mathf.Max(a.y, Mathf.Max(b.y, c.y))));
            for (int y = y0; y <= y1; y++)
                for (int x = x0; x <= x1; x++)
                {
                    float px = x + 0.5f, py = y + 0.5f;
                    float w0 = ((b.x - px) * (c.y - py) - (b.y - py) * (c.x - px)) * sgn;
                    float w1 = ((c.x - px) * (a.y - py) - (c.y - py) * (a.x - px)) * sgn;
                    float w2 = ((a.x - px) * (b.y - py) - (a.y - py) * (b.x - px)) * sgn;
                    if (w0 <= 0 || w1 <= 0 || w2 <= 0) continue;
                    int g = grid[y * Grid + x];
                    if (g == 0) { grid[y * Grid + x] = island; covered++; }
                    else if (g > 0) { grid[y * Grid + x] = -1; overlapped++; }
                }
        }
    int best = MarginCap + 1;
    for (int y = 0; y < Grid && best > 1; y++)
        for (int x = 0; x < Grid && best > 1; x++)
        {
            int g = grid[y * Grid + x];
            if (g <= 0) continue;
            bool boundary = false;
            for (int dy = -1; dy <= 1 && !boundary; dy++)
                for (int dx = -1; dx <= 1; dx++)
                { int nx = x + dx, ny = y + dy; if (nx < 0 || ny < 0 || nx >= Grid || ny >= Grid || grid[ny * Grid + nx] != g) { boundary = true; break; } }
            if (!boundary) continue;
            for (int r = 1; r < best; r++)
            {
                bool hit = false;
                for (int dy = -r; dy <= r && !hit; dy++)
                {
                    int step = (dy == -r || dy == r) ? 1 : 2 * r;
                    for (int dx = -r; dx <= r; dx += step)
                    { int nx = x + dx, ny = y + dy; if (nx < 0 || ny < 0 || nx >= Grid || ny >= Grid) continue; int o = grid[ny * Grid + nx]; if (o != 0 && o != g) { hit = true; break; } }
                }
                if (hit) { best = r; break; }
            }
        }
    return new double[] { covered > 0 ? (double)overlapped / covered : 0.0, best - 1, best > MarginCap ? 1.0 : 0.0 };
}
var meshRows = new System.Collections.Generic.List<string>();
int uv1Skipped = 0;
{
    var mk = new string[meshesUsed.Count]; for (int i = 0; i < mk.Length; i++) mk[i] = UniqueName(meshesUsed[i]);
    var ma = meshesUsed.ToArray(); System.Array.Sort(mk, ma, System.StringComparer.Ordinal); meshesUsed = new System.Collections.Generic.List<Mesh>(ma);
}
foreach (var m in meshesUsed)
{
    int channels = 0;
    for (int i = 0; i < 8; i++) if (m.HasVertexAttribute((UnityEngine.Rendering.VertexAttribute)((int)UnityEngine.Rendering.VertexAttribute.TexCoord0 + i))) channels++;
    var row = new System.Text.StringBuilder("{\"name\":" + Q(UniqueName(m)) + ",\"uv_channels\":" + channels);
    if (channels == 2)
    {
        if (!Over() && ReadMesh(m) && mUv1.ContainsKey(m))
        {
            var st = Uv1Stats(mUv1[m], mTris[m]);
            row.Append(",\"uv1_overlap_ratio\":" + Num(st[0]) + ",\"uv1_margin_px\":" + Num(st[1]));
            if (st[2] > 0) row.Append(",\"uv1_margin_capped\":true");
        }
        else uv1Skipped++;
    }
    row.Append("}");
    meshRows.Add(row.ToString());
}
if (uv1Skipped > 0) { complete = false; NM("meshes[].uv1_overlap_ratio", uv1Skipped + " meshes with two UV channels not measured (mesh not readable or time budget reached); uv1_margin_px likewise"); }
NM("meshes[].uv1_margin_px", "measured on a " + Grid + " x " + Grid + " raster of UV1, Chebyshev distance of island pixels minus 1, capped at " + MarginCap + " (uv1_margin_capped:true)");

// ---- render budget ----
var seenObjects = new System.Collections.Generic.HashSet<UnityEngine.Object>();
long memoryBytes = 0;
void AddMemory(UnityEngine.Object o) { if (o != null && seenObjects.Add(o)) memoryBytes += UnityEngine.Profiling.Profiler.GetRuntimeMemorySizeLong(o); }
foreach (var mat in materialsUsed)
    foreach (int id in mat.GetTexturePropertyNameIDs()) AddMemory(mat.GetTexture(id));
foreach (var m in meshesUsed) AddMemory(m);
foreach (var ld in LightmapSettings.lightmaps) { AddMemory(ld.lightmapColor); AddMemory(ld.lightmapDir); AddMemory(ld.shadowMask); }
double memoryMb = memoryBytes / 1048576.0;
NM("render.draw_calls", "the editor frame statistics (UnityStats) of an edit-mode session without a Game view frame are not a measurement: draw calls not measured");
if (memoryMb <= 0) NM("render.memory_mb", "runtime memory of the scene textures and meshes is 0: not measured");
if (triangles < 1) NM("render.triangles", "no triangles found");

// ---- write ----
var json = new System.Text.StringBuilder();
json.Append("{\"schema\":\"raum-scene-audit/1\",\n");
json.Append("\"szene\":" + Q(scene.path) + ",\n\"szene_sha256\":" + Q(sceneSha) + ",\n\"zeit\":" + Q(stamp) + ",\n");
var countParts = new System.Collections.Generic.List<string>();
countParts.Add("\"skybox\":" + cSkybox);
if (cOcean >= 0) countParts.Add("\"ocean\":" + cOcean);
countParts.Add("\"reflection_probes\":" + cReflection);
countParts.Add("\"light_probes\":" + cLightProbes);
if (cAudio >= 0) countParts.Add("\"audio_zones\":" + cAudio);
if (cSpeakers >= 0) countParts.Add("\"speakers\":" + cSpeakers);
if (cInteractions >= 0) countParts.Add("\"interactions\":" + cInteractions + ",\"interactions_total\":" + cInteractionsTotal);
countParts.Add("\"event_targets_without_target\":" + evNoTarget);
json.Append("\"counts\":{" + string.Join(",", countParts) + "},\n");
if (roomTypeNames.Length > 0)
{
    var roomRows = new System.Collections.Generic.List<string>();
    for (int i = 0; i < roomNames.Count; i++)
    {
        var row = new System.Text.StringBuilder("{\"name\":" + Q(roomNames[i]));
        if (roomHasBox[i]) row.Append(",\"doors\":" + roomDoors[i]);
        if (roomBreakout[i] >= 0) row.Append(",\"breakout_room\":" + (roomBreakout[i] == 1 ? "true" : "false"));
        if (roomHasBox[i]) row.Append(",\"tools\":" + roomTools[i] + ",\"speakers\":" + roomSpeakers[i]);
        row.Append("}");
        roomRows.Add(row.ToString());
        if (!roomHasBox[i]) NM("rooms[" + roomNames[i] + "]", "room has no box or collider: doors, tools and speakers not assigned");
        if (roomBreakout[i] < 0) NM("rooms[" + roomNames[i] + "].breakout_room", "no breakout property in the name block or on the component");
    }
    json.Append("\"rooms\":[\n" + string.Join(",\n", roomRows) + "\n],\n");
}
else NM("rooms", "no room type names in the name block: room list not measured");
if (toolPrefabPrefixes.Length + toolComponentSuffixes.Length + toolExtraTypeNames.Length + (toolBaseTypeName.Length > 0 ? 1 : 0) > 0)
{
    var toolJson = new System.Collections.Generic.List<string>();
    foreach (var t in toolRows)
    {
        int r = RoomAt(new Vector3(float.Parse(t[2], inv), float.Parse(t[3], inv), float.Parse(t[4], inv)));
        toolJson.Add("{\"path\":" + Q(t[0]) + ",\"type\":" + Q(t[1]) + (t[5].Length > 0 ? ",\"prefab\":" + Q(t[5]) : "") + (r >= 0 ? ",\"room\":" + Q(roomNames[r]) : "") + (t[6].Length > 0 ? ",\"selector\":" + t[6] : "") + "}");
    }
    json.Append("\"tools\":[\n" + string.Join(",\n", toolJson) + "\n],\n");
}
else NM("tools", "no tool prefix, suffix or base type name in the name block: tool list not measured");
var renderParts = new System.Collections.Generic.List<string>();
renderParts.Add("\"triangles\":" + triangles);
if (memoryMb > 0) renderParts.Add("\"memory_mb\":" + Num(memoryMb));
renderParts.Add("\"basis\":" + Q("triangles: all enabled mesh renderers in the scene, LOD 0 only, per instance. draw_calls: not measured (an edit-mode session has no Game view frame). memory_mb: editor runtime memory of the unique textures, meshes and lightmaps used (not the target platform)"));
json.Append("\"render\":{" + string.Join(",", renderParts) + "},\n");
json.Append("\"materials\":[\n" + string.Join(",\n", materialRows) + "\n],\n");
json.Append("\"meshes\":[\n" + string.Join(",\n", meshRows) + "\n],\n");
json.Append("\"renderers\":[\n" + string.Join(",\n", rendererRows) + "\n],\n");
json.Append("\"exporter\":{\"unity\":" + Q(Application.unityVersion) + ",\"render_pipeline\":" + Q(UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline != null ? UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline.name : "built-in")
    + ",\"complete\":" + (complete ? "true" : "false") + ",\"elapsed_s\":" + Num(clock.Elapsed.TotalSeconds) + ",\"baked_light_probe_positions\":" + bakedProbePositions
    + ",\"event_calls_scanned\":" + evCalls + ",\"renderers_skipped_by_caller\":" + skippedByCaller + ",\"tile_size_declared\":" + tileDeclared + ",\"tile_size_derived\":" + tileDerived + "},\n");
json.Append("\"not_measured\":[\n" + string.Join(",\n", notMeasured) + "\n]}\n");
System.IO.File.WriteAllText(outFull, json.ToString());
string status = (complete ? "OK " : "PARTIAL ") + rendererRows.Count + " renderer rows, " + materialRows.Count + " materials, " + meshRows.Count + " meshes, " + triangles + " triangles, " + notMeasured.Count + " not_measured, " + Num(clock.Elapsed.TotalSeconds) + " s -> " + outFull;
System.IO.File.AppendAllText(statusFull, System.DateTime.Now.ToString("s", inv) + " " + status + "\n");
return status;
```

## Erster Lauf

Beim ersten Lauf in einem Projekt (Protokoll: Auftrag der Wellenleitung): Szene speichern, Namensblock plus Rumpf laufen lassen, die Statuszeile abwarten, dann jedes Gate mit `mesh_qa.py scene <Audit> --check ...` laufen lassen. Zurueckmelden: die JSON-Datei, die Konsolenausgabe des Laufs, die Dauer und jedes Feld, das leer oder unplausibel herauskam (Zaehler 0, Zimmer ohne Tueren, Texeldichte oder `uv_tile_m`, die dem Augenschein in der Szene widerspricht). Danach wird die Statuszeile auf `Status: getestet am <Datum>` gesetzt; vorher bleibt sie `Status: ungetestet`.

Verwandt: `unity-audit-snippets.sdk.md` im Ordner `locations/setup/reference` (getestete Methodenrumpf-Muster: Ausgabe in Datei, `eval`-Grenzen).
