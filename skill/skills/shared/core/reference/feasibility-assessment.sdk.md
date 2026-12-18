# Machbarkeitsprüfung mit dem Creator SDK

Gilt, wenn der Nutzer fragt, ob etwas mit dem Creator SDK geht („ich habe ein GLB, wie wird daraus eine Location“, „kann ich einen Rätselraum bauen“, „ich brauche ein Tic-Tac-Toe“). Die Prüfung ist kurz: Jeden Wunsch gegen die README des geladenen SDK-Stands halten, sagen, was geht und was nicht, und nur die Fragen stellen, die den Plan ändern. Komponentennamen, Anker und Zitate bleiben wie in der README.

## 1. Ablauf

1. **SDK-Stand laden:** `sdk_update.py` legt die SDK-Quelle und den Stempel fest (siehe [mode-and-checklist.md](mode-and-checklist.md)). Ohne Unity-Projekt entfällt der Abgleich; `sdk_sync_check.py` meldet dann „noch kein Projekt-SDK“, das ist kein Befund.
2. **Wünsche zerlegen:** Jeder Satz, der etwas Sichtbares oder Erlebbares verlangt, wird eine Zeile der Wunschtabelle (auch die impliziten: „Zuschauer sehen zu“, „jeder nur einmal“, „am Ende sieht man, wer am besten war“).
3. **Je Wunsch lesen, in dieser Reihenfolge:** `#what-the-sdk-does-not-do` (Grenzliste mit Ersatz), [Welcher Baustein für welche Absicht](../../../interactive-assets/interactions/reference/absicht-zu-baustein.sdk.md#decision-table), [Ich will …](../../../interactive-assets/interactions/reference/absicht-zu-baustein.sdk.md#i-want-to), dann das Rezept über den [Rezepte-Index](../../../interactive-assets/interactions/reference/rezepte/index.sdk.md) (Beispiele und Fallen: [Anwendungsfälle](../../../interactive-assets/interactions/reference/anwendungsfaelle.sdk.md)). Erst danach [Unity-Bordmittel](../../../locations/setup/reference/limits.sdk.md#unity-built-ins), wenn kein Teil passt.
4. **Urteil je Wunsch:** `geht` (Teile und Rezept genannt), `geht mit Ersatz` (Grenze, Ersatz aus derselben README-Zeile oder aus den Unity-Bordmitteln, was dabei verloren geht), `geht nicht` (Grenze ohne Ersatz), `braucht eine Entscheidung` (Frage aus Abschnitt 3). Eine Grenze nennst du nur mit `sdk_capability_grep.py` und dem wörtlichen README-Zitat; ohne Zitat ist es keine Grenze, sondern eine offene Frage.
5. **Typ vorschlagen** (Abschnitt 2) und mit den Fragen aus Abschnitt 3 in **einer** gebündelten Rückfrage bestätigen lassen, höchstens sechs Fragen, die wichtigsten zuerst. Alles Übrige als Annahme nennen („ich gehe davon aus: Quest und Windows, keine Preise; sag Bescheid, wenn das nicht stimmt“).

Wunschtabelle (im Arbeitsordner, nicht in `RAUM_MODE.md`; die Spalte „Beleg“ nimmt die README-Zeile oder das Grenzzitat):

| Wunsch | Urteil | Teile und Rezept | Was anders wird / Ersatz | Beleg |
|---|---|---|---|---|
| Bälle in Körbe werfen | geht | Grabbable Spawner mit *Physics* After First Grab, Hit Target *From Above* je Korb (`#grabbable-spawner`, [Rezept `shooting-top`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#shooting-top)) | - | README-Zeile `#grabbable-spawner` |

## 2. Typ vorschlagen

Die Antwort auf „was soll es werden“ ordnet die Tabelle ein; der Nutzer bestätigt den Satz in der rechten Spalte. Der Typ steht als `Typ:` in `RAUM_MODE.md`.

| Das Vorhaben … | Typ | So sagst du es dem Nutzer |
|---|---|---|
| ist ein eigener begehbarer Ort, in dem mehrere Leute zusammen sind, und es gibt noch keine Location dafür | Location | „ein eigener Raum, den die Besucher betreten“ |
| gehört fest an eine Stelle einer **bestehenden** Location, eine Instanz, niemand stellt es selbst hin (eine Station, ein Spiel, eine Tafel) | Location Add-on | „fest in den bestehenden Raum eingebaut“ |
| soll von Leuten aus der Medienbibliothek platziert, mitgenommen oder mehrfach aufgestellt werden (ein Werkzeug, ein Ball, ein Exponat) | Model oder Symbol (Spawnable Object) | „ein Gegenstand, den man selbst hinstellen kann, auch mehrmals“ |
| soll auf dem RAUM-3D-Display (**3D Stage**, 8,3 × 8,3 m, begehbar im Maßstab 1:1, README `#display-scenes`) gezeigt werden | Scene (Display Scene) | „eine begehbare 3D-Szene, die auf der 3D Stage im Raum erscheint“ |

Ausschluss über README `#what-works-where`: braucht der Plan einen Grabbable Spawner, ein Spawner_-Prefab außer Snap Drop Zone und Teleport Destination, Attach To Player, Room Label oder Hit Target (People), scheidet das Spawnable Object aus (dort ✘); es bleibt Add-on oder Location (in einer Szenen-Display-Scene funktioniert Hit Target (People), nicht im Prefab). Braucht das Vorhaben zwei Dinge zugleich (eine Station **und** einen platzierbaren Gegenstand), sind es zwei Bundles; jedes ist genau ein Typ ([Bundle-Typ](../../../locations/setup/reference/object-assetbundle.sdk.md#bundle-typ)).

**Teile, die voneinander wissen müssen** (ein Werkzeug und sein Ziel, ein Schlüssel und sein Schloss, eine Anzeigetafel und das Spiel): zwischen zwei Bundles und zwischen zwei platzierten Kopien gibt es keine Referenz und keinen gemeinsamen Zustand; verbinden können nur Tags an Collidern, Badges an Personen und der physische Treffer einer Hit Source auf ein Hit Target. Alles mit geteiltem Zustand (Teams, Punkte, Tafel, Zurücksetzen) gehört in **ein** Bundle. Regeln: [Tags als Verknüpfung](../../../locations/setup/reference/recipes-persistence-teleport-snap-tags.sdk.md). Wird „alles als Models“ verlangt, ist das die erste Grenze mit Ersatz.

**Plattformen:** Android (Quest) und Windows sind Pflicht, alle Plattformen sind empfohlen; bei WIP oder MVP genügt eine (README `#building-and-delivering`).

## 3. Fragen, die den Plan ändern

Nur stellen, was das Vorhaben berührt und der Auftrag nicht beantwortet:

- **Ablauf eines Spiels oder einer Übung:** Dauer, Anzahl Personen oder Gegenstände, Ende (Zeit, Ziel, Punkte), was als Fehler oder Treffer zählt, wie „der Beste“ berechnet wird (die Rezepte brauchen diese Werte als Einstellungen).
- **Ranglisten und Tafeln:** Sollen Namen zu sehen sein (personenbezogen: nur hinter Role oder Badge Visibility)? Zählt der beste oder der letzte Durchgang?
- **Texte:** Sprache und Texte liefert der Nutzer; die Standardtexte der Teile sind englisch.
- **Preise oder Wettbewerb:** Treffer und Punkte schreiben die Geräte der Spieler, niemand prüft sie; nicht für Wettbewerbe mit Preisen (`#hit-target-known-limits`).
- **Greifen, Werfen, Einrasten, Fahren:** Spielen Leute auch am PC oder Telefon mit, oder schauen sie zu? Greifen und Fahren sind für Headsets gedacht; keinen Ersatzknopf für Desktop und Telefon bauen, die Button-Empfehlung in `#desktop-and-phone` gilt dafür nicht.
- **Physik-Gegenstände:** Eine Location liefert keine Wurf- oder Physikobjekte; ein platziertes Modell bekommt Physik erst im Menü (`#model-physics`).
- **Ergebnisse speichern:** Ergebnisse verlassen RAUM nicht; bleiben nur mit *Save With Session* (`#saved-state`).
- **Modell:** Gibt es ein Modell (GLB oder FBX), sind bewegliche Teile eigene Teile? Für einen ersten Stand reichen Grundkörper (`#grabbable-spawner`).
- **Test:** Alles pro Person bleibt ungetestet, bis ein zweites Konto es gelaufen ist; ein Konto auf zwei Geräten ist eine Person ([Test und Abnahme](../../delivery/reference/testing-and-delivery.sdk.md#testing-and-acceptance)).


