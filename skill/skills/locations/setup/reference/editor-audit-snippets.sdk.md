# Editor-Snippets: Spawner-Inventar (Creator SDK)

Ergänzt die [Editor-Snippets](editor-audit-snippets.md) um das Inventar der SDK-Platzhalter für das Gate „Host-Abhängigkeit“ (F08). Das Snippet ist **nicht getestet**: vor dem ersten Einsatz im Zielprojekt kompilieren und die Typ- und Feldnamen der SDK-Komponenten gegen die README des verwendeten SDK-Stands prüfen ([components-experience.sdk.md](components-experience.sdk.md)). Die Auswertung übernimmt das getestete Skript `host_prereq_check.py`.

## Spawner-Inventar (check, expect)

**Fehlerhaft, nicht verwenden:** filtert Typnamen mit `Spawner_`, die SDK-Klassen heißen aber `*Spawner` – das Inventar bleibt leer. Getestete Fassung: [unity-audit-snippets.sdk.md](unity-audit-snippets.sdk.md), Abschnitt 2.

check: alle Spawner der gespeicherten Szene (Komponenten, deren Typname mit `Spawner_` beginnt, inaktive eingeschlossen) als `spawner_inventar.json` schreiben. Der Typname wird ohne Präfix und ohne Berücksichtigung von Groß-/Kleinschreibung und Unterstrichen mit den Flag-Namen verglichen (`Spawner_WoolKnot` entspricht `woolKnot`). Die Zuordnung Komponentenname zu Workspace-Flag ist **UNVERIFIED**: gegen die README des SDK-Stands prüfen und fehlende Typen mit `--flag-types` ergänzen.

expect: `python3 host_prereq_check.py spawner_inventar.json workspace_config_raw.json` (die Konfigurationsdatei ist optional; ohne sie `--require-types` statt der Datei verwenden) endet mit Exit 0, oder jede Zeile `EXTERN:` steht als Kategorie `extern` in der Checkliste. Ein leeres Inventar ist kein Beleg.

```csharp
using System.Linq;
using UnityEngine;

public static class SpawnerInventory
{
    static string PathOf(Transform t) => t.parent == null ? t.name : PathOf(t.parent) + "/" + t.name;

    public static void Run(string outPath)
    {
        var spawners = Object.FindObjectsByType<MonoBehaviour>(FindObjectsInactive.Include, FindObjectsSortMode.None)
            .Where(m => m != null && m.GetType().Name.StartsWith("Spawner_"))
            .Select(m => new { path = PathOf(m.transform), type = m.GetType().Name })
            .ToList();
        System.IO.File.WriteAllText(outPath, Newtonsoft.Json.JsonConvert.SerializeObject(new { spawners }, Newtonsoft.Json.Formatting.Indented));
    }
}
```
