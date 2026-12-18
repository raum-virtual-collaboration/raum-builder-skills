# Modell- und Szenenregeln: Regelwerk mit Durchsetzungsgrad

Abgeleitet aus der offiziellen RAUM-Vorgabe und aus dem Quellcode des Hosts.


Dieses Kapitel sagt, **was gelten soll und wie hart**, für Locations und Objekte mit dem Creator SDK (Maßstab, Lightmap, Material- und Prefab-Hygiene, Budgets, LOD). Bauteile je Typ: `model-scene-rules.sdk.md`.


---

## 0. Durchsetzungsgrade

| Grad | Bedeutung | Was bei Verstoß passiert | Wer setzt durch |
|---|---|---|---|
| **A** | **Abnahmeregel** — steht in der RAUM-Vorgabe | Lieferung wird **abgelehnt** | RAUM beim Import |
| **B** | **Laufzeitregel** — technisch erzwungen | Es **bricht**, oft still | Die Engine, meist unbemerkt |
| **C** | **Konvention** — in ≥ 4 Locations identisch gemessen | Benutzer merkt den Bruch, Wartung wird teuer | Review; Abweichung **begründen** |
| **D** | **Empfehlung** — variiert je Location | Nichts Hartes; Entwurfsentscheidung | Autor |

**Für den Agentenbetrieb:** Grad A und B sind **nicht verhandelbar** und vor jeder Abgabe maschinell zu prüfen (Abschnitt 8). Grad C wird eingehalten, außer der Auftrag verlangt ausdrücklich etwas anderes — dann ist die Abweichung im Lieferbericht zu nennen. Grad D ist frei.

---

## 1. Maßstab und Lightmap

> **Maßstab (Grad A):** **1:1 in Metern**, **Y-up**; Z-up wird abgelehnt. Die Größengrenze der Szenenabmessung gilt nur für Locations nach den Location-Anforderungen. **Selbst gebaute Locations haben kein Größenlimit**. Alle anderen Vorgaben (Budgets usw.) gelten weiterhin für alle Locations.

> **Lightmap (Grad A):** **Gebackene Lightmaps sind Standard und Pflicht.** Größe: Standard ist **2048 pro Map** mit dem **Unity-Lightmapper** ([content-guide.md](content-guide.md) S3); Bakery nur wie dort beschrieben (Partner, S4). Reicht 2048 nicht, **höchstens 4096**. Keine Lightmap, keine Lightmap-UV oder eine beschädigte Lightmap → Ablehnung. **Echtzeitlicht ist erlaubt** (mit Hinweis auf die Leistungsfolgen): Kosten und Shadow Casting siehe [lookdev/content.md](../../../locations/lookdev/content.md#echtzeitlicht-und-shadow-casting); Bake-Werte: dort in der Lookup-Tabelle.
> *Hinweis: content-guide.md S12 („nie 4096 / Echtzeitschatten auf Quest“) bleibt der Richtwert für Quest; 4096 ist nur als begründete Ausnahme erlaubt und Echtzeitlicht nur mit Perf-Hinweis.*

---

## 2. Wiederverwendung und Referenzierung


> **Werkzeugreste (Grad C):** **Keine Werkzeugreste ausliefern**: `lambert1`, `Default-Material`, `Default_Material`, `Material_Line_##`, `Unlit/TransparentColor`.

> **Materialzahl (Grad A):** **Höchstens 250 Materialien**, ideal < 3 Shader, üblich < 15. Darüber oder bei nicht unterstützten Shadern: Ablehnung.

> **Prefab-Drehungen (Grad C):** Wiederkehrende Bausteine als **ein Prefab in mehreren Drehungen** instanziieren, nicht als Kopien authoren.

---


## 5. Leistung


> **Budgets (Grad A):** Quest-Budgets nach Bezugsgröße (`Counts for | Usual | Upper limit`):
> - **Sichtfeld (in view):** Dreiecke **< 75 k** (Obergrenze 1 Mio), Draw Calls **< 100** (Obergrenze 1500), Renderzeit pro Frame **< 12 ms** (Obergrenze 22 ms).
> - **Ganze Szene (whole scene):** Speicher **< 250 MB** (Obergrenze 750 MB), Shader und Materialien **< 15** (Obergrenze 250; wie bei der Materialzahl oben).
> - **Pro Datei (per file):** Texturgröße **≤ 2048 px** (Obergrenze 4096 px), Lightmap-Größe **2048 px** (Obergrenze 4096 px, nur wo 2048 nicht reicht; wie bei der Lightmap oben).

> *Anmerkung zu den Budgets (Üblich vs. Obergrenze und Bezugsgröße):* Der erste Wert ist der **übliche Richtwert** (`Usual`), der Klammerwert die **Obergrenze / Ablehnungsgrenze** (`Upper limit`). Ein Überschreiten des Richtwerts (z. B. > 75 k Dreiecke) ist keine Ablehnung, aber transparent zu dokumentieren; erst Überschreitungen der Obergrenze sind zu schwer bzw. lehnen ab. Projekteigene Grenzwerte (z. B. „< 100 k“) sind keine Standardwerte. **Bezugsgröße:** Dreiecke, Draw Calls und Renderzeit gelten für das **Sichtfeld** (was die Kamera pro Frame am schwersten Blickpunkt zeichnet, nicht der Durchschnitt); Speicher sowie Shader+Materialien gelten für die **ganze Szene**; Textur- und Lightmap-Größe gelten **pro Datei**. Der Szenen-Audit (`SdkAudit` / `Logs/scene_audit.json`) zählt dagegen die Dreiecke der **ganzen Szene** — sein Wert darf über dem Sichtfeld-Richtwert liegen und ist allein noch kein Problem. Gemessen wird, was beim Ziel läuft: die **Renderer-Zahl ist kein Draw-Call-Wert**, LOD-Stufen nicht aufsummieren, LOD-Varianten nicht als Geometrie in Prüfungen zählen, und RAUM-Tools sowie Avatare kommen auf den eigenen Inhalt obenauf. Ein bestandener Topologie-Check ist kein VR-Leistungsnachweis. Beleg: drei anonyme Projektfälle (Dreieckszahlen im Projekt über dem Richtwert, alle unter der Obergrenze).

> **LOD-Standard (Grad C):** **`0.250 / 0.125 / 0.010`** (Standard in RAUM). Für ein 0,3-m-Requisit heißt das volle Auflösung bis 1 m, mittlere bis 2 m, gröbste bis 26 m.
> Fels-Standard für große Landschaftsobjekte: `0.850 / 0.650 / 0.350 / 0.010`.
> Umrechnung bei FOV 60: `d ≈ 0,866 · size / h`, **mal `lodBias` 0,70**.

> **LOD-Bias (Grad A):** **LOD BIAS 0,70** — so in der Vorgabe und so gemessen.


---


## 6. Modell-Bundle: ein Prefab je platzierbarem Modell

Jedes platzierbare Modell liegt als **eigenes Prefab** im Modell-Bundle, die Szenenoption des Bundles bleibt ausgeschaltet. Beim Rücklesen der gebauten Datei die Assetliste und die Szenenkennung auslesen, nur die platzierbaren Prefabs zählen (Versionsmetadaten überspringen, sonst stimmt die Modellanzahl nicht), die Prefab-Pfade vollständig mit der Modellliste abgleichen und eine leere Szenenliste verlangen.


