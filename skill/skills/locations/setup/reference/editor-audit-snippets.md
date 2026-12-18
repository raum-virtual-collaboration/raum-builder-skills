# Editor-Snippets: Collider-Audit mit Strahlprobe und Spawner-Inventar

**Für Unity-Szenen zuerst `unity-audit-snippets.sdk.md`:** getestet, ohne Newtonsoft, als eval-Rumpf, schreibt Collider-Audit und Begehung in einem Lauf. Die Snippets unten sind die ältere, ungetestete Fassung.

Referenz-Snippets für das Gate „unsichtbare Collider“ (Prüfpunkt unsichtbare Collider). Sie sind **keine getesteten Unity-Skripte**: beim Anlegen wurde nicht in Unity kompiliert. Vor dem ersten Einsatz im Zielprojekt kompilieren. Die Auswertung übernimmt das getestete Skript [collider_audit_check.py](../scripts/collider_audit_check.py).

Quelle der Verallgemeinerung (anonymisierte Projekt-Editorskripte für Collider-Pass und Inventar, nur lesen).

## 1. Collider-Audit (check, expect)

check: die gespeicherte Szene inventarisieren, inaktive Collider eingeschlossen, und `collider_audit.json` schreiben: je Collider Pfad, Trigger ja/nein, Layer, Renderer ja/nein, aktiv ja/nein, Weltausdehnung. Dazu die Strahlprobe von Handhöhe aus (Standpunkte vom Aufrufer, zum Beispiel Spawnpunkte) zu jedem Teleportziel und jeder Snap-Zonen-Mitte, mit zwei Masken: `~0` und `Physics.DefaultRaycastLayers`, jeweils `QueryTriggerInteraction.Collide`. Ein Treffer zählt als `blockedByInvisible`, wenn der getroffene Collider kein Renderer-Objekt trägt und nicht das Ziel selbst ist. Die Anzahl der geschossenen Strahlen steht als `rays` in der Datei: eine Probe ohne Strahl ist ungültig.

expect: `python3 collider_audit_check.py collider_audit.json` endet mit Exit 0 und `triggersOnDefaultLayer 0, renderlessSolidNotAllowed 0, blockedByInvisible 0`. Jeder rendererlose Solid-Collider steht in der Allow-List mit Grund. Die drei Zahlen gehören in die Checkliste und den Bericht.

```csharp
using System.Linq;
using UnityEditor;
using UnityEngine;

public static class ColliderAudit
{
    static string PathOf(Transform t) => t.parent == null ? t.name : PathOf(t.parent) + "/" + t.name;

    // origins: Standpunkte (Weltkoordinaten); targets: Teleportziele und Snap-Zonen-Mitten (Weltkoordinaten)
    public static void Run(string outPath, Vector3[] origins, Vector3[] targets, float handHeight, (string path, string reason)[] allow)
    {
        var colliders = Object.FindObjectsByType<Collider>(FindObjectsInactive.Include, FindObjectsSortMode.None);
        var rows = colliders.Select(c => new
        {
            path = PathOf(c.transform),
            type = c.GetType().Name,
            isTrigger = c.isTrigger,
            layer = LayerMask.LayerToName(c.gameObject.layer),
            hasRenderer = c.GetComponentInChildren<Renderer>(true) != null,
            active = c.gameObject.activeInHierarchy,
            boundsCenter = new[] { c.bounds.center.x, c.bounds.center.y, c.bounds.center.z },
            boundsSize = new[] { c.bounds.size.x, c.bounds.size.y, c.bounds.size.z },
        }).ToList();

        object Probe(int mask)
        {
            int blocked = 0, rays = 0;
            foreach (var o in origins)
                foreach (var t in targets)
                {
                    var from = o + Vector3.up * handHeight;
                    var delta = t - from;
                    rays++;
                    foreach (var hit in Physics.RaycastAll(from, delta.normalized, delta.magnitude - 0.02f, mask, QueryTriggerInteraction.Collide))
                        if (hit.collider.GetComponentInChildren<Renderer>(true) == null) blocked++;
                }
            return new { rays, blockedByInvisible = blocked };
        }

        var result = new
        {
            colliders = rows,
            allowList = allow.Select(a => new { path = a.path, reason = a.reason }).ToList(),
            rayProbe = new { defaultMask = Probe(Physics.DefaultRaycastLayers), allLayersMask = Probe(~0) },
        };
        System.IO.File.WriteAllText(outPath, Newtonsoft.Json.JsonConvert.SerializeObject(result, Newtonsoft.Json.Formatting.Indented));
    }
}
```
