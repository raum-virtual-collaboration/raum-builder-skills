# Abmaße — abgeleitete Muster

Maße und Muster als Planungshilfe. Eine Zahl gilt nur als Planungshilfe, solange der Auftrag sie nicht überstimmt; sie beweist keine universelle Regel.

## 1. Ausdehnung (Bounding Box) vs. tatsächlicher Baukörper

Bei insel- und geländebasierten Locations ist die gemessene Gesamtausdehnung deutlich größer als der eigentliche Baukörper: der Rest der Bounding Box ist Fels, Wasser, Insel oder freies Gelände. Nur bei einem einzelnen, geschlossenen Großbau nähern sich beide Werte an.

**Regel:** Die gemessene „Ausdehnung" ist kein Proxy für die Gebäudegröße. Sie wird immer gegen die tatsächliche Baukörperfläche geprüft.

## 2. Geschosshöhen bei regulären Stockwerksgebäuden

**Maßgabe:** 4,62 m ist die **Mindest-Höhe** (lichte Höhe dort, wo Tools stehen), kein Sollwert: höher ist egal, darunter Warnung „Tools können Decke/Geometrie durchdringen“ (REVIEW, kein FAIL).

**Nicht anwendbar:** Ein einziger großer Volumenraum (Kuppel, Halle) oder ein Insel-Raster mit Brücken hat kein Stockwerksraster; das Geschosshöhen-Konzept passt dort nicht. Ein Raster, das mehrere Subsysteme durchzieht (zum Beispiel ein 6,0-m-Modul für Geschoss, Raumraster und Türachsen), ist ein Einzelfund und keine allgemeine Regel.

## 3. Lichte Höhe — reguläre Räume vs. „Hero"-Räume

**Regel:** Die lichte Höhe wird je Raum gegen den Auftrag geprüft; repräsentative Großräume (Hallen, Auditorien, Kuppeln) liegen deutlich über Alltagsräumen. Wo ein Auftrag die lichte Höhe nicht separat nennt, entspricht sie näherungsweise der Geschosshöhe abzüglich der Deckenstärke.

## 4. Bodenhöhen — kein festes Muster

Die absolute Höhe (y) des untersten begehbaren Bodens streut stark und folgt der Geländesituation, nicht einer festen Regel. Das ist nicht als Formel quantifizierbar und wird nicht als Regel („Boden liegt immer bei X m“) verallgemeinert.


## 5. Einzelbeobachtungen (nicht verallgemeinerbar)

Eine Beobachtung, die nur an einer Location gemacht wurde (ein Inselraster, eine abnehmende Geschossfläche, eine einzelne Kuppelschale), wird nicht zu einer Regel hochgerechnet; im Bericht als Einzelfund kennzeichnen.

## 6. Maße gegen den Auftrag prüfen

Jede Maßangabe im Bericht trägt ihre Quelle (Auftrag, Messung am Modell, Norm). Referenzwerte einer Location werden nicht auf eine andere übertragen; ein fehlender Wert bleibt offen statt geschätzt.

---

## 7. Referenzmaße Treppen, Schritt und Türen

Referenzmaße zum Vergleich, keine verbindliche Norm. Normwerte stehen getrennt als *Annahme* (§7.2).

### 7.1 Treppen- und Podestmaße

| Objekt | Steigung (Riser) | Auftritt (Tread) | Laufbreite | Hinweis |
|---|---:|---:|---:|---|
| Norm-Richtwert (siehe 7.2) | 0,16–0,19 m | 0,26–0,30 m | ab 1,00 m | Schrittmaßregel 2s + a = 59–65 cm |

Podesthöhe = n × Steigung (n ganze Stufen); die Sichtlinie bestimmt die Ebenenhöhe: Sitz-Augenhöhe 1,20 m zur Unterkante der Projektionsfläche, Auftritt nach der Schrittmaßregel 2s + a = 60 cm. Das ist ein Rechenweg, kein Standard; ein fehlender Wert bleibt offen statt aus einer anderen Location übertragen zu werden.

### 7.2 Normwerte als *Annahme* (nicht RAUM-belegt)

Ein Auftrag setzt diese Werte typisch aus DIN 18065 / ASR A1.8 bzw. ASR A2.1 / MBO §38 an. Sie sind **externe Annahmen**, kein RAUM-Standard; im Auftrag als Annahme kennzeichnen.

- Steigung 16–19 cm, Auftritt 26–30 cm, Schrittmaßregel 2s + a = 59–65 cm (Ziel 63), höchstens 18 Stufen je Lauf, Podest mindestens Laufbreite, Laufbreite mindestens 1,00 bzw. 1,20 m, Durchgangshöhe mindestens 2,00 m (im Auftrag oft 2,10 m), Handlauf 0,80–1,15 m.
- Absturzsicherung: Umwehrung ab mehr als 1,0 m Fall; Höhe mindestens 0,90 m (mindestens 1,10 m ab mehr als 12 m Fall); üblich sind 1,10 m (Treppen beidseitig 1,10 m über Stufenkante, Dachbrüstung 1,10 m). Bewusst offen gelassene Kanten werden im Bericht markiert.

Tribünenabnahme (Referenzwert): vor den Sitzreihen mindestens 1,40 m freie Tiefe; Wegprüfung mit einer Körperhülle von 80 cm x 1,70 m im 20-cm-Raster; Türblätter bei der Wegprüfung als bewegliche Hindernisse ausgenommen (Geometrienachweis, kein Nachweis der Türbedienung).

### 7.3 Begehbarkeit (Schritt- und Teleportgrenzen)

Für die Abnahme von Wegen am 3D-Modell gelten als Prüfparameter eine Stufe von höchstens 0,2 m, eine Kopfhöhe ab 2,10 m und eine Augenhöhe von 1,62 m; Rasterung und Auswertung siehe [location-rules.md](location-rules.md#boden-absolut-plan) und [content.md](../content.md), Abschnitt Begehung. Die Hostgrenzen für Schritt und Teleport sind Hostmechanik, keine Planungsregeln.

