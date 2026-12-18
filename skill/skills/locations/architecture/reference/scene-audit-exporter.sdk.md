# Szenen-Audit mit dem Creator SDK (`Raum.Sdk.Editor.SdkAudit`)


Hinweis: getestet.

Das RAUM Creator Kit liefert den Szenen-Audit-Exporter direkt mit — kein inline C#-Snippet und keine externe Unity-Bridge nötig. Das Ergebnis folgt unverändert dem Schema `raum-scene-audit/1` ([scene-audit-schema.md](scene-audit-schema.md), Typ-zu-Gruppe-Tabelle: [scene-audit-schema.sdk.md](scene-audit-schema.sdk.md)) und wird direkt von `mesh_qa.py scene` ausgewertet.

Vollständige Referenz in der SDK-README: [Scene audit](../../../../sdk/README.md#scene-audit) und [Batch-/Skript-Aufruf](../../../../sdk/README.md#script-scene-audit).

## Aufruf im Unity-Editor

- **Menü:** `RAUM > Scene Audit` — misst die geöffnete, gespeicherte Szene (schreibfrei) und schreibt `Logs/scene_audit.json` sowie das einzeilige Status-Log `Logs/scene_audit.status.log`.
- **Editor-API:** `Raum.Sdk.Editor.SdkAudit.Run(output, declared, budgetSeconds)` — gibt eine Zeile mit Präfix `OK` (vollständig), `PARTIAL` (geschrieben, aber unvollständig, z. B. Zeitlimit erreicht) oder `FAILED` (nichts geschrieben, mit Grund, z. B. ungespeicherte Szene oder Ziel innerhalb `Assets/`) zurück und schreibt dieselbe Zeile nach `scene_audit.status.log`.

## Batch-Modus (CLI, ohne laufende Bridge)

```bash
Unity -batchmode -projectPath "<project>" -executeMethod Raum.Sdk.Editor.SdkAudit.RunBatch \
  -raumAuditScene Assets/My.unity \
  -raumAuditOutput Logs/scene_audit.json \
  [-raumAuditDeclared Logs/declared.json] \
  [-raumAuditBudget 60]
```

- **Exit-Codes:**
  - `0` = vollständig (`OK`)
  - `1` = teilweise geschrieben (`PARTIAL`, `"complete": false`)
  - `2` = nichts geschrieben (`FAILED`, Grund steht in der Ausgabe und in `scene_audit.status.log`)
- **Ausgabepfad:** relativ zum Projektordner, zwingend außerhalb von `Assets/` (Standard: `Logs/scene_audit.json`).
- **Deklarationsdatei (`-raumAuditDeclared <json>`):** optionales JSON für Werte, die der Editor nicht kennen kann (`skipRendererPathParts`, `materials[].{name, source, tileSizeM, aoInAlbedo}`, `renderers[].{path, headDistanceM, textureClass, textureClassQuote}`); genaues Format siehe [SDK-README `#script-scene-audit`](../../../../sdk/README.md#script-scene-audit).
- **Keine Schreibzugriffe:** `SdkAudit` verändert weder Szene noch Assets und vergibt kein Urteil — Fehlerprüfungen bleiben Sache von `RAUM > Building Blocks > Check` (`SdkCheck`) und den Gate-Skripten (`mesh_qa.py scene`, `host_prereq_check.py`).
