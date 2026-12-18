# Spatial Placement: entscheidbare Regeln statt Beispielkoordinaten

Geltungsbereich: Location-Authoring und Tool-Platzierung. Maße und Höhen: [tool-placement-and-behavior-rules.md](tool-placement-and-behavior-rules.md).


## 1. Was die Quellen tatsächlich belegen

Priorität: aktueller Nutzerauftrag und vereinbarte Produktart → passende Spezifikation → aktueller Host-Code und wirksame Konfiguration → Messung → Analogie/Entwurf.


| Befund | Belastbare Ableitung | Nicht daraus ableiten |
| --- | --- | --- |
| Locations mit Wandabschnitten folgen ihnen | Wandanker an brauchbare Präsentations-/Arbeitsflächen orientieren; Höhe relativ zur lokalen Standfläche messen | Jede Wandfläche ist geeignet; globale Raster oder Wandnähe beweisen Nutzbarkeit |
| Sitzgruppen: Wand-Ringe, Boden-Ring **plus zentraler Boden-Anker** | Für umlaufende Stationen radiale Orientierung prüfen; für gemeinsame Zentralaufgaben einen Mittelpunkt prüfen | Jeder runde Raum und jeder Boden-Selektor gehört auf einen Ring |
| Zuschauerfeld mit gemeinsamer Rotation, auch kartesische Verteilung | Gemeinsame Blickrichtung ist sinnvoll, wenn die Aufgabe eine gemeinsame Front hat | Raster seien grundsätzlich falsch; symmetrische Positionen müssten immer radial gedreht sein |
| Zero-offset-Messungen an Selektorinstanzen | Spawner-Pose und Selektorwurzel stimmen bei den gemessenen Fällen überein | Das später ausgewählte Tool habe denselben Pivot, dieselbe Rotation oder keinen Offset |
| Funktionsbeschreibungen nennen gemeinsames Arbeiten und dynamische Inhalte | Bedienseiten und Inhaltsraum reservieren und mit konkreten Varianten testen | Universelle Personenabstände, maximale Scenegröße oder ein festes Möbel je Feature |


Auch Häufigkeiten sind keine Vollerhebung: Quellen enthalten unterschiedliche Zählstände. Keine vermeintlich präzise Gesamtzahl als Beweis für eine universelle Regel verwenden.

## 2. Orientierung und Symmetrie


**SP-03 — Orientierungsvertrag.** W-Anker: lokale +Y nach oben, +Z zur vorgesehenen Bedien-/Betrachterseite. F-Anker: lokale +Z nach oben; mit den geprüften +90°-Tooloffsets ist das Tool anschließend aufrecht. Die horizontale Toolrichtung ist dann aus der **resultierenden Toolrotation** abzulesen, nicht aus dem nach oben zeigenden F-Anker-forward. Yaw nach Aufgabe bestimmen: gemeinsame Front → parallele Richtung; periphere Einzelstationen → definierte Richtung zur Arbeitszone; zentrales Rundmöbel → Menü-/Zugangsseite entscheidet, nicht Kreisform allein.

**SP-04 — Symmetrie betrifft Position und Nutzungsrichtung.** Punkte und Richtungsvektoren an der Symmetrieebene spiegeln; Spiegelung nicht durch negative Skalierung herstellen. Bei gerichteten Werkzeugen zusätzlich prüfen, ob gespiegelte Bedienseiten tatsächlich gewünscht sind. Ein runder Tisch braucht keine künstliche Blickrichtung, ein Desk mit Bedienseiten schon.

## 3. Vom Use Case zur Platzierungsentscheidung

| Use Case / Tool | Wo der Anker sinnvoll ist | Prüfbare Bedingung |
| --- | --- | --- |
| Gemeinsames Material auf Small/Medium Table | Mitte der belegten Gruppen-/Teppichzone | Tisch plus benutzte Zugangsseiten innerhalb der Zone; Kreis der Sitzenden ist nicht der Kreis der Tischanker |
| Langer Tisch / Taskdesk | Freie zusammenhängende Fläche, Längsachse nach Raumtiefe und Zugängen | Beide Arbeitsseiten erreichbar; Enden kollidieren nicht mit Glas, Cabinet oder Tür; Mittelpunkt allein genügt nicht |
| Canvas / Worldmap / Display | Gegenüber der vorgesehenen Gruppe; echte Präsentationsfläche, nicht beliebige Wand | Sicht auf aktive Inhaltsfläche; Bedienkante und Menüseiten zugänglich; gewünschte Größe passt vollständig; direkte Bedienung und Publikum getrennt prüfen |
| LearnPod / Smart Pod | Mehrseitig zugängliche Insel | Alle tatsächlich genutzten Seiten und Menüs erreichbar; nicht nur ein schmaler Frontstandplatz |
| Blox | Arbeitsbereich für erzeugte Notizen/Sequenzen | Der Spawner-Prefab allein ist kein Größenbeweis; erzeugte Inhalte und seitlicher Spawnversatz testen |
| Persona | Sichtbezug zur Aufgabe, außerhalb primärer Sichtachse | Ganze aktive Persona-Gruppe prüfen, nicht „eine menschenbreite Figur“ annehmen |
| Shelf | Sekundäre Ablage-/Gestaltungszone | Keine notwendige Arbeits- oder Bewegungsfläche verdrängen; Frontzugriff prüfen |
| Stage / wechselnde Scenes | Freie Inhaltszone mit definiertem erlaubtem Beispielinhalt | Geladene Asset-/Scene-Bounds, Ursprung und Root-Struktur prüfen; Indikatorfläche ist weder Maximalgröße noch reale Scene |
| Archive | Beim Materialzugriff, bei Einbau mit zugänglicher Bedienseite | Alle Auszüge offen + Standplatz + durchgängiger Zugang; Anzahl und Ausbaurichtung der Schubladen einbeziehen |
| Toolbox / Bin / Poster / Woolknot | Laut Nutzerweg: Entnahme, Entsorgung, Orientierung bzw. vorgesehener Ankunftsort | Entnahme-/Einwurf-/Leseseite identifizieren; Türen und Landepunkte frei; keine Funktion aus dem Namen allein erfinden |

**SP-05 — Erst Nutzungsplan, dann Kandidaten.** Pro Zone Pflichtfelder: Tätigkeit, Quelle der Zuordnung, Toolvarianten, gleichzeitige Belegung, Fokus-/Bedienrichtung, lokale Standfläche, Eingänge/Türen, gesperrte Wege und freizuhaltende Volumen. Unbekannte Gruppengröße als unbekannt ausweisen; keine ausgedachte Kapazität bestätigen.

**SP-06 — Alternative und gleichzeitige Belegung unterscheiden.** Verschiedene Tooloptionen desselben Selektors sind Alternativen (`_clearBeforeSend` entfernt die alte Instanz). Dafür braucht man die Vereinigung der zulässigen Hüllen als Freihaltebereich, nicht mehrere gleichzeitig aufgestellte Tools. Zwischen verschiedenen Selektoren hingegen repräsentative **gleichzeitige** Kombinationen prüfen. Dichte Selektorverteilung beweist keine konfliktfreie Vollbelegung.

## 4. Geometrische Entscheidungsregeln

**SP-07 — Bodenbezug lokal.** Standhöhe auf der tatsächlichen begehbaren Oberfläche einschließlich Plattformen/Teppich bestimmen. Selektor/Tool/Trigger vom Bodenray ausschließen. Probe neben dem Marker ist eine Gegenprobe, kein universell sicherer Offset von 0,8 m. An Stufen und dünnen Teppichen mehrere Proben verwenden.

**SP-08 — Krümmung über die ganze Breite testen.** Ein Strahl hinter dem Anker bestätigt nur den Abstand an einem Punkt. Für einen ideal kreisförmigen konkaven Wandquerschnitt mit Radius R und Tool-Halbbreite a braucht die rückwärtige Toolkante mindestens die Pfeilhöhe `R − sqrt(R² − a²)` Rücksprung gegenüber der Tangente, plus benötigte Reserve. Für `a > R` passt diese Breite in keinen vollständigen Kreisquerschnitt. Tooloffset und Rückkantentiefe gehören in die Rechnung. Bei nichtkreisförmigen oder höhenabhängigen Wänden direkt gegen die Meshgeometrie prüfen. Ein gemessener Einzelwert einer konkaven Wand ist **kein allgemeiner Mindestabstand**.


**SP-09 — Drei Volumen getrennt halten.** Körper (aktuelle Variante), Bewegung (z. B. Archive-Auszug), Nutzung (Stehen, Greifen, Blick, Material) getrennt messen. Schattentexturen, Glow, Menüs, LODs, Inhaltsindikatoren und dynamisch entstehende Geometrie gesondert klassifizieren. Ein Gesamt-Renderer-AABB ist nur ein Vorfilter. Bei Konflikt echte Meshes/Collider prüfen; ohne getesteten Inhalt bleibt ein dynamisches Tool `UNVERIFIED`.

**SP-10 — Abnahme ist konjunktiv.** Ein freigegebener Kandidat braucht passenden Funktionsort **und** richtige Konfiguration/Spawnpose **und** Körper-/Bewegungsraum **und** Bedienzugang **und** Sicht **und** kompatible gleichzeitige Nutzung. `keine gemessene Kollision` erfüllt nur einen Teil. Numerische Reserven immer mit Herkunft angeben (Nutzeranforderung, Spezifikation oder Entwurf), nicht als Produktnorm erfinden.

**SP-11 — Konflikte nicht verstecken.** Wenn geforderte Standardauswahl und vorhandene Geometrie unvereinbar sind: Konflikt nennen und Optionen getrennt anbieten (anderer Ort, freigegebene Größenvariante, anderes Nutzungslayout). Standard-Prefabs nicht global verkleinern.


## 5. Gemessene aktuelle Toolprofile

Aus `BUTTON_AddNewTool.prefab` und aktiven Meshes, Editorstand der RAUM-App. Meter, Reihenfolge X/Y/Z. Keine allgemeine Runtimegarantie; wirksame Workspace-Konfiguration hat Vorrang.


| Tool | PositionOffset / RotationOffset | Relevante Geometrie ohne Schatten |
| --- | --- | --- |
| Canvas | (0; 0,319; 0,005) / (0;0;0) | Rahmen 1,828 × 1,260 × 0,014; Stift/Sticky seitlich zusätzlich |
| Blox | (1,326; 0,714; 0,230) / (0;180;0) | Im Prefab nur Bedienreste; erzeugte Inhalte nicht vermessen |
| Display | (0;−1,05;0) / (0;0;0) | Backdrop 6,405 × 3,603; Größe durch DisplayConfig veränderbar |
| Table small | (0;0;0) / (90;0;0) | Platte Ø 1,20; Plattenoberkante lokal ca. 0,75 |
| Table medium | wie small | Platte Ø 2,40; Plattenoberkante lokal ca. 0,75 |
| Table large | wie small | Platte 6,633 × 2,40, nicht bloß „etwas größerer runder Tisch“ |
| Taskdesk | wie small | Körper ca. 2,90 × 1,00 Grundfläche; Oberkante ca. 0,95; Menüs auf zwei Seiten |
| Worldmap | (0;−1,05;0) / (0;0;0) | 3,385 × 2,064 × 0,075 |
| Shelf | (0;0,205;0) / (0;0;0) | Einheit 2,553 × 1,363 × 0,301; separater Rahmen |
| Stage | (0;0;0) / (90;0;0) | Bodenindikator 8,34 × 8,34, wirklicher Inhalt variabel |
| Persona | (0,005;−1,05;0,04) / (0;0;0) | Figurengruppe ca. 5,755 breit; weitere Projektionsgeometrie 6,244 breit |
| LearnPod | (0;0;0) / (90;0;0) | Rahmen 1,45 × 2,469 × 1,45, lokal um y=1,489; Oberkante ca. 2,724 |

## 6. Testausgabe und Abschluss

Ergebnisse pro Kandidat mit Quellen und Methode: `FAIL` bei bestätigter Verletzung, `REVIEW` bei konservativem Verdacht, `UNVERIFIED` bei fehlendem Inhalt/Bedientest, `PASS_SCOPED` nur für explizit getestete Bedingungen. Bedienung und Multiplayer sind keine Nebenprodukte eines Editor-Meshtests. Neue Positionen nur innerhalb des Änderungsauftrags speichern; bei Diagnose Bestandszustand und Dirty-Status erhalten.

## Ergänzungen aus Platzierungsregressionen

**SP-13 — Optische Montagegruppen.** Nebeneinander montierte Elemente auf gemeinsame sichtbare Mittel-/Kantenhöhe prüfen; jeweilige Wandnormalen und Flächenmitten auf dieser Höhe neu bestimmen. Unterschiedliche Pivot- oder lokale Bodenbezüge dürfen keine unbeabsichtigte Staffelung erzeugen.

**SP-14 — Kontaktschatten separat freistellen.** Den signierten Abstand des echten Shadowmeshs über seine gesamte Fläche prüfen; S6/S7 betreffen dessen 2–5-mm-Reserve, nicht blind den Spawnerpivot. Bei fehlendem Hostmesh bleibt die native Shadowplane-Abnahme offen.

**SP-15 — Marker an ihre Funktion binden.** Sitz-/Snap-/Teleportmarker haben einen nachweisbaren Besitzer und eine passende Ziel-/Visualpose. Beim Entfernen eines Sitzes dessen gebundene Marker und Referenzen mitbereinigen.

**SP-16 — Scene-Pflichtplatz.** Mindestens ein Floor-Spawner muss das vorgesehene Scene-Volumen in Breite, Tiefe und Höhe ohne Durchdringung tragen; Stage-Indikator und FBX-Gruppe sind nicht die reale Scene. Fehlt dieser Platz, den Architekturkonflikt melden, keine kosmetische Selektorverschiebung.


**SP-17 — Selektoren an gekrümmtem Glas.** Der Winkelabstand benachbarter Selektoren muss mindestens der Display-Spannweite der größten aktiven Variante entsprechen (Ergänzung zu SP-08); der geschlossene Vorhang ist Hindernis, die Tiefe ergibt sich aus der Display-M-Sehne am geschlossenen Vorhang. Halbbreiten der Varianten: Canvas 0,91, Shelf 1,28, Worldmap 1,69, Persona 2,88, Display L 3,20 m; passt eine Variante nicht, Konflikt offenlegen statt Selektoren abzuschalten (siehe SP-11). Bei Unklarheit zwei Varianten schaltbar halten.



