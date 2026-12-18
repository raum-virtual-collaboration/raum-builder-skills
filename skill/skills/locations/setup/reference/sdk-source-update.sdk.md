# SDK beschaffen und aktualisieren (RAUM Creator Kit)

- **Wofür:** SDK-Quelle beschaffen, vor dem Update sichern, byteweise abgleichen und in ein Arbeitsprojekt kopieren, samt Umbenennungstabelle.
- **Wer liest das:** Master `raum` beim SDK-Update und alle Segmente, die ein Arbeitsprojekt aus der Quelle aufsetzen.

## SDK-Beschaffung und -Update

**Standard-Updatepfad (verbindlich):** Aktualisierung, Standprüfung und Eintrag von `SDK-Stand`/`SDK-Level`/`SDK-Stempel` in `RAUM_MODE.md` laufen immer über **`scripts/sdk_update.py`** (`--source auto` bzw. `--source plugin`). Manuelles `git archive`/`rsync` ist nur ein Offline-Ausweichweg (siehe Fußnote unten). Es gibt genau diese eine Update-Prozedur; keine andere Datei des Skills beschreibt eine zweite.

**Welche README gilt:** die README der SDK-Quelle (`<SDK-Quelle>/Assets/_RAUM/SDK/README.md`, bei `--source plugin` die mitgelieferte `skill/sdk/README.md`). Die Kopie im Arbeitsprojekt ist nur eine Arbeitskopie: sie gilt erst, wenn `sdk_sync_check.py` sie als gleich meldet, und bei Abweichung gilt die Quelle. Der Stand beim Bau eines Bundles ist die Stempelzeile, die `sdk_update.py` in `RAUM_MODE.md` festhält.

Beleg: anonymisierte Projektfälle.

1. **Zugriff:** Die Quelle ist ein lokaler Klon oder Download des RAUM Creator Kit (`raum-creator-kit`), abgerufen über `scripts/sdk_update.py`. Ohne Git-Zugang: Release-Archiv herunterladen, SHA-256 des Archivs notieren, die Quelle unverändert ablegen — oder direkt `--source plugin` (die mitgelieferte `skill/sdk/README.md`) verwenden.
2. **Vor dem Update:** Backup des SDK-Ordners. Danach den SDK-Ordner byteweise gegen die Quelle abgleichen: `scripts/sdk_sync_check.py <Projekt>/Assets/_RAUM/SDK <Referenz>/Assets/_RAUM/SDK` (gleichwertig `diff -rq`). Die SDK-Ordner vergleichen, nicht die Repository-Wurzel.
3. **GUIDs erhalten:** Buildbibliotheken des Projekts per `AssetDatabase.MoveAsset` verschieben, nicht im Dateisystem.
4. **`Packages/manifest.json` nicht pauschal an den Upstream angleichen**, die Patchversionen weichen ab.
5. **`.gitignore`:** Das Muster `build/` schließt auch Unterordner aus. Es ließ eine unvollständige SDK-Kopie zurück, `_BLX/Lib/Build` fehlte. Nur den Root-Ordner ausschließen (`/build/`) und die Kopie per `diff -rq` prüfen.
6. **Level und Liefer-README:** `SdkVersion.ApiLevel` stempelt jedes Bundle mit dem Level des SDK, mit dem es gebaut wurde, gleich welche Teile es nutzt (README `#building-and-delivering`). Die App vergleicht den Stempel mit ihrem eigenen Level: ein Bundle mit **höherem** Level zeigt „This content needs a newer RAUM version“ statt zu laden (Szenen-Bundles laden mit der Warnung). Innerhalb eines Levels lädt eine App, die älter ist als die SDK-Kopie, das Bundle ohne Meldung, und was sie nicht kennt, tut nichts (README `#app-version`, Tabelle „In an older app“). Welche App-Version welche Komponenten kennt, sagt die README nicht; sie verweist an den RAUM-Kontakt. Vor Arbeitsbeginn immer das aktuelle SDK laden (`sdk_update.py`; die Stempelzeile der README nennt Level und Stand). Level und Stand kommen aus dem geladenen SDK und stehen danach als `SDK-Level:` und `SDK-Stempel:` in `RAUM_MODE.md`; der SDK-Level wird nicht beim Nutzer erfragt. Für die Frage, welche App-Version welche Komponenten kennt, gilt die README: den RAUM-Kontakt fragen.
   **Liefer-README:** nennt die Stempelzeile (`SDK-Stempel`) wörtlich und sagt: Das Bundle trägt diesen Level, gleich welche Teile es nutzt; eine RAUM-App mit niedrigerem Level zeigt „This content needs a newer RAUM version“; innerhalb desselben Levels lädt eine ältere App ohne Meldung und Unbekanntes tut nichts. Die Mindest-App-Version steht als offen darin (RAUM-Kontakt fragen, README `#app-version`). Der Level-Stempel steigt nicht mit jeder neuen Komponente: vor dem Einsatz neuer Komponenten die App-Version klären und die Warnung in die Liefer-README schreiben .
7. **Stand vor Analyse und Kopie prüfen:** Vor jeder SDK-Analyse `SDK-Stand` und `SDK-Stempel` in `RAUM_MODE.md` lesen: `sdk_update.py` trägt Commit und Stempelzeile der Quelle dort ein, ein eigenes `git log -1` ist dafür nicht nötig. Aktualität nie annehmen. Scheitert das Update der Quelle (Zugangsdaten fehlen, lokale Änderungen blockieren das Ziehen), den Nutzer um das Aktualisieren bitten und den gelesenen Stand nennen.
8. **Kopie in ein Arbeitsprojekt:** Vorher `git diff --diff-filter=DR <alt> <neu>` auf gelöschte oder umbenannte Dateien prüfen. Dann per `rsync -a` aus `Assets/_RAUM` kopieren, **ohne** `--delete`. Danach muss `diff -rq` leer sein. Der Stand des Arbeitsprojekts ist die Stempelzeile der kopierten README; Ältere Projekte führten dafür noch eine eigene Versionsdatei. `sdk_sync_check.py` **unmittelbar vor jedem Commit** erneut laufen lassen, nicht nur nach dem Kopieren: Sonst kann ein Deploy, das während des Builds in der Quelle landet, unbemerkt bleiben und der Commit nennt das SDK fälschlich identisch.
9. **Umbenennungen brechen Editor-Code, nicht die Szene:** Das SDK nutzt `FormerlySerializedAs`, gespeicherte Szenen und Prefabs wandern mit. Builder- und Editor-Skripte mit Feldzugriff kompilieren dagegen nicht mehr oder lesen den falschen Namen. Vor dem Kopieren `Editor/**/*.cs` und die Soll-Verdrahtung (`wiring_expected.json`) gegen diese Tabelle greppen. Bei späteren Updates denselben Diff selbst auf `FormerlySerializedAs` und umbenannte Methoden prüfen:

   | Komponente | Alt | Neu |
   |---|---|---|
   | Synced Mover | `MoverEasing.Smooth` | `MoverEasing.EaseOut` |
   | Role Visibility, Badge Visibility | `RoleHideMode` | `HideMode` |
   | Player Badge | Feld `badge`, Leser `IHaveIt` | `badgeName`, `IsLocalHolder` |
   | Timer Display | Feld `value` | `show` (neu: `prefix`, `suffix`) |
   | Voice Zone | Feld `roomName`, `VoicePriority.Default` | `voiceGroup`, `VoicePriority.Normal` (Wert 0 bleibt) |
   | Record Store | `OnAttemptOpen`, `OnNoAttemptOpen` | `OnAttemptRunning`, `OnNoAttemptRunning` |
   | Bot | `triggers`, `speed`, `tour` (`BotTour`) | `cues`, `speakingRate`, `playOrder` (`BotPlayOrder`) |
   | Bot | `OnTrigger`, `OnTextReady`/`OnFullText`, `OnCaption`, `OnLoading` | `OnCue`, `OnFullTextChanged`, `OnCaptionChanged`, `OnLoadingChanged` |

## Fußnote: Offline-Ausweichweg (nur gefetchte Quelle)

Nur wenn `sdk_update.py` die Quelle nicht ziehen kann (Praxiserfahrung): den Stand per `git archive <commit>` aus dem lokalen Repository der Quelle entnehmen, auch ohne Checkout; der Arbeitsbaum des Nutzers bleibt unberührt. Dann Backup des Projekt-SDK-Ordners, spiegeln mit `rsync -a --delete --checksum` (nur den SDK-Ordner, nie die Repository-Wurzel), `diff -rq` bis 0, den Diff von `Packages/` und `ProjectSettings/` prüfen (kein pauschales Angleichen, siehe Abschnitt SDK-Beschaffung und -Update oben) und danach Kompilierung und SDK Doctor prüfen. In zsh `"${C}:pfad"` schreiben, sonst liest die Shell `:p` als Modifier (`$C:pfad`). Abgrenzung: das Kopieren in ein Arbeitsprojekt ohne `--delete` (Punkt 8 oben) bleibt für Projekte mit eigenen Dateien im SDK-Pfad. Beleg: Todo-Text; kein Host- oder Quellcode-Beleg, im nächsten Update bestätigen.
