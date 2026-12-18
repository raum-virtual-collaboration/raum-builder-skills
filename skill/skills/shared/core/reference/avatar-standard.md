# RAUM-Avatar-Standard

Verbindlich für jede Darstellung, Messung und Prüfung mit Personen im Raum: three.js-Ansichten, Platzierungs-Previews, Sichtlinien-/Reichweitentests, gerenderte Szenen und Bildgenerierung. Grund: In Ansichten tauchen sonst leicht Avatare mit Armen und Beinen auf.

## Körperform

- **Schwebende Büste ohne Arme und ohne Beine.** Der Körper endet an der Büstenkante. Dazu kommen **zwei frei schwebende Hände** vor der Büste. Das gilt ohne Ausnahme.
- Keine generischen Menschenfiguren, Mannequins, Capsules mit Gliedmaßen oder Humanoid-Rigs als Platzhalter. Steht keine RAUM-Büste zur Verfügung, stattdessen eine neutrale Büste ohne Gliedmaßen in denselben Maßen verwenden.
- **Maßstabsfiguren in DCC-Renders** (Blender, Maya) sind ebenfalls die Büste (Augen 1,62 m, Bezug 1,78 m), keine Ganzkörperfiguren. Eine 1,8-m-Ganzkörperfigur mit Beinen als Maßstab ist falsch.
- Keine übergroßen Köpfe und keine Puppengröße: Die Figur hat Lebensgröße, reduziert auf die Büste.

## Maße (stehend)

| Merkmal | Höhe über der begehbaren Fläche |
|---|---|
| Bezugsperson | 1,78 m |
| **Augenhöhe** | **1,62 m** (Festwert); im Client gemessen: Kamera bei 1,60 m |
| Kopfoberkante (inkl. Mütze) | ca. 1,75–1,80 m |
| Schulterlinie | ca. 1,45 m |
| Büstenkante unten (Torso-Ende) | ca. 1,16 m |
| Schulterbreite | 0,35 m |
| Hände (schwebend) | typisch 0,9–1,3 m |

**Sitzend:** Augenhöhe ca. 1,20 m, Büstenkante ca. 0,75–0,80 m, also knapp über der Sitzfläche (0,45 m) und unter der Oberkante der Stuhllehne (`Tool_Chair` 1,08 m).

Die Messwerte stammen aus dem RAUM-Client (Renderer-Bounds von LocalAvatar und Stuhl im Play-Mode). Höhen immer ab der tatsächlichen begehbaren Oberfläche messen, siehe [SP-07](../../../locations/setup/reference/placement-decision-rules.md).

## Anwendung

- **Sicht- und Klickprüfungen** (Raster-Raycasts, Blickpunkte) werden auf **1,62 m** Augenhöhe gerechnet, nicht auf 1,8 m. Ältere Messungen auf 1,8 m liegen zu hoch und belegen die Sicht auf Standardhöhe nicht.
- **Reichweite und Bedienung** gehen von den schwebenden Händen aus, nicht von einer Armlänge. Bedienflächen liegen im Handband von etwa 0,9 bis 1,3 m. Wie weit die Hände reichen und wie groß ein Bedienelement sein muss, steht im Abschnitt „Reichweite und Größen“.
- **Kollision und Durchgang:** Die Büste hat keinen Beinraum. Der begehbare Bereich wird trotzdem als Personen-Footprint geprüft, weil der Nutzer real steht.

## Reichweite und Größen

Ein Bedienelement ist nur brauchbar, wenn der Nutzer es erreicht **und** trifft. Beides wird gerechnet, nicht geschätzt. Die Zahlen unten sind aus Quellcode und Token-Dateien belegt; alles andere steht als **UNVERIFIED** da.

### Reichweitenmodell

Ursprung ist der **Kopf am Stehpunkt** (Spawn, Teleportziel, Sitz). Gemessen wird die Strecke vom Kopf zur Bedienfläche, waagerecht und in 3D. Es gibt keine Armlänge, die Hände schweben (siehe oben).

| Stufe | Wert | Beleg |
|---|---|---|
| Komfortable Reichweite | **0,45 m** vor dem Kopf | Token `ArmReichweiteM` = 0,45 m, bequem bei angewinkeltem Arm; Richtwert für Nah-UI: 0,42 m (Meta, dort zitiert) |
| Grenze | **0,60 m**: darüber kaum erreichbar | Nutzerbefund 14.11. im selben Token: über 60 cm weg von der Kamera sei es „kaum zu erreichen“ |
| Lesedistanz Nahfeld | 0,60 m | `NearDistanceM`; Lesen reicht weiter als Greifen, Lesedistanz ist keine Reichweite |

- Bedienung (Hand, Greifen, Drücken) liegt **innerhalb von 0,45 m**, höchstens 0,60 m, vom Kopf eines Stehpunkts. Der Rest ist Anzeige oder wird per Laser bedient (Laser-Ziele: siehe Größentabelle).
- Höhe: das Handband 0,9–1,3 m (siehe oben). Das Band liegt unterhalb der Augen; je steiler die Fläche nach oben oder unten liegt, desto weiter ist der Weg. **OFFEN/UNVERIFIED:** Neigung des Bandes ist in RAUM nicht festgelegt, eigene Messung im Headset nötig.
- **Seitenreichweite:** **OFFEN/UNVERIFIED.** Es gibt keinen belegten Wert für seitlich versetzte Flächen (z. B. ein Pult-Flügel 0,85 m seitlich). Vorgehen bis zur Messung: Die Strecke Kopf zur Fläche muss 0,60 m einhalten, also zählt der seitliche Versatz voll mit (Strecke = Wurzel aus Vorwärts² plus Seitwärts²). Seitlich liegende Bedienelemente bekommen einen eigenen Stehpunkt. Eine Seitenreichweite wird nicht erfunden.
- Abstand Kopf zu Tischkante am Stehpunkt: in RAUM nicht festgelegt, **OFFEN/UNVERIFIED**. Der Collider des Tisches hält den Kopf möglicherweise zurück; die Reichweite ab Kante ist dann kleiner als oben.

### Größentabelle

Formel (Sehwinkel `a`, Distanz `d`): **Kante = 2 · d · tan(a / 2)**.

| Größe | Winkel | 0,42 m | 0,60 m | 1,0 m | 1,8 m | 3 m | 6 m |
|---|---|---|---|---|---|---|---|
| **Trefferfläche** (Hand und Laser) | 3° | 22 mm | 31 mm | 52 mm | 94 mm | 157 mm | 314 mm |
| Schrift, kleinste (Minimum) | 0,6° | 4,4 mm | 6,3 mm | 10,5 mm | 18,8 mm | 31 mm | 63 mm |
| Schrift Label | 0,955° | 7,0 mm | 10 mm | 16,7 mm | 30 mm | 50 mm | 100 mm |
| Schrift Fließtext | 1,194° | 8,8 mm | 12,5 mm | 20,8 mm | 37,5 mm | 62,5 mm | 125 mm |

- **Trefferfläche:** Latte ist 3° Sehwinkel (im Quellcode doppelt belegt: Apple WWDC23 10073, 60-pt-Touch-Target; Meta, 22 mm auf 0,42 m). Der Wert hängt von der Distanz ab, nicht von einem festen Verhältnis wie „48 dp“. Gerechnet wird mit der Distanz, aus der **bedient** wird.
- **Laser:** Das Token `TapSlopDeg` = 1,5° ist die Zitterschwelle des Strahls. Ein Laser-Ziel ist daher mindestens 3° breit (2 · 1,5°), also dieselbe Kante wie in der Zeile Trefferfläche, gerechnet mit der Laser-Distanz (3 m: 157 mm).
- **Sichtbare Größe und Trefferfläche sind zwei Werte.** Trefferkante = größerer Wert aus sichtbarer Kante und Mindestkante. Eine kleine Grafik bekommt einen unsichtbaren Rand (Hitslop), die sichtbare Größe bleibt unberührt. Der Rand darf nicht in den Nachbarn ragen.
- **Schrift:** Label 0,955° (10 mm auf 0,6 m), Fließtext 1,194° (12,5 mm auf 0,6 m). Das Minimum für die kleinste Schrift ist 0,6° (dort als Minimum für lesbaren Text auf Android-XR-Brillen belegt). Beispiel: 2,3 mm Schrift auf 0,6 m (0,22°) war im Headset unlesbar. Die Lesedistanz ist die Distanz des **Standorts**, nicht die Tischmitte.
- **Abstand zwischen Knöpfen** (Mitte zu Mitte): mindestens `LockM` = 25 mm, sonst rasten Nachbarn gegenseitig ein und flackern. Für den SDK-`InteractiveButton` (einfacher Trigger, kein Einrasten) gilt als Faustregel: Lücke zwischen den Trefferflächen mindestens eine Kante. Diese Faustregel steht nicht im Quellcode, sie ist eine Empfehlung (**UNVERIFIED**).
- **Druck von vorn:** Berührung ab `TouchDepthM` = 10 mm, Druck ab `PressDepthM` = 6 mm vor der Fläche. Bedienflächen sind von vorn erreichbar, nicht von hinten oder von der Seite.
- **Nicht getestet:** Alle Werte bei 1,8 m und mehr sind Rechnung aus der Formel, **nicht im Headset getestet**. Greifobjekte: keine belegte Mindest- oder Höchstgröße in RAUM, **OFFEN/UNVERIFIED**; bis zur Messung gilt für den Griffpunkt die Trefferkante der Tabelle und die Reichweite oben.

### Tischtiefen-Regel

Auf einer großen Fläche wird nur bedient, was ein Stehpunkt erreicht. Der Rest ist **nur Anzeige**.

1. Lege die Stehpunkte (Teleportziele) fest, meist an den Kanten.
2. Bedienzone je Stehpunkt: Strecke Kopf zur Fläche höchstens 0,45 m (Grenze 0,60 m).
3. Jedes Bedienelement liegt in mindestens einer Bedienzone, sein Griff- oder Drückpunkt ebenfalls.
4. Alles außerhalb: Anzeige (kein Collider mit Interaktion) oder eigener Stehpunkt näher dran.

Rechenbeispiel, Kartentisch 6 m × 3,6 m, Stehpunkte an den langen Kanten, Kopf über der Kante angenommen (UNVERIFIED, siehe oben):
- Bedienstreifen je langer Kante: 0,45 m tief, mit Grenze 0,60 m.
- Von 3,6 m Tiefe sind 2 · 0,45 = **0,90 m** bedienbar (mit Grenze: 1,20 m). Die Mitte, **2,70 m** (mit Grenze 2,40 m), ist nur Anzeige. Die Tischmitte liegt 1,8 m von jeder Kante entfernt, das ist das Dreifache der Grenze.
- Entlang der 6-m-Kante deckt ein Stehpunkt je Bedienstreifen nur 0,9 m Breite (Kreis mit Radius 0,45 m): Für durchgehende Bedienung braucht es etwa alle 0,9 m ein Stehziel, sonst gibt es Lücken. Wer weniger Stehpunkte will, verkleinert die Bedienzone auf die Stehpunkte.
- Wird eine Mitte doch gebraucht: Tisch schmaler machen (Tiefe höchstens 1,2 m bei Zugang von beiden Seiten, 0,6 m bei Zugang von einer Seite) oder die Bedienelemente an die Kante legen.

## Aktionen und generierte Bilder

- **Jede Aktion nur mit den schwebenden Händen.** Schachfigur setzen, an den DJ-Decks arbeiten, durch die Haare fahren, jubeln, Sport: Die Hände schweben frei am Objekt oder am Kopf, die Büste bleibt aufrecht und still. Genau bei solchen Aktionen erfinden Bildmodelle Arme, deshalb werden sie ausdrücklich an die Hände gebunden. Rollen über Hände und Blick formulieren ("Hand über einer Figur"), nicht über Körperbewegung ("springt zum Korb", "Arme in die Luft").
- **Personen nur dort, wo eine 3D-Referenz im Bild steht.** Jede Figur braucht einen sichtbaren Büstenplatzhalter in der Render-Platte. Wo keiner steht oder er winzig bzw. verdeckt ist, erfinden Modelle ganze Personen mit Beinen. Der Prompt nennt die exakte Personenzahl und verbietet Personen an jeder anderen Stelle, auch im Hintergrund, hinter Glas und in Spiegelungen.
- **Verdeckte Büsten** zeigen nur ihren sichtbaren Teil. Ein Körper darunter oder dahinter wird nie ergänzt.

## Prüfung vor jeder Abgabe

1. Jede Personenfigur in Ansicht, Szene oder Bild hat **keine Arme und keine Beine**, auch bei Aktionen. Die Hände schweben getrennt.
1a. Die Zahl der Personen im Bild ist gleich der Zahl der Büstenplatzhalter. Es gibt keine Figur ohne 3D-Referenz.
2. Die Augen- bzw. Kameraposition liegt bei 1,62 m (±0,03 m) über der begehbaren Fläche, sitzend bei ca. 1,20 m.
3. Die Büstenkante liegt bei ca. 1,16 m, die Schulterbreite bei 0,35 m.
4. Figur und Maße stammen aus diesem Standard oder aus dem RAUM-Avatar. Eigene Proportionen sind nicht erlaubt.
5. **Reichweiten- und Größenprobe**: Strecke Kopf des Stehpunkts zum Collider ≤ 0,45 m (Grenze 0,60 m); Trefferkante ≥ 2 · d · tan(1,5°) für die Bediendistanz d; Mitte-zu-Mitte-Abstand benachbarter Knöpfe ≥ 25 mm; kleinste Schrift ≥ 0,6°. Beleg: Tabelle mit Stehpunkt, Collider, d, Ist-Kante, Soll-Kante je Zeile.

Weicht eine bestehende Ansicht ab, wird sie gegen diesen Standard korrigiert, nicht der Standard an die Ansicht angepasst.
