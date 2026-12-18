# Gemeinsame Setup-Checkliste für Agent und Nutzer

Bei einem neuen Location-Setup oder einer fortgesetzten Setup-Änderung eine lesbare `SETUP_CHECKLIST.md` im Location-Projekt anlegen beziehungsweise aktualisieren. Sie ist der gemeinsame Arbeitsstand, kein zusätzliches Genehmigungsverfahren. Vorhandene Nutzerentscheidungen übernehmen; nur Aufgaben im beauftragten Umfang aktiv führen.

## Status und Nachweise

Je Anforderung getrennt festhalten:

| Anforderung / gewünschtes Verhalten | Umsetzung | Lokal geprüft | RAUM / VR bestätigt | Offen / nächster Schritt |
|---|---|---|---|---|
| Konkrete Nutzeranforderung | offen / geplant / eingebaut / blockiert / entfällt | nicht geprüft / bestanden / fehlgeschlagen + Nachweis | nicht geprüft / bestanden / fehlgeschlagen + Version und Quelle | Lücke, Abhängigkeit und konkrete nächste Handlung |

Im Kopf stehen Location-/Bundleversion, Unity-Version, verwendeter Bauteil-Stand oder Commit/Hash, letzter Prüfzeitpunkt und Pfade zu Szene/Modell/Build. Bei fehlendem Remote-Zugriff den lokalen Snapshot als solchen nennen. Evidenz mit getesteter Version verbinden. Ein älterer VR-Erfolg gilt nicht automatisch für ein neues Bundle.

Eine Editor-Konfiguration oder ein erfolgreicher Build bestätigt keine native Bedienung. Direkte UnityEvents/Setter, synthetische Physik, native Hand-/Grip-Eingabe, Multiplayer/Late Join und Geräteausführung getrennt benennen. Eine Nutzerfehlermeldung setzt die betroffene Host-Abnahme auf **fehlgeschlagen**, auch wenn ein lokaler Teiltest weiterhin besteht. Die zugrunde liegende Ursache nicht ohne Nachweis als geklärt markieren.

## Umfang beim Setup abgleichen

Nur relevante Punkte übernehmen; nicht beauftragte Funktionen mit kurzer Begründung als entfällt kennzeichnen, statt sie zusätzlich zu bauen.

- **Bestand und Vertrag:** verfügbare Komponenten/Host-Version, ursprüngliche Anforderungen, offene Fähigkeiten. Die Fähigkeiten gegen den Bestand des tatsächlich verwendeten Stands prüfen, nicht aus einem älteren Stand ableiten; ein veralteter Katalog führte zu falschen „Lücke“-Einträgen (Beleg: anonymisierte Projektfälle). Harte Regel: vor Arbeitsbeginn den aktuellen Stand laden.
- **Architektur:** Maße/Koordinaten, Stufen, Sitz- und Stehflächen, Türen/Schwenkräume, Wege hinter und vor Bestuhlung, Collider und Licht-UVs; reale Wandstärke und überlappungsfreie Konturen an Rundungen/Übergängen.
- **Spawner:** pro tatsächlich verwendeter Familie Anzahl, konkrete Konfiguration, Referenzen/IDs, Spawn-Offsets, Standort/Zweck, Höhe zur richtigen Bodenebene, Wandnormalen, Freiraum und reale Instanz im Host. Bei Säulenmontagen die tatsächlich sichtbare Montagefläche auf Montagehöhe zentrieren, nicht pauschal die Gesamt-Bounding-Box; seitliche Montagen mitprüfen.
- **Interaktion:** gewünschte Geste zuerst benennen (Handkontakt, Grip/Ziehen, Pointer, Slider). Gelenkachse/Limits, Zustands-Writer, Collider/Rigidbody/Layer, Zugriff/Rollen, lokale Ereignisse, tatsächliche Eingabe und Netzwerkzustand prüfen. Ein Touch-Toggle ersetzt keine verlangte greifbare Scharniertür.
- **Audio/Voice:** Raum- und Bühnenzonen, Türverbindungen, getrennte Quellen, lokale Listener-Auswertung und Zustandskombinationen. Spawner-Platzierung oder ein EditorOnly-Volumen ist keine Audiofunktion.
- **Licht/Material:** Vorschlag, Nutzerentscheidungen und implementierter Stand unterscheiden; Grundlicht/Bake einschließlich angeforderter AO, frische Bake-Ausgaben nach der letzten Geometrieänderung, Material-/Probe-Nachweise, dynamische Parameter und eventuelle Mood-Verbindung getrennt führen.
- **Persistenz:** geforderte Werte, Session-Sync, Late Join und dauerhafter Savestate getrennt prüfen; keine Fähigkeit aus ähnlich benannten Komponenten ableiten.
- **Lieferung:** gesicherte Szene, aktuelle Plattform-Bundles, Inhalts-/CRC-Prüfung, passende Film-/Testnachweise, lokaler versus tatsächlicher Host-/Gerätetest.
- **Verteilung:** Tools und Plus sinnvoll über die Nutzfläche und je Zimmer verteilen; die Zählung belegt der Audit, die Eignung der Verteilung ist eine Nutzer-Quittung bei der Begehung.

## Pflege und Abschluss

Nach Änderungen betroffene Zeilen und die zugehörigen Nachweise aktualisieren. Bei einer neuen Nutzerkorrektur die aktuelle Anforderung ersetzen/präzisieren und die Änderung kurz datieren; widersprüchliche alte Häkchen nicht als aktuellen Sollstand behalten. Keine pauschale Aussage „alle Spawner fertig“, wenn nur Marker existieren oder die Host-Prüfung fehlt: Konfigurationsstand und beobachtete Laufzeitfunktion nennen.

Verwirft der Nutzer einen Umbau ausdrücklich, den Umbau **nicht flicken**, sondern von der letzten abgenommenen Version neu ableiten; Altteile reversibel deaktivieren statt löschen und vor riskanten Pässen die Szene als Backup sichern. Selbst gewählte Maße (Fugen, Deckelstärken, Griffe) nie als Nutzerfreigabe behandeln; eine Nutzer-Designreferenz hat Vorrang.

Bei Blockaden die konkret fehlende Komponente/API oder den beobachteten Fehler, verwendete Quelle und nächsten Schritt dokumentieren. Weiter mögliche Arbeit fortsetzen. Eine Prozentzahl oder X/Y-Angabe muss ihre Bedeutung nennen, etwa „Konfiguration lokal geprüft“; sie darf nicht als Gesamtfertigstellung erscheinen, solange eine wesentliche Nutzerfunktion aussteht.

**Szenen ohne Umgebung liefern kein Vorschau-Licht mit (Red Flag, Sicherheit niedrig).** Kommt eine Szene ohne eigene Umgebung in eine Location mit eigenem Licht, ohne Directional Light, Reflection Probe und eigene Umgebungslicht-Einstellungen ausliefern; Licht für Vorschaubilder nur vorübergehend bauen und vor dem Export entfernen, sonst beleuchtet es die Location vermutlich zusätzlich und erzeugt doppelte Schatten. Ob Licht und Render-Einstellungen eines Zusatzinhalts im Host wirken, ist nicht belegt (offene Frage an das SDK-Team): die Annahme dem Nutzer nennen. Eine eigene Grundbeleuchtung im Material (Abschnitt „Zusatzinhalte ohne Raumlicht“ der Datei [visual-quality.md](../../lookdev/reference/visual-quality.md)) ist davon nicht berührt.

## Zusätzliche Zeilen bei Spawnern und Sensorzonen

Den Platzierungs-Prüfdurchgang mit vier separaten Zeilen führen: (1) Collider/Trigger/Query- und Kontaktfilter, (2) Besitzer-/Poseprüfung von Sitz-/Snap-/Teleportmarkern, (3) sichtbare Fluchten zusammengehöriger Montagen, (4) Shadowplane-Freistellung einschließlich Hostvarianten. Ein reiner Komponenten-/Stückzahltest darf diese Zeilen nicht abhaken.

## Gate-Zeilen für Welten (Format und Prüfung: mode-and-checklist.md)

Format, Prüfart-Tags, Anweisungs-Bilanz und Belegdateien beschreibt [mode-and-checklist.md](../../../shared/core/reference/mode-and-checklist.md). Zusätzliche Zeilen bei Welten:

- **Licht/Material:** gestalterische Abnahme ist Nutzerurteil; Status „Nutzer-Abnahme offen“, bis ein wörtliches Nutzer-Zitat samt Version vorliegt. Beleg: Bildpaar Referenz | Unity-Render, gleicher Blick, Pfade.
