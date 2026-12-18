# Unity-Snippet: Collider-Audit und Begehung in der Szene (Creator SDK, ohne Blender)

Für Welten, die in Unity gebaut sind (Grundkörper, importierte Modelle ohne `.blend`): ein optionaler Methodenrumpf (bei installierter Unity-Bridge wie `com.unity.pipeline` `eval_file` oder Unity-MCP), der aus der **gespeicherten** Szene `collider_audit.json` für [collider_audit_check.py](../scripts/collider_audit_check.py) und `walkthrough.json` für [walkthrough_check.py](../../architecture/scripts/walkthrough_check.py) schreibt. Das allgemeine Szenen-Audit (`scene_audit.json`) braucht diesen Umweg mit dem Creator SDK **nicht** mehr — dafür liefert das SDK direkt `Raum.Sdk.Editor.SdkAudit` (`RAUM > Scene Audit` / `RunBatch`, siehe [scene-audit-exporter.sdk.md](../../architecture/reference/scene-audit-exporter.sdk.md)). Kein Newtonsoft, keine `using`-Zeilen.

**Getestet** an einer Beispielszene (Raum 10 × 8 m, Empore 1,5 m, vier Teleportziele, drei Snap-Zonen): Collider-Audit `STATUS: PASS`, Begehung `STATUS: PASS`.

**Anpassen** (die vier Zeilen oben im Snippet): `Logs` (Ordner muss existieren), `roomBands` (Name und Höhenbereich
der Lauffläche je Raum, z. B. Hauptraum −0,5…0,2 m, Empore 1,3…1,7 m), Raster und Maße nur bei Bedarf.

**Was es misst und was nicht:**
- Bereich = Hülle aller festen Collider; Lauffläche = Zelle mit ebenem Boden (vier Proben, ±2 cm) und Kopffreiheit
  0,3 m bis 2,1 m (Kapsel, Radius 0,1 m). Start = erster `Spawner_SpawnPoint`.
- Gehen = Nachbarzelle mit Stufe ≤ 0,2 m und ohne Hindernis auf 0,5 m Höhe. Teleport zählt nur über die Platzhalter
  (`Spawner_TeleportDestination`): wer auf dem Platzhalter steht (0,5 m Umkreis), erreicht dessen Landepunkt
  (*Teleport Destination*, liegt auf der Lauffläche; im aktuellen SDK sitzen alle Prefab-Kinder am Platzhalter,
  die 0,4 m eines Sitzes zieht RAUM erst zur Laufzeit ab — ältere Inhalte haben das Kind noch 0,4 m tiefer).
  Freies Teleportieren auf beliebige Böden ist nicht modelliert.
- Absturzkante = Lauffläche mit einer Fläche über 1 m tiefer (oder gar keiner: Weltkante) eine bis zwei Zellen weiter;
  Barriere = horizontaler Strahl auf 0,98 m, eine Zelle länger als die Kante (eine Tür kurz hinter einem schmalen
  Spalt zählt als Barriere).
- Strahlprobe des Collider-Audits: von 1,2 m über jedem Spawnpunkt und Platzhalter zu jedem Landepunkt und jeder
  Snap-Zonen-Mitte, mit Standard-Maske und mit allen Layern; ein Treffer ohne Renderer zählt als unsichtbarer Blocker.
- Eine Rasterstichprobe, kein Capsule-Sweep und kein Locomotion-Test: im Bericht so nennen.

```csharp
// RAUM: collider audit + walkthrough for a saved Unity scene (customer way, no Blender), method body for
// `unity command --project-path . eval_file --file <this file>`. Writes collider_audit.json (collider_audit_check.py)
// and walkthrough.json (walkthrough_check.py). Adjust the four lines below; everything else is read from the scene.
const string Logs = "Upload/MyLocation/0.01/Logs/";                 // folder for the two JSON files (must exist)
var roomBands = new[] { ("Main", -0.5f, 0.2f), ("Gallery", 1.3f, 1.7f) }; // room name, surface height from..to (m)
const float grid = 0.25f, step = 0.2f, headClear = 2.1f, eye = 1.62f, hand = 1.2f;
// ---------------------------------------------------------------------------------------------------------------
var inv = System.Globalization.CultureInfo.InvariantCulture;      // German locale would write "5,2" into the JSON
string F(float v) => v.ToString("0.###", inv);
string V(Vector3 v) => "[" + F(v.x) + "," + F(v.y) + "," + F(v.z) + "]";
string Esc(string s) => s.Replace("\\", "\\\\").Replace("\"", "\\\"");
string PathOf(Transform t) => t.parent == null ? t.name : PathOf(t.parent) + "/" + t.name;
var scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene();
if (scene.isDirty) return "save the scene first: " + scene.path;
Physics.SyncTransforms();                                          // colliders created by a script in this session
var mask = Physics.DefaultRaycastLayers;
// teleport destinations: pad = placeholder, land = landing point (Teleport Destination, empty = placeholder)
var landings = new System.Collections.Generic.List<(Vector3 pad, Vector3 land)>();
foreach (var t in UnityEngine.Object.FindObjectsByType<_App.AppAssets.Tools.ToolFactory.TeleportDestinationSpawner>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
    landings.Add((t.transform.position, (t.teleportDestination != null ? t.teleportDestination : t.transform).position));
var spawns = new System.Collections.Generic.List<Vector3>();
foreach (var m in UnityEngine.Object.FindObjectsByType<MonoBehaviour>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
    if (m.GetType().Name == "SpawnLocationSpawner") spawns.Add(m.transform.position);
if (spawns.Count == 0) return "no Spawner_SpawnPoint in the scene";

// ---------- collider audit ----------
var cols = UnityEngine.Object.FindObjectsByType<Collider>(FindObjectsInactive.Include, FindObjectsSortMode.None).OrderBy(c => PathOf(c.transform)).ToList();
var sb = new System.Text.StringBuilder("{\n \"colliders\": [\n");
sb.Append(string.Join(",\n", cols.Select(c => "  {\"path\":\"" + Esc(PathOf(c.transform)) + "\",\"type\":\"" + c.GetType().Name +
    "\",\"isTrigger\":" + c.isTrigger.ToString().ToLower() + ",\"layer\":\"" + LayerMask.LayerToName(c.gameObject.layer) +
    "\",\"hasRenderer\":" + (c.GetComponentInChildren<Renderer>(true) != null).ToString().ToLower() +
    ",\"active\":" + c.gameObject.activeInHierarchy.ToString().ToLower() + ",\"boundsCenter\":" + V(c.bounds.center) + ",\"boundsSize\":" + V(c.bounds.size) + "}")));
sb.Append("\n ],\n \"allowList\": [],\n");
// rays from hand height above every spawn point and pad to every landing point and snap zone trigger centre
var origins = new System.Collections.Generic.List<Vector3>(spawns);
origins.AddRange(landings.Select(l => l.pad));
var targets = new System.Collections.Generic.List<Vector3>(landings.Select(l => l.land + Vector3.up * 0.05f));
foreach (var z in UnityEngine.Object.FindObjectsByType<_App.AppAssets.Tools.ToolFactory.SnapDropZoneSpawner>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
    targets.Add(z.transform.position + z.transform.rotation * z.triggerOffset);
string Probe(int probeMask)
{
    int blocked = 0, rays = 0;
    foreach (var o in origins) foreach (var t in targets)
    {
        var from = o + Vector3.up * hand; var delta = t - from;
        if (delta.magnitude < 0.05f) continue;
        rays++;
        foreach (var hit in Physics.RaycastAll(from, delta.normalized, delta.magnitude - 0.02f, probeMask, QueryTriggerInteraction.Collide))
            if (hit.collider.GetComponentInChildren<Renderer>(true) == null) blocked++;
    }
    return "{\"rays\": " + rays + ", \"blockedByInvisible\": " + blocked + "}";
}
sb.Append(" \"rayProbe\": {\"defaultMask\": " + Probe(Physics.DefaultRaycastLayers) + ", \"allLayersMask\": " + Probe(~0) + "},\n");
sb.Append(" \"probeParams\": {\"handHeight\": " + F(hand) + ", \"origins\": " + origins.Count + ", \"targets\": " + targets.Count + "}\n}\n");
System.IO.File.WriteAllText(Logs + "collider_audit.json", sb.ToString());

// ---------- walkthrough: grid flood fill from the first spawn point, walking + teleporter edges ----------
// area = bounds of all solid colliders; RAUM moves by teleport too: only placeholder pads -> landing points count as
// extra edges (free teleport onto any floor is not modelled)
var solid = cols.Where(c => !c.isTrigger && c.gameObject.activeInHierarchy).ToList();
var area = solid[0].bounds; foreach (var c in solid) area.Encapsulate(c.bounds);
float x0 = area.min.x, z0 = area.min.z, top = area.max.y + 1f;
int nx = Mathf.CeilToInt(area.size.x / grid), nz = Mathf.CeilToInt(area.size.z / grid);
Vector3 Cell(int i, int k, float y) => new Vector3(x0 + grid * (i + 0.5f), y, z0 + grid * (k + 0.5f));
var h = new float[nx, nz];
for (int i = 0; i < nx; i++) for (int k = 0; k < nz; k++)
    h[i, k] = Physics.Raycast(Cell(i, k, top), Vector3.down, out var hh, top - area.min.y + 1f, mask, QueryTriggerInteraction.Ignore) ? hh.point.y : float.NaN;
var walkable = new bool[nx, nz];
for (int i = 0; i < nx; i++) for (int k = 0; k < nz; k++)
{
    if (float.IsNaN(h[i, k])) continue;
    var c = Cell(i, k, h[i, k]); var flat = true;
    // a surface to stand on: four probes 0.1 m around the centre hit the same height (excludes parapet and backrest tops)
    foreach (var o in new[] { new Vector3(0.1f, 0f, 0.1f), new Vector3(-0.1f, 0f, 0.1f), new Vector3(0.1f, 0f, -0.1f), new Vector3(-0.1f, 0f, -0.1f) })
        if (!Physics.Raycast(new Vector3(c.x + o.x, top, c.z + o.z), Vector3.down, out var ch, top - area.min.y + 1f, mask, QueryTriggerInteraction.Ignore) || Mathf.Abs(ch.point.y - c.y) > 0.02f) { flat = false; break; }
    // standing space: nothing solid between 0.3 m and head clearance above the surface (radius 0.1 m)
    walkable[i, k] = flat && !Physics.CheckCapsule(c + Vector3.up * 0.3f, c + Vector3.up * headClear, 0.1f, mask, QueryTriggerInteraction.Ignore);
}
(int, int) CellOf(Vector3 p) => (Mathf.Clamp(Mathf.FloorToInt((p.x - x0) / grid), 0, nx - 1), Mathf.Clamp(Mathf.FloorToInt((p.z - z0) / grid), 0, nz - 1));
var seen = new bool[nx, nz];
var queue = new System.Collections.Generic.Queue<(int, int)>();
var start = CellOf(spawns[0]); seen[start.Item1, start.Item2] = true; queue.Enqueue(start);
int teleportEdges = 0;
while (queue.Count > 0)
{
    var (ci, ck) = queue.Dequeue();
    var here = Cell(ci, ck, h[ci, ck]);
    foreach (var (di, dk) in new[] { (1, 0), (-1, 0), (0, 1), (0, -1) })
    {
        int ni = ci + di, nk = ck + dk;
        if (ni < 0 || nk < 0 || ni >= nx || nk >= nz || seen[ni, nk] || !walkable[ni, nk] || Mathf.Abs(h[ni, nk] - h[ci, ck]) > step) continue;
        if (Physics.Linecast(here + Vector3.up * 0.5f, Cell(ni, nk, h[ni, nk]) + Vector3.up * 0.5f, mask, QueryTriggerInteraction.Ignore)) continue;
        seen[ni, nk] = true; queue.Enqueue((ni, nk));
    }
    foreach (var l in landings)
    {
        if (Vector3.Distance(new Vector3(here.x, 0f, here.z), new Vector3(l.pad.x, 0f, l.pad.z)) > 0.5f || Mathf.Abs(here.y - l.pad.y) > step) continue;
        var lc = CellOf(l.land);
        // the landing point sits on the surface (current SDK); older content still has it up to 0.4 m below
        if (!seen[lc.Item1, lc.Item2] && walkable[lc.Item1, lc.Item2] && h[lc.Item1, lc.Item2] - l.land.y > -0.05f && h[lc.Item1, lc.Item2] - l.land.y < 0.45f)
        { seen[lc.Item1, lc.Item2] = true; queue.Enqueue(lc); teleportEdges++; }
    }
}
var unreachable = new System.Collections.Generic.List<string>(); var roomDetail = new System.Collections.Generic.List<string>();
foreach (var (name, lo, hi) in roomBands)
{
    int walk = 0, reach = 0;
    for (int i = 0; i < nx; i++) for (int k = 0; k < nz; k++)
        if (walkable[i, k] && h[i, k] >= lo && h[i, k] <= hi) { walk++; if (seen[i, k]) reach++; }
    if (reach == 0) unreachable.Add(name);
    roomDetail.Add("\"" + name + "\": [" + walk + "," + reach + "]");
}
// drop edges: walkable cell with a surface more than 1 m lower 1-2 cells away (or no surface: the world's edge) ->
// horizontal ray at 0.98 m towards it, one cell longer (a barrier may stand just past a narrow gap, e.g. a door leaf)
int over1m = 0, withoutBarrier = 0; var drops = new System.Collections.Generic.List<string>();
for (int i = 0; i < nx; i++) for (int k = 0; k < nz; k++)
{
    if (!walkable[i, k]) continue;
    foreach (var (di, dk) in new[] { (1, 0), (-1, 0), (0, 1), (0, -1) })
        for (int dist = 1; dist <= 2; dist++)
        {
            int ni = i + di * dist, nk = k + dk * dist;
            if (ni < 0 || nk < 0 || ni >= nx || nk >= nz) break;
            var below = Physics.Raycast(Cell(ni, nk, h[i, k] + 0.5f), Vector3.down, out var nh, 50f, mask, QueryTriggerInteraction.Ignore) ? nh.point.y : float.NegativeInfinity;
            if (h[i, k] - below <= 1f) continue;
            over1m++;
            var from = Cell(i, k, h[i, k] + 0.98f);
            if (!Physics.Raycast(from, new Vector3(di, 0f, dk), grid * (dist + 1), mask, QueryTriggerInteraction.Ignore)) { withoutBarrier++; drops.Add(V(from)); }
            break;
        }
}
System.IO.File.WriteAllText(Logs + "walkthrough.json",
    "{\n  \"params\": {\"grid\": " + F(grid) + ", \"stepHeight\": " + F(step) + ", \"headClearance\": " + F(headClear) + ", \"eyeHeight\": " + F(eye) + "},\n" +
    "  \"rooms\": {\"total\": " + roomBands.Length + ", \"reached\": " + (roomBands.Length - unreachable.Count) + ", \"unreachable\": [" + string.Join(",", unreachable.Select(u => "\"" + u + "\"")) + "]},\n" +
    "  \"dropEdges\": {\"over1m\": " + over1m + ", \"withoutBarrier\": " + withoutBarrier + "},\n" +
    "  \"detail\": {\"start\": " + V(spawns[0]) + ", \"rooms\": {" + string.Join(", ", roomDetail) + "}, \"teleportEdgesUsed\": " + teleportEdges +
    ", \"dropsWithoutBarrier\": [" + string.Join(",", drops) + "], \"note\": \"grid sample, no capsule sweep, no locomotion test; free teleports onto floors not modelled\"}\n}\n");
return "colliders " + cols.Count + ", rays " + origins.Count + "x" + targets.Count + ", rooms " + string.Join(" ", roomDetail) + ", teleport edges " + teleportEdges + ", drops " + over1m + "/" + withoutBarrier;
```

## 2. Spawner-Inventar für `host_prereq_check.py` (F08)

Listet jede Prefab-Instanz, deren Quell-Prefab `Spawner_*` heißt (die SDK-Skripte heißen anders, z. B.
`SpawnLocationSpawner`, darum über den Prefab-Namen). **Getestet** an einer Beispielszene:
8 Platzhalter gefunden; mit einem zusätzlichen `Spawner_Woolknot` und `{"woolKnot": false}` als Rohantwort meldet
`host_prereq_check.py` korrekt `1 extern` / `STATUS: FAIL`.
`Logs` anpassen.

```csharp
// RAUM: spawner inventory of the saved scene for host_prereq_check.py (method body for unity command eval_file).
// The editor-audit-snippets.sdk.md version filters component types starting with "Spawner_"; the SDK placeholder scripts are
// named e.g. SpawnLocationSpawner, so this version lists prefab instances whose source prefab is named Spawner_*.
const string Logs = "Upload/MyLocation/0.01/Logs/";
string PathOf(Transform t) => t.parent == null ? t.name : PathOf(t.parent) + "/" + t.name;
var rows = new System.Collections.Generic.List<string>();
foreach (var go in UnityEngine.Object.FindObjectsByType<GameObject>(FindObjectsInactive.Include, FindObjectsSortMode.None).OrderBy(g => PathOf(g.transform)))
{
    if (!PrefabUtility.IsAnyPrefabInstanceRoot(go)) continue;
    var src = PrefabUtility.GetCorrespondingObjectFromSource(go);
    if (src == null || !src.name.StartsWith("Spawner_")) continue;
    rows.Add("  {\"path\": \"" + PathOf(go.transform) + "\", \"type\": \"" + src.name + "\"}");
}
System.IO.File.WriteAllText(Logs + "spawner_inventar.json", "{\"spawners\": [\n" + string.Join(",\n", rows) + "\n]}\n");
return rows.Count + " spawners";
```
