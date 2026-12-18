# Interaktionsgrundsätze

Gelten für jede interaktive Location, Szene und jedes Model. Die Bauteile stehen in `interaction-components.sdk.md`.

## Funktion statt Setter

Gespeicherte Events/IDs/Referenzen auditieren; dann native Berührung/Grip/Release statt ausschließlich direkter Setter prüfen.
Tatsächliches Controllerbrummen nur auf Hardware als bestanden werten.

## Beide Peers, Late Join, Reset

Beide Peers müssen dieselbe Tür/Anzeige und den tatsächlichen Besitzer sehen. Fresh Join in jedem relevanten Zustand, Master-/Owner-Abreise, Reset auch mit gehaltenem Objekt sowie versetzte/gedrehte Content-Wurzel prüfen.

## Trigger, Zustand, Animation und Einmal-Feedback

Ein Trigger ist eine konkrete Handlungskante, etwa Loslassen, Snap oder Timerende. Ein Zustand beschreibt, was jetzt gelten soll. Ein lokaler Animationslauf stellt die sichtbare Veränderung daraus her. Keiner dieser Begriffe enthält automatisch eine bestätigte Netzwerktransaktion. 
Für fortbestehende Auswahl/Phase einen rekonstruierbaren Wert nutzen; ein einmaliger Kartenimpuls allein hilft einem später beitretenden Peer nicht. Ein lokaler Morph-/Türverlauf kann nach Empfang starten, ohne seinen Framefortschritt zu replizieren. [AUTHORING]
Einmaliges Feedback an einen bestätigten Auslöser koppeln. Empfang eines alten Zustands darf nicht versehentlich alte Belohnungen, Nachrichten oder Eingaben erneut veröffentlichen. [Authoring-Regel]

## Griffe, bewegliche Baugruppen und Reserveteile

- **Trage- und Bediengriff trennen.** Der Tragegriff bewegt das gesamte Modell, der Bediengriff nur die bewegliche Baugruppe. Die Bedienung nach dem Drehen und Verschieben des Modells wiederholen; sonst versetzt die Bedienbewegung das ganze Modell oder läuft nach der Drehung um die falsche Achse.
- **Skalierbare Gelenke nie allein nach manuellen Physikschritten freigeben (Red Flag).** Die Modellgröße im laufenden Physikbetrieb ändern, auch während des Greifens, und Ankerabstand sowie Gelenkwinkel mit den zulässigen Grenzen vergleichen. Eine erzwungene Größenkorrektur vor jedem Simulationsschritt verdeckt Fehler wie einen gemessenen Gelenkspalt von 29 mm. Einen Wechsel von freier Physik zu geführter Bewegung ausdrücklich abstimmen.
- **Gelenkwinkel auch zwischen den Schlüsselbildern prüfen.** Bei einachsiger Biegung den Winkel über die 360°-Grenze hinweg stetig fortführen, Schlüssel am Wechsel zwischen Gerade und Bogen setzen und die Winkelschritte über den gesamten Zyklus messen; sonst verdreht sich das Glied kurz zwischen korrekten Schlüsselposen.
- **Kollisionskörper unsichtbarer Reserveteile deaktivieren.** Alle untergeordneten Collider einzeln ausschalten, ihren Zustand nach der Initialisierung und nach dem Neuladen prüfen und erst bei der Ausgabe des Teils aktivieren. Die Initialisierung kann die Kollisionserkennung des Starrkörpers wieder einschalten und unsichtbare Hindernisse erzeugen.

## Berührungstasten, Einrasten und Freigabe

- **Berührungstaste bis zum Rückzug prüfen.** Eine auf Loslassen konfigurierte Taste mit der virtuellen Fingerspitze berühren, den Kontakt halten und den Finger zurückziehen; in jeder Phase den tatsächlichen Zustandswechsel protokollieren. Die Taste löst erst beim Verlassen der Kontaktfläche aus, ein Wechsel beim Eintreten wäre die falsche Diagnose. Beide Hände getrennt prüfen: beim Eintreten und Halten kein Wechsel, beim Verlassen genau einer.
- **Einrasten nach Ankerabstand, Modus sofort neu bewerten.** Die Freigabe über die Ankerpunkte bestimmen, nicht über überlappende Außenflächen: ein Teil in die Zielzone führen, über die vereinbarte Toleranz zurückziehen und bei weiter überlappenden Außenflächen loslassen; innen genau eine Montage, außen weder Einrasten noch Fortschritt auf einem Client. Wechselt der Modus bei gehaltenem Teil vom weiten in den engeren Einrastbereich, ungültige Vorschauen löschen und die Freigabe beim Loslassen neu bewerten (zwischen beiden Grenzabständen halten: keine Vorschau, kein Einrasten; im engeren Bereich: genau ein Einrasten)..
- **Reset erst nach lokaler und gemeinsamer Bestätigung.** Nach dem Zurücksetzen auf jedem Client die lokale Rückgabe der Teile und das gemeinsame Abschlusssignal abwarten. Im Test einen Client verlangsamen und danach Bestand und Sichtbarkeit auf beiden Seiten prüfen; sonst bleiben Teile auf dem langsameren Client nach der Rückgabe unsichtbar.
- **Gehaltene Teile erst nach der tatsächlichen Freigabe zurücksetzen.** Den Griff lösen und die Freigabe abwarten; dynamische Teile nur während des Versetzens auf kinematisch stellen, Restgeschwindigkeiten löschen und die Physik danach wieder aktivieren. Anschließend erneut greifen und das Teil fallen lassen. Ein noch aktiver Griff überschreibt sonst die neue Position oder schleudert das Teil nach dem Neustart weg.
- **Verzögerte Aktion (Reise, Buchung): Start und Ziel beim Auslösen speichern.** Weitere Befehle während der Verzögerung sperren, die Auswahl bei Abbruch und Spielerwechsel löschen. Den Abbruch bei lokaler Verzögerung ebenfalls lokal auslösen und auch bei Platzverlust abbrechen, nicht nur beim Platzerhalt; ein Beitritt während einer verzögerten Buchung wird mit zwei Clients geprüft.
- **Sprachwahl lokal, Fortschritt gemeinsam.** Alle Übersetzungen vom selben Arbeitsschritt ableiten. Auf beiden Clients unterschiedliche Sprachen wählen und die Anzeigen nach Abschluss und Zurücksetzen prüfen; eine Person darf nicht die Sprache aller anderen umstellen, und das Zurücksetzen löscht keine persönlichen Einstellungen.
- **Zeitmessung bei Wechsel der Zuständigkeit.** Eine Station abschließen, während weitere Uhren laufen; einen weiteren Client verbinden, ihm die Zeitsteuerung übertragen und die fertige Station vom anderen Client aus neu starten. Anzeigen vor und nach beiden Ereignissen vergleichen: unveränderte Endzeiten, weiterlaufende aktive Uhren, genau ein Neustart der bedienten Station; sonst gehen Endzeiten verloren oder Nachbarstationen starten neu.

## Auslösezonen und Rückmeldung

- **Auslösezone nicht per Teleport umgehbar.** Eine Zone, die etwas freischalten oder auslösen soll (Zutritt, Wertung, Zielmarke), so legen, dass Personen sie nicht durch Teleportieren überspringen: Sie deckt die gesamte Breite des Zugangs ab, und das Teleportziel liegt vor oder in der Zone, nicht dahinter. Messung: aus jedem Teleportziel in Reichweite prüfen, ob der Zugang ohne Berührung der Zone erreichbar ist (null umgehende Wege).

