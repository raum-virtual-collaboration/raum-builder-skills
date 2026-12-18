# Visual Quality: PBR-Sets, Realscale, Texeldichte, Lightmaps

Nur Werte, die sich aus vorhandenen Dokumenten oder einer genannten Rechnung ergeben. Wo eine Zahl nicht belegt ist, steht „Richtwert“ oder REVIEW.

Zielzustand: Alle Materialien haben ein PBR-Set und sind passend zum zu erzielenden Look eingestellt. Alle Texturen haben Realscale (UV 1 m entspricht 1 m Textur, korrekte Texelgröße). Lightmaps sind vorhanden, in qualitativer Auflösung und mit einheitlicher Texelgröße.

Abgrenzung: Bei UV und Textur geht es hauptsächlich um eine realistische Größendarstellung, beim Texel um eine Mindestauflösung, damit nichts matschig wirkt. Realscale prüft also die **Größe** (was die Textur abbildet), die Mindest-Texeldichte prüft die **Auflösung** (Untergrenze gegen Matsch). Beides sind getrennte Prüfungen.

Welche Zeilen in welchem Modell-Modus gelten: [model-modes.md](model-modes.md) (Bauen nach Vorlage, freie Gestaltung).

## PBR-Set je Material

> **PBR-Set** Jedes Material hat ein vollständiges PBR-Set und ist passend zum zu erzielenden Look eingestellt.
> Zweck: ein Material verhält sich im Licht physikalisch plausibel und wirkt wie die Referenz, statt nur eine Farbe zu tragen.
> Messung: `python3 scripts/mesh_qa.py scene $AUDIT --check pbr --name vis-pbr` (Maps je Material aus `materials[]` des Szenen-Audits gegen die Liste unten; fehlende Map bei Material mit Textur FAIL, Material ohne jede Textur und fehlende Normal Map REVIEW).

Welche Maps ein volles Set bilden, soweit die vorhandenen Dokumente sie nennen (nichts darüber hinaus erfunden):

| Map | Farbraum / Kanäle | Beleg im Bestand |
|---|---|---|
| Base Color (Albedo) | sRGB | Unity-URP-Konvention für Farbtexturen |
| Metallic-Smoothness | linear, Metallic in R, Smoothness in A; `1 - roughness` nicht nochmals anwenden | Unity-URP-Konvention; liegt nur eine Roughness-Map vor, wird sie invertiert in den Alphakanal gelegt (Smoothness = 1 − Roughness) |
| Ambient Occlusion | in die Albedo- oder Occlusion-Map auf UV0 gebacken (bewegliche Objekte haben keine Lightmap) | [content-guide.md](../../../shared/core/reference/content-guide.md) §2.6 |
| Emission, nur bei leuchtenden Materialien | sRGB | Unity-URP-Konvention |

Offen (REVIEW): eine Normal Map ist in den vorhandenen Dokumenten nicht als eigene Pflicht-Map genannt; sie nennen nur, dass ein prozeduraler Bump-Node nicht mit der GLB reist ([material.md](material.md), Abschnitt Blender-PBR und UV-Verträge). **Ausnahme ohne Textur-Maps (REVIEW statt FAIL):** Ein Material ohne jede Textur-Map (Flächenfarbe, Unlit wie LED, Shader-Graph-Material) ist **REVIEW** statt **FAIL**; `mesh_qa.py` nennt den Grund (Flächenfarbe, Unlit oder Shader Graph) im Befund, im Bericht steht die Gestaltungsbegründung. Ein unvollständiges Set mit mindestens einer Map bleibt FAIL. „Passend zum Look“ ist ein gestalterisches Urteil: Nutzer-Abnahme mit Bildpaar Referenz zu Unity-Render ([content.md](../content.md), Abnahme-Gates), kein Skript-Urteil.

## Realscale

> **Realscale** UV0 ist metrisch: 1 m UV entspricht der realen Größe, die die Textur abbildet. Die Kachelgröße in m je Material ist eine Pflichtangabe; ohne sie gilt das Maß als „nicht verifiziert“ (Regel „Unbekanntes Texturmaß“ in [material.md](material.md)). Abweichung über 10 % ist ein Befund (Richtwert).
> Zweck: eine realistische Größendarstellung der Oberflächen.
> Messung: `python3 scripts/mesh_qa.py scene $AUDIT --check realscale --name vis-realscale` (UV0-Kachel je Renderer in Metern gegen die angegebene Kachelgröße des Materials; Toleranz 10 %, mit `--realscale-tolerance` überschreibbar; fehlende Kachelgröße FAIL).

## Mindest-Texeldichte

> **Mindest-Texeldichte** Jede Fläche erreicht die Mindest-Texeldichte ihrer Klasse (Tabelle unten). Nur eine Untergrenze: eine Obergrenze gibt es nicht, sie regelt das Speicherbudget.
> Zweck: eine Mindestauflösung, damit nichts matschig wirkt.
> Messung: `python3 scripts/mesh_qa.py scene $AUDIT --check texel --name vis-texel` (Texel je m auf UV0 je Renderer gegen das Minimum der Klasse, in die der kleinste erreichbare Kopfabstand fällt; Minimum aus der Formel unten, mit `--render-scale` für den Projektwert; unter dem Minimum FAIL, unbekannte Klasse REVIEW).

**Herleitung (Formel, kein Literal im Script).** Quellen, als Text: „Hersteller-Angabe zum Panel“ (25 Pixel je Grad bei 2064 x 2208 je Auge, Quest 3) und „Hersteller-Entwicklerdoku Render scale“ (Standard-Renderauflösung 1680 x 1760 je Auge bei Render-Scale 1,0).

- Effektiv: 25 * 1680 / 2064 = 20,3 Pixel je Grad.
- Ein Bildpixel deckt im Abstand d (m) die Strecke d / (20,3 * 57,3).
- Ziel „1 Texel = 1 Pixel“: **1166 / d** px je m.
- Minimum „1 Texel höchstens 2 Pixel“: **583 / d** px je m.
- Über 1432 / d (Panel-Grenze) bringt nichts.
- d ist der kleinste Abstand, den der Kopf zur Fläche erreicht. Ändert das Projekt die Render-Scale, rechnet das Script mit dem Projektwert.

| Klasse | kleinster Kopfabstand | Minimum | Ziel | Rechenwert Minimum |
|---|---|---|---|---|
| A Greifobjekte, Bedienelemente, Text | 0,5 m | 1024 px/m | 2048 px/m | 1166 |
| B Nahbereich: Möbel, Türen, Wände am Laufweg | 1 m | 512 px/m | 1024 px/m | 583 |
| C Raumflächen: Boden, Wände ohne Herantreten | 2 m | 256 px/m | 512 px/m | 291 |
| D Fern: hohe Decken, unerreichbare Architektur | 4 m | 128 px/m | 256 px/m | 146 |
| E Environment | ab 10 m | 64 px/m | 128 px/m | 58 |

Die Stufen sind die dem Rechenwert nächstgelegene Zweierpotenz (Klassen A bis D knapp darunter: ein Texel deckt bis rund 2,3 Pixel; Klasse E knapp darüber). Liegt eine Fläche unter dem Minimum ihrer Klasse, ist die Zeile nicht bestanden. Die Klasse je Objekt kommt aus dem Audit (kleinster erreichbarer Abstand) oder als Angabe mit Nutzer-Zitat.

## Lightmaps

> **Lightmaps** Lightmaps sind vorhanden, in qualitativer Auflösung und mit einheitlicher Texelgröße. Der Bereich ist der Bestandswert **10 bis 20 Texel je m** (Content Guide: [content-guide.md](../../../shared/core/reference/content-guide.md); dort stehen Größe und weitere Bake-Werte, hier nicht wiederholt). „Einheitlich“ heißt: größte zu kleinster Dichte innerhalb einer Location höchstens Faktor 2. Außerhalb des Bereichs ist es eine Anmerkung (REVIEW).
> Zweck: gleichmäßige Lichtqualität ohne sichtbare Dichtesprünge zwischen Flächen.
> Messung: `python3 scripts/bake_params_diff.py uniform $AUDIT --name vis-lightmap` (`lightmap_texel_per_m` aller statischen Renderer des Szenen-Audits; ein statischer Renderer ohne Lightmap FAIL, größte gegen kleinste Dichte über Faktor 2 und Werte außerhalb 10 bis 20 REVIEW; `--range` und `--factor` überschreibbar).

Der Bereich lässt sich nicht aus der Display-Auflösung ableiten (weiches, gefiltertes Licht). Die Werte des Bake-Parameter-Lookups in [content.md](../content.md) bleiben unverändert; Werte außerhalb von 10 bis 20 werden dort wie hier angemerkt, nicht abgelehnt.

## Licht und Emission per Skript, geschlossene Räume

- **Emission per Skript in URP (Fallstrick).** Bei per Skript erzeugten URP-Materialien mit Emission `globalIlluminationFlags` auf `RealtimeEmissive` oder `BakedEmissive` setzen, nicht auf `None`; sonst entfernt URP das Keyword `_EMISSION` wieder, und Lampen oder Neonflächen leuchten nicht.
- **Geschlossene Räume brauchen gebackene Lichter unter der Decke.** In geschlossene Räume gebackene Punkt- oder Flächenlichter unter die Decke setzen; Umgebungslicht und Sonne reichen nicht, wenn Decke und Wände alles abschirmen, und der gebackene Raum wirkt sonst in der Brille finster.
- **Backen per Skript: erst ein LightingSettings-Asset.** Vor dem Backen per Skript ein `LightingSettings`-Asset anlegen und `Lightmapping.lightingSettings` zuweisen, bevor Einstellungen gelesen oder gesetzt werden; sonst wirft der Zugriff eine Exception, und der Batch-Lauf backt nichts.

## Zusatzinhalte ohne Raumlicht, Textvarianten im Feld


**Jede Textvariante passt in ihr Feld.** Nacheinander jede Textvariante (Sprache, Zustand) aktivieren, das Layout aktualisieren und bei aktivem Feld Textbreite und Texthöhe gegen das nutzbare Rechteck messen; verlangt sind vollständige Zeichen und kein Überlauf. Überlaufende Varianten korrigieren (Schriftgröße, Umbruch, Feldgröße) und danach die ursprüngliche Auswahl wiederherstellen. Texte, die erst nach einem Wechsel im laufenden Betrieb abgeschnitten werden, fallen bei der Prüfung nur der ersten Variante nicht auf.

