# Grenzen — Unity-Bordmittel und offene Punkte (Creator SDK)

- **Wofür:** Grenzen des SDK mit Unity-Bordmitteln annähern und was ohne Host-Test offen bleibt (UNVERIFIED).
- **Wer liest das:** `raum-interaction` bei einer Grenze, `raum-verify` bei der Abnahme offener Punkte.
- **README-Stand:** f3e1d7260 (API-Level 8), ursprüngliche Quelle README (seit f3e1d7260 nicht mehr dort, diese Datei ist maßgeblich) `unity-built-ins` („Hitting a limit: Unity built-ins first“)

<a id="unity-built-ins"></a>

## Grenze erreicht: zuerst Unity-Bordmittel

Manches hat keine SDK-Komponente: einen Abstandswert, eine Vibration, die etwas folgt. Prüfe, bevor du es eine Grenze
nennst, ob einfache Unity-Komponenten es können. Collider, Rigidbodies, Joints, der Animator, Partikelsysteme, Trail
Renderer und AudioSources funktionieren alle in Bundles, ohne Script. Eine Grenze ist oft nur ein fehlender *Wert*, und
Bordmittel können ihn in Stufen liefern.

| Bedarf | Gebaut aus (ohne Script) | Beispiel |
|---|---|---|
| Ein Abstand in Stufen | Getaggte Trigger-Kapseln mehrerer Radien um das Ziel, dazu je Radius ein nicht vernetzter Interactive Button (Hold) am bewegten Teil, mit Trigger Tags | Ein Ring an einem Draht: ruhige, Warn- und Gefahrzonen um den Draht |
| Ein Wert, der diesen Stufen folgt | Ein Animator mit einem Bool je Sensor (Animator Set Bool), Zustände mit sich gegenseitig ausschließenden Bedingungen, kurze Überblendungen. Clips können jedes serialisierte Feld animieren: AudioSource Volume und Pitch, README `#tool-vibration` `strength`, Trail Renderer `emitting`, Objekt aktiv | Ein Summen, das lauter und höher wird, und eine Vibration, die stärker wird, je näher der Ring kommt |
| Ein Ton oder Balken, der direkt einer Zahl folgt | Jedes Float-Event (z. B. On Normalized Changed eines README `#interactive-slide`) → eine Unity-Eigenschaft unter *Dynamic float*: AudioSource `pitch` / `volume`, UI Image `fillAmount`. Der Wert geht direkt hinein (0…1 aus Normalized), kein Animator; für einen anderen Bereich README `#value-formula` oder einen Animator-Set-Float-Clip | Die SDK-Beispielszene zeigt das als Funktionsnachweis (zwei Fader, die einen Ton spielen: einer setzt die Tonhöhe, einer die Lautstärke); nicht als Vorlage kopieren. |
| Ein Wert, der einer Hand oder einem Objekt ohne Stufen folgt | README `#position-value`: Eine Box oder ein Abstand um dein Objekt macht aus dem Ort einer Hand, des Kopfes oder eines Objekts eine Zahl; verdrahte sie direkt in AudioSource `pitch` / `volume` oder UI Image `fillAmount` | → [Rezept `theremin`](../../../interactive-assets/interactions/reference/rezepte/raum-ton-anzeige.sdk.md#theremin) |
| Ein Ziel, das umfällt, wenn Partikel es treffen | Das Collision-Modul *Collider Force* des Partikelsystems schiebt einen Rigidbody (eine Klappe an einem Hinge Joint); die Klappe schwingt in einen Sensor, der ihren Tag liest. Um Partikeltreffer zu **zählen**, nimm stattdessen eine README `#hit-source` im Modus *Particles* und ein Hit Target | Umfallende Ziele für eine Dartpistole |
| Ein Pfad oder eine Spur | Ein Trail Renderer, dessen `emitting` der Animator schaltet | Der Weg des Rings, rot dort, wo er nahe kam |

Regeln für diese Lösungen:
- **Lokale Physik gilt pro Gerät.** Rigidbodies, Partikel und Animatoren, die von lokalen Sensoren getrieben werden, laufen
  auf jedem Gerät für sich und werden nicht synchronisiert. Nutze sie für Feedback oder gib ihr Ergebnis an ein vernetztes
  SDK-Bauteil weiter (On Clicked eines Sensors → `Press()` / `Release()` eines vernetzten Buttons). Dann ist das Ergebnis
  geteilt, und ein Moment, den zwei Geräte sehen, zählt doppelt. Nimm dafür Set-Aufrufe, keine Step-Aufrufe.
- **Ein Interactive Button folgt immer nur einem Collider** (das Drücken endet, wenn dieser Collider austritt, auch wenn
  ein anderer noch drin ist). Trigger-Kapseln, die sich überlappen, brauchen wechselnde Tags, einen Sensor je Tag.
- **Halte es klein.** Braucht die Bordmittel-Lösung viele Zusatzteile pro Objekt, verschleiert sie, wie das Spiel
  funktioniert, oder lässt sie sich im Editor nicht testen, melde stattdessen die Grenze. Schreibe die Wahl und ihren
  Preis im Projekt auf.
- **Animiere alle drei Komponenten.** Ein Clip, der nur `m_LocalScale.y` animiert (oder eine Achse einer Position oder
  Rotation), lässt den Animator trotzdem den ganzen Vektor schreiben: Die fehlenden Komponenten spielen als 1 bei
  Skalierung und 0 bei Position und Rotation. Füge für die anderen beiden konstante Kurven hinzu (eine 2 mm dicke
  Bogensehne, nur über ihre Länge animiert, wurde 1 m dick).
- **Partikel, die etwas treffen sollen:** Ein Collision-Modul (*World*, kleines *Bounce*, hohes *Dampen*) lässt einen
  Strahl auf Böden und Wänden auseinanderlaufen. Lass die Partikel nicht innerhalb eines Colliders des eigenen Objekts
  starten (ein Düsen- oder Ausgussmesh mit Collider): Sie bleiben dort sofort stehen. Entferne diesen Collider oder setze
  den Emitter davor.
- **Linien und Trails an platzierten Modellen** zählen in Größe und Mittelpunkt des Modells (siehe README
  `#what-works-where`).

## Praxiserfahrung zu den Unity-Bordmitteln (Ergänzung zu [Unity-Bordmittel](#unity-built-ins))

Beleg: zwei Demo-Projekte (Parcours, Klappscheiben-Schießstand),
2026-10-08. Editor-getestet (Edit- und Play-Modus); Headset und
zwei Clients UNVERIFIED. Die vollständigen Regeln stehen oben ([Unity-Bordmittel](#unity-built-ins)).

Eine Grenze ist oft nur ein fehlender *Wert*. Unity-Komponenten ohne Script liefern ihn in Stufen.

- **Abstand in Stufen:** getaggte Trigger-Kapseln mehrerer Radien um das Ziel; am bewegten Teil je Radius ein nicht
  vernetzter Hold-Button mit Trigger Tags.
  - Ein Interactive Button folgt *einem* Collider: Die Presse endet, wenn er austritt, auch wenn ein zweiter schon drin
    ist.
  - Überlappende Kapseln brauchen deshalb wechselnde Tags (Parität), je Tag einen Sensor. Der Builder prüft, dass sich
    gleiche Paritäten nie überlappen.
- **Wert folgt den Stufen:** Animator mit einem Bool je Sensor (Animator Set Bool), Any-State-Übergänge mit sich
  gegenseitig ausschließenden Bedingungen (Vorrang), 0,1–0,2 s Überblendung.
  - Clips animieren jedes serialisierte Feld: `AudioSource.m_Volume` / `m_Pitch`, Tool Vibration `strength` /
    `pulseInterval`, `TrailRenderer.m_Emitting`, `GameObject.m_IsActive`.
  - Die Logik lässt sich im Edit-Modus prüfen: `Rebind`, `SetBool`, `animator.Update(dt)`.
- **Treffer durch Partikel:** Mit der aktuellen RAUM-App zählt eine Hit Source *Particles* jeden Partikel als
  Schuss auf eine Hit Target (Abschnitt „Treffer auf Objekte und Personen“ in [recipes-hits.sdk.md](recipes-hits.sdk.md)); die Klappe unten ist überholt für alles,
  was zählt, und bleibt nur Physik-Feedback oder der Weg für ältere Apps. Partikel tragen keinen Collider und keinen
  Tag, und `OnParticleCollision` wird von RAUM nicht ausgewertet.
  - Ohne Hit Source: Collision-Modul *Collider Force* (× Geschwindigkeit × Winkel) schubst eine Klappe (Rigidbody + Hinge
    Joint mit Limit). Die Klappe schwingt in einen lokalen Tag-Sensor, dessen Klick per `Press()` / `Release()` an einen
    vernetzten Button weitergeht.
  - Die Kraft wirkt linear (0,4-kg-Klappe: Force 1 ≈ 1°). Abstimmen in einer leeren Play-Szene im SDK-Projekt: reine
    Unity-Physik läuft dort.
- **Spur / Heatmap:** ein Trail Renderer, dessen `emitting` der Animator schaltet. `positionCount` wächst auch bei
  `emitting = false` (Lücken); prüfen per Render, nicht per Zählung.
- **Wann nicht:** Dann die Grenze mit `SDK-GREP` melden. Jede gebaute Annäherung bekommt eine Entscheidungszeile mit Preis (die Regeln „Lokale Physik gilt pro Gerät“ und „Halte es klein“ stehen oben).
- **Partikel mit Kollision** (Löschpartikel): Collision *World*, Bounce ≈ 0,05, Dampen ≈ 0,7. Der Emitter darf
  nicht im eigenen Collider starten (Ausguss/Düse mit Primitive-Collider): die Partikel blieben sofort stehen, keine
  Treffer. Den Collider der Düse entfernen oder den Emitter davor setzen.

## Offen ohne Host-Test (UNVERIFIED)

Ride Area im Host, Bot-Stimme, Motion-Pfade, ein Projekt-Host-Test der SDK-Speicherung (`saveWithSession`), die Wirkung von Ignore Raycast auf Pointer- und Paint-Strahlen bei eigenen Triggern und Teleport-Sonderfälle aus „Teleport-Ziele und Portale“ in [recipes-persistence-teleport-snap-tags.sdk.md](recipes-persistence-teleport-snap-tags.sdk.md), Step Sequence und Record Store One Per Person im Headset („Reihenfolge und Ergebnis pro Person“ in [recipes-per-person.sdk.md](recipes-per-person.sdk.md)), Group Value und Attach To Player im Headset („Wert pro Person und Dinge an Personen“ in [recipes-per-person.sdk.md](recipes-per-person.sdk.md)), Hit Target und Hit Source im Headset (fahrende Ride Area mit `TeleportMe()`, geworfener `_PHYS`-Ball, echter Blaster mit Hit Source, getrackte Hände; „Treffer auf Objekte und Personen“ in [recipes-hits.sdk.md](recipes-hits.sdk.md)), Value Formula, Record Store Teil 2, Feedback,
Accept Wrong Parts und Group Ranking im Headset (Töne und Aufblitzen auf der Quest, Ruhefenster nach Rejoin, vier
Personen in zwei Teams; „Rechnen, Rangliste und Rückmeldung“ in [recipes-formula-ranking-feedback.sdk.md](recipes-formula-ranking-feedback.sdk.md)). Nicht mehr offen (in der README beschrieben): Hinge-Drehrichtung, Kopfzählung und Layer der Presence Zone, Boarding der Ride Area. Ein Ergebnis kommt hierher, wenn es Praxiserfahrung ist. Ist es eine Aussage über das SDK, geht es an das README-Team (Abschnitt „Vorrang und Lesen“ in [sdk-working-rules.sdk.md](sdk-working-rules.sdk.md), Punkt 8).
