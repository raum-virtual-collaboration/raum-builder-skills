# Verify

Prüft eine Location oder ein interaktives Asset technisch vor dem Upload: Unity-Struktur, Modelle, Texturen, Kompression, Audio-Pegel, Szenenhelligkeit und Verdrahtung. Dieses Modul sammelt die Prüftechniken; die Abnahme vor dem Upload steht in der Abnahme-Datei des Lieferns. Es liegt bewusst nicht unter `locations/`, weil Prüfungen ebenso interaktive Assets betreffen (zum Beispiel die Verdrahtung einer Interaktion), nicht nur Location-Geometrie und -Licht.

## Vor der Arbeit lesen

- SDK Doctor (`locations/setup/reference/sdk-doctor.sdk.md`): der Check des Creator SDK mit Befunden, Codes und Behebung. Er läuft vor Bake und Bundle mit `errors == 0`; jede Warnung beheben oder mit ihrem Code als „bewusst“ begründen.
- Test und Abnahme (`shared/delivery/reference/testing-and-delivery.sdk.md`, Abschnitt „Testing and acceptance“): Bundle aus der gespeicherten Szene für Windows und Android bauen und in RAUM mit dem hochgeladenen Bundle testen.
- Maße und Szenenregeln: Höhen, Dreiecke, Quest-Budget und die übrigen Szenengrenzen.
- [Avatar-Standard](../shared/core/reference/avatar-standard.md): Augenhöhe und Reichweite, gegen die Bedienelemente und Sichtachsen geprüft werden.

## Vorgehen

Die maschinelle Prüfung vor jeder Abgabe ausführen und nicht nur die Existenz einer Datei oder eines Markers als Nachweis werten. Eine Zählung („26 von 26“) ist ein Stellvertreter und kein Gesamtergebnis. Jeder Punkt des Auftrags wird einzeln geprüft; nicht geprüfte Punkte werden mit Grund als offen gemeldet und nie stillschweigend weggelassen. Bekannte Fehlerquellen (zwei Steuerpunkte für dieselbe Funktion, Listen, die ins falsche Bundle zeigen) ausschließen, bevor ein Ergebnis als bestanden gilt.

Ein Prüfpunkt, dessen Kriterium eine offene Entscheidung des Nutzers ist, wird als offen geführt, weder als bestanden noch als fehlgeschlagen, und nie selbst entschieden. Native Rückmeldung des Nutzers setzt den betroffenen Prüfpunkt auf fehlgeschlagen; nicht reproduzierte Fälle bleiben offen.

## Verify-Kleinmuster

- **Verdrahtungs-Audit mit Soll-Kanten:** erwartete Listener-Verbindungen als Liste führen, gegen alle persistenten Listener prüfen, Rot, Bauen, Grün; der Pfad existiert genau einmal, leere oder null Methoden sind Fehler, Prefab-Assets ausnehmen.
- **Animationsbeleg ohne Play Mode:** `AnimationClip.SampleAnimation` mit Assert auf Stützwerte plus Screenshots bei zwei Zeitparametern.
- **Maße und Szenenregeln früh prüfen** (Höhe, Lightmap-UV, Dreiecke, Transparenz, siehe `shared/core/reference/model-scene-rules.sdk.md`), nicht erst am Ende.
- **Referenzbild gegen Laufzeitaufnahme (nur wenn ein Referenzbild vorliegt).** Den abgebildeten Zustand herstellen, Blickwinkel, Ausschnitt und Licht angleichen und Referenz und Aufnahme aus der Laufzeit paarweise gegenüberstellen. Je Ansicht Abweichungen bei Proportionen, Materialmaßstab und Ausrichtung markieren; verdeckte Bereiche als ungeprüft und fehlende Bauteile als Abweichung ausweisen. Eine Freigabe der Gesamtansicht auf Basis eines einzelnen passenden Details ist ausgeschlossen.
- **Finaler Raum mit dem Spieler-Rig im Simulator (nur Location).** Die Location in ihrer vorgesehenen Rolle laden und den Host den Startpunkt setzen lassen; Bewegung, Teleportation und Kollisionen aus der Spielerperspektive belegen. Eine freie Kamera oder ein selbst platzierter Testspieler umgeht den regulären Einstieg und belegt nichts. Filmen: der native Einstieg, die Landung auf einer erlaubten Fläche und der Versuch, eine gesperrte Stelle zu passieren; die tatsächlichen Endpositionen gegen die vorgesehenen Grenzen vergleichen. Simulator- und Gerätetests getrennt ausweisen.
- **Vorschau aus Augenhöhe vor dem Upload.** Vor jedem Upload Standbilder vom Ankunftspunkt aus Augenhöhe 1,62 m erzeugen (in vier Richtungen, mindestens 1280 px breit), je Schaltzustand ein Bild, dazu die Liste Auslöser zu Wirkung, und dem Nutzer zeigen; ehrlich nennen, was nur im Editor und was in RAUM getestet ist. Im Play Mode führen RAUM-Bausteine nichts aus, und ein grüner SDK-Check sagt nichts über Lesbarkeit, Sichtachsen und Wirkung. Zahl der Bilder und der Liste als Beleg; ein Skript prüft die Wirkung nicht. Die Augenhöhe legt der [Avatar-Standard](../shared/core/reference/avatar-standard.md) fest.
- **Layout in der Browser-Vorschau abstimmen (nur Location, Neubau).** Die gebaute Szene vor dem ersten Bundle-Build als GLB exportieren und mit Rundumsicht, Draufsicht mit Maßen und den wichtigen Abläufen zeigen; Bundles erst bauen, wenn der Nutzer das Layout freigegeben hat, und dazu sagen, dass Licht und Material der Vorschau nicht verbindlich sind. Eine Layout-Runde über Bundle-Build, Upload und Headset-Test kostet zu viel Zeit. Beleg: Link oder Datei der Vorschau mit Draufsicht und Maßen und die Freigabe des Nutzers als Zitat.
- **GLB-Export aus Unity für die Vorschau (Fallstrick).** Den Exporter (glTFast) in einen eigenen Editor-Ordner mit Assembly-Definition legen, die `glTFast.Export` referenziert, weil das Paket nicht automatisch referenziert wird; Unity im Batch ohne `-quit` starten, in `EditorApplication.update` auf das Ende von `SaveToFileAndDispose` warten und dann mit `EditorApplication.Exit` beenden (mit `-quit` endet Unity vor dem asynchronen Speichern). Der Export spiegelt die x-Achse: Positionen für die Vorschau als (-x, y, z) und Drehungen um y als negativen Winkel umrechnen, sonst fährt ein Fahrzeug spiegelverkehrt; TextMeshPro-Texte exportiert glTFast nicht sinnvoll, sie separat herausschreiben und in der Vorschau nachzeichnen.
- **Aufnahme unabhängig vom Funktionstest (Red Flag).** Die Zeitstempel der Rohbilder mit dem dekodierten Film vergleichen, Aufnahmelücken und wiederholte Standbilder ausweisen, die Aufnahme bei fehlendem Vorgang wiederholen; eine gleichmäßige Videobildrate belegt keine lückenlos aufgezeichneten Bewegungen.
- **Neustart nur aus den vorgesehenen Endzuständen.** Beide Endzustände (Erfolg, echter Zeitablauf in Echtzeit) mit der vorgesehenen Eingabe durchlaufen und den Startbereich während einer laufenden Runde erneut betreten. Nach jedem Endzustand genau ein Rundenstart mit zurückgesetzten Anzeigen; im laufenden Spiel sinkt die Restzeit weiter, der Rundenstand bleibt.
- **Materialwechsel an geladenen Animationsclips (Fallstrick).** Bei leeren Referenzkurven im Editor den exportierten Clip in einem isolierten PlayableGraph auswerten, vor jeder Probe die Materialplätze leeren und die zugewiesenen Materialien mit der Quelle vergleichen. Fehlende Kurvendaten im Editor allein sind kein Fehlerbericht.
- **CRC-Alarm nicht vorschnell als Korruption werten (Fallstrick).** Scheitert eine CRC-Abfrage, die Zuordnung der Manifestdatei prüfen und Dateilänge sowie SHA-256 des Downloads mit dem geprüften Export vergleichen; die Prüfsumme der komprimierten Datei weicht von der CRC ab.
- **SDK-Spielmodus ist kein vollständiger Interaktionstest (Red Flag).** Im Creator SDK die Konfiguration und die statischen Befunde prüfen. Greifen, Einrasten und gemeinsame Zustände mit dem **gebauten Bundle in RAUM** testen; späten Beitritt mit einem weiteren Teilnehmer belegen. Inaktive Komponenten im SDK-Spielmodus sind keine Fehler: ihr Laufzeitverhalten stellt erst die Anwendung bereit.

## Diagnosepfad „Komponente tut im Host nichts“

Gilt, wenn eine Komponente im Editor korrekt aussieht, im Host aber keine Wirkung zeigt. Reihenfolge:

1. **Script-GUIDs:** die GUIDs der `.meta`-Dateien der betroffenen Skripte vergleichen und prüfen, in welcher Assembly sie liegen. Ein Skript mit abweichender GUID oder Assembly ist nicht dieselbe Komponente.
2. **Szenen-YAML der Listener:** die serialisierten Aufrufe der Listener lesen; `m_CallState` muss 2 sein, die Methode muss stimmen.
3. **Paralleler Diagnosepfad nur mit den ältesten SDK-Komponenten:** zusätzlich eine Kette einbauen, die nur seit langem vorhandene Komponenten nutzt (Hinge *OnOpened*/*OnClosed* → `AnimatorSetFloat`). Gemeinsamer Knoten = gemeinsamer Ausfall: fällt der Diagnosepfad mit aus, liegt die Ursache an einem gemeinsam genutzten Knoten, nicht an der neuen Komponente.

Die Aussagen sind als Diagnoseweg übernommen und nicht gegen den Host-Quellcode geprüft. Weitere Fehlerbilder: `shared/delivery/reference/fehlersuche.sdk.md`.
