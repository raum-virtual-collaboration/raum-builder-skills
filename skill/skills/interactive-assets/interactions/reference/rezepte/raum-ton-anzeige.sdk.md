# Rezepte: Räume, Ton und Anzeigen

- **Wofür:** Verdrahtung für Voice und Musik je Raum, Live-Berechnungen mit Anzeige, Ton aus Handpositionen und eine Personenzahl-Anzeige.
- **Wer liest das:** Creator, die Räume mit Türen, ein berechnetes Schild, ein Tonobjekt oder einen Zähler für Personen im Raum bauen.
- **README-Stand:** f3e1d7260 (API-Level 8), ursprüngliche Quelle README (seit f3e1d7260 nicht mehr dort, diese Datei ist maßgeblich) §7 (Rezepte 7.6, 7.16, 7.27, 7.30; Anker `recipe-two-rooms-music`, `recipe-configurator-price`, `recipe-theremin`, `recipe-people-count`)

Gemeinsame Regeln aller Rezepte: Geteilte Ergebnisse kommen aus synchronisierten Komponenten, Schritt-Aufrufe nur aus On Clicked (README `#rules`, Regel R4), und eine Reset Area (README `#reset-area`) an der Wurzel der Station setzt alles zurück.

<a id="two-rooms-music"></a>

## 7.6 Zwei Räume, zwei Türen, Stimmen und Musik je Raum

*Ziel:* Eine Halle und ein Foyer mit zwei Türen dazwischen; solange die Türen zu sind, hört jeder Raum nur sich selbst und spielt seine eigene Musik; eine offene Tür lässt die Stimmen und die Musik des anderen Raums durch.

*Warum diese Teile:* Ein Event Gate (*Any Of*) über beide Türen: das `SetZoneActive` je Person muss einem gemeinsamen Zustand folgen. Music Speaker Groups: lokale Helfer, die dasselbe Gate steuert.

1. **Stimmen:** Eine Voice Zone (README `#voice-zone`) über die ganze Location (*Priority* Low) und eine je Raum (Medium, *Start Active* an, *Private Room* an). Beide Türen sind Interactive Hinges (README `#interactive-hinge`). Ein Event Gate (README `#event-gate`) `DoorOpen`, *Any Of*, mit den Quellen Tür 1 *Open* und Tür 2 *Open* → On Satisfied: Hallen-Zone `SetZoneActive(false)` und Foyer-Zone `SetZoneActive(false)` (alle sind in der Zone der ganzen Location und hören über die Räume hinweg), On Unsatisfied: beide `SetZoneActive(true)`. `SetZoneActive` wirkt je Person, aber von diesem gemeinsamen Gate gesteuert ist es für alle gleich (README `#rules`, Regel R7). Mit nur einer Tür macht *Voice Zone When Closed* am Hinge dasselbe ohne Gate.
2. **Musik je Raum:** Ein Spawner_MusicStation je Raum (ob eine Location zwei halten darf, hängt von der Workspace-Konfiguration ab — frag deinen RAUM-Kontakt); der Spawner_MusicSpeakers der Halle mit *Station* = der Station der Halle, der des Foyers mit der Station des Foyers. Eine Music Speaker Group (README `#music-speaker-group`) je Raum (leere *Speakers* = jeder Lautsprecher darunter).
3. **Musik durch die Tür:** Je ein Lautsprecher in jedem Türdurchgang, der die Station des **anderen** Raums spielt, *Start Level* 0, beide in einer Gruppe `Doorway`; dasselbe Gate → On Satisfied: `Doorway.FadeIn()`, On Unsatisfied: `Doorway.FadeOut()`.
4. **Türschilder:** Ein Room Label (README `#room-label`) je Tür mit der Raum-ID aus RAUM.

RAUM-Bedienung: siehe [RAUM Help Center](../../../../shared/core/reference/raum-help-center.md) Anker `#hc-05-team-workspace-persistence-settings-and-configuration` und `#hc-10-tools-features-music-box` (Musikstationen je Location)

*Stolperfallen:* Eine Speak Aloud Zone ist nicht das Werkzeug für "die Halle hört das Foyer" — sie trägt Stimmen über die ganze Location. Späte Einsteiger bekommen den Zustand der Türen und das Ergebnis des Gates, also passen ihre Zonen. Stimmen innerhalb einer Zone bleiben räumlich: eine große Halle blendet trotzdem mit der Entfernung aus.

<a id="configurator-price"></a>

## 7.16 Ein berechneter Wert mit Live-Anzeige aus geteilten Eingaben

*Ziel:* Ein Schild zeigt den Preis des gewählten Motors, der gewählten Länge und der Stückzahl — live, für alle gleich — mit dem Preis je Stück und einer Lampe "im Budget".

*Warum diese Teile:* Value Formula *Continuous*: der Preis wird aus geteilten Eingaben abgeleitet und braucht weder Speicher noch Sync. Ein Event Gate auf der Formel: "im Budget" ist eine Schwelle auf diesem Ergebnis.

1. **Die Eingaben:** Ein Synced Selector (README `#synced-selector`) `Motor` mit drei Optionen (Basic, Plus, Pro; ein Button je Option im Button-Modus, *Networked* an); ein Interactive Slide (README `#interactive-slide`) `Length` (Min 0, Max 1); ein Synced Value (README `#synced-value`) `Pieces` (*Integer*, Min 1, Max 99, Start Value 1) mit Buttons, deren On Clicked `Increment()`, `Add(5)` und `Decrement()` aufrufen.
2. **Der Preis:** Eine Value Formula (README `#value-formula`) `Price` an der Wurzel der Station, Mode Continuous. Ausdruck `9900 + pick(motor, 0, 1500, 3200) + round(length * 10) * 120 + if(pieces >= 10, -500, 0)`. Zeilen: `motor` ← `Motor` · Selected index, `length` ← `Length` · Position, `pieces` ← `Pieces` · Value. Round Digits 0, Format `#,##0`, Suffix ` €`. Sieh dir die Vorschau im Inspector an: `= 9,900 €`, ohne Play-Modus.
3. **Das Schild:** `Price` On Text Changed → der `text` des Textes (*Dynamic string*). Der Text folgt von selbst, auch für Personen, die später dazukommen.
4. **Je Stück:** Eine zweite Formel `Per piece` mit dem Ausdruck `price / pieces`; Zeile `price` ← Value Formula `Price` · Value. Round Digits 2, Format `#,##0.00` → ein zweiter Text.
5. **Im Budget:** Ein Event Gate (README `#event-gate`) mit einem Eingang, Source = `Price`, State *Formula value is at most*, Limit 13 500. On Satisfied → die Lampe an, On Unsatisfied → aus.

Mit den obigen Werten: 9,900 € am Anfang, 13,100 € mit Motor Pro, 13,700 € mit Length 0.5 (die Lampe geht aus), 13,200 € und 1,200.00 je Stück bei 11 Stück (die Lampe ist wieder an).

*Varianten:* **Lieferzeit** — eine zweite Formel `max(2, 5 + round(length * 4))`. **Mengenstaffeln** — `if(pieces >= 50, -1500, if(pieces >= 10, -500, 0))` statt des einzelnen Rabatts. **Jede Person ihr eigenes Angebot** — mach `Pieces` und `Motor` *Networked* aus (der Check-Tab vermerkt das lokale Ergebnis; lass es so).

*Stolperfallen:* `pick` braucht einen Wert je Option (`formula-pick-short`); gib `Pieces` Min 1 oder schreibe `if(pieces > 0, price / pieces, 0)`, sonst ist 0 Stück ein Fehler und das Schild zeigt *On Error Value*; tippe Dezimalzahlen mit Punkt; *Smooth Seconds* des Synced Value ändert das Ergebnis nicht (README `#value-formula-pitfalls`).

<a id="theremin"></a>

## 7.27 Handpositionen in Tonhöhe und Lautstärke übersetzen

*Ziel:* Ein Stab und ein Ring auf einem Sockel machen einen Ton: die rechte Hand nahe am Stab setzt die Tonhöhe (näher ist höher), die linke Hand über dem Ring setzt die Lautstärke (höher ist lauter), die linke Hand wegzunehmen beendet ihn. Alle hören denselben Ton, vom selben Spieler.

*Warum diese Teile:* Zwei Position Values (README `#position-value`) machen aus den zwei Händen zwei Zahlen, und einfache Unity-Verdrahtung (*Dynamic float*) trägt sie direkt in eine AudioSource — kein Script, kein Animator, keine Schritte. Die Exponential-Kurve lässt gleiche Handbewegungen wie gleiche Tonschritte klingen.

1. **Der Lautsprecher:** Ein Objekt `Speaker` mit einer AudioSource: ein Ton-Clip in Schleife, *Loop* und *Play On Awake* an, *Volume* 0, *Spatial Blend* 1 und **Spatialize** an, *Min Distance* 1, *Max Distance* 10. Optional: ein AudioLowPassFilter (3000 Hz) nimmt dem Ton die Schärfe.
2. **Die Tonhöhe:** Ein Position Value `Antenna` am Stab: *Shape* Distance, *Distance To* Line, *Line Length* 0.5, *Min Distance* 0.05, *Max Distance* 0.6; *Source* Person, *Anchor* Hand Right, *Who* Whoever Is Inside. *Distance*: *Value At Start* 2, *Value At End* 0.5, *Curve* Exponential, *On Exit* Hold, *Rest Value* 1; *Smooth Seconds* 0.05, *Round Digits* −1. **On Distance Changed** → die AudioSource `pitch` (*Dynamic float*).
3. **Die Lautstärke:** Ein Position Value `Loop volume` über dem Ring: *Shape* Box, *Center* 0, 0.2, 0, *Size* 0.3, 0.25, 0.3; *Anchor* Hand Left, *Who* Whoever Is Inside. *Y*: 0 → 1, *On Exit* Go To Rest, *Rest Value* 0; *Smooth Seconds* 0.05, *Round Digits* −1. **On Y Changed** → die AudioSource `volume` (*Dynamic float*).
4. **Das Licht:** Ein Licht `Playing`; `Loop volume` On Entered → `SetActive(true)`, On Exited → `SetActive(false)`.

*Varianten:* **Ein Spieler je Gerät** — *Only Me* an beiden Position Values; dann spielt jedes Gerät seinen eigenen Ton. **Ein Dirigent** — lass den Tonhöhenteil weg und sende das Y des Rings an ein Music Speaker Group `SetLevel`. **Gleichmäßige Tonhöhe** — *Round Digits* 1 lässt die Tonhöhe in Zehntelschritten wandern.

*Stolperfallen:* Sind zwei Personen dabei, spielt die Person, die der Sitzung zuerst beigetreten ist (wer geht und wiederkommt, behält seinen Platz in dieser Reihenfolge), beide Teile für alle (zwei Komponenten, zwei Auswahlen: die Hände können verschiedenen Personen gehören — nimm *Only Me* an beiden für einen Spieler je Gerät). Die Tonhöhe ist *Hold*: nachdem die rechte Hand weg ist, behält der Ton seine letzte Höhe (still, wenn die linke Hand weg ist). Die Hand eines entfernten Spielers ist verzögert wie sein Avatar. Spatialize an, sonst hat der Ton keine Position im Raum.

<a id="people-count"></a>

## 7.30 Ein Schild mit der Zahl der Personen in einem Raum

*Ziel:* Ein Schild an der Tür sagt "People inside: 3" und folgt Personen, die kommen und gehen, auch für jemanden, der gerade angekommen ist.

*Warum diese Teile:* Die Presence Zone (README `#presence-zone`) zählt Personen nach dem Ort ihres Kopfes, und ihre Zahl ist geteilter Zustand; ein Value Display (README `#value-display`) zeigt jede Zahl, die ein Event übergibt (`SetNumber`, *Value* leer gelassen), also braucht es keinen Synced Value.

**Teile**
- `RoomInside`: ein leeres Objekt mit dem Trigger-Collider des Raums (Is Trigger an), kein Mesh darauf, nicht unter einer Role oder Badge Visibility; Presence Zone, *Min Dwell Seconds* 1, *Required Count* 1.
- `DoorSign`: Value Display, *Value* leer, *Format* `0`, *Prefix* `People inside: `, und ein TextMeshPro-Text.

**Verdrahtung**

| Event | Aufruf |
|---|---|
| `RoomInside` On Count Changed (int) | `DoorSign` `SetNumber` (*Dynamic int*) |
| `DoorSign` On Text Changed | der TextMeshPro `text` (*Dynamic string*) |

**Was jede Person sieht**

| Wer | Sieht |
|---|---|
| Alle | dieselbe Zahl |
| Wer später beitritt | sofort die aktuelle Zahl: On Count Changed ist ein State-Event |
| Wer die Verbindung verliert | zählt nicht mehr mit, sobald der Raum ihn als weg markiert (etwa 10 s); wird wieder gezählt, wenn er zurück ist |
| Der Host geht | nichts: die Anwesenheit jeder Person ist ein Flag an ihrem eigenen Player |
| Eine gespeicherte Sitzung | die Zahl wird nie gespeichert; sie beginnt mit den Personen, die da sind |

*Stolperfallen:* Bei **On Local Entered** enthalten die Zahl der Zone und *People inside* einer Value Formula die Person, die gerade eingetreten ist, nicht, weil das Event vor dem Neuzählen läuft. Das ist die Zahl der **anderen**: ziehe dafür nicht eins ab, und nimm On Local Entered nicht für das Schild (nimm On Count Changed). Personen zählen nach *Min Dwell Seconds*, also wird jemand, der nur durchläuft, nicht gezählt. Ein Mesh am Zonenobjekt blockiert den Teleport-Zeiger (README `#presence-zone`). Die Zone zählt; sie nennt niemanden beim Namen (README `#what-the-sdk-does-not-do`). Jede eintretende Person begrüßen: → [Welcher Baustein? (Zahl, Schlüssel, Poster, Begrüßung)](../absicht-zu-baustein.sdk.md#which-one-intents).
