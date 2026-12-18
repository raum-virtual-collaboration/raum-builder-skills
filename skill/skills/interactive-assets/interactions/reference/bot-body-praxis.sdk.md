# Bot Body: eigener Bot und Praxis

- **Wofür:** Einen eigenen Marken-Bot mit Bot Body Schritt für Schritt aufsetzen, die Mundformen auf Blendshapes abbilden und die typischen Fehler vermeiden.
- **Wer liest das:** Wer einen eigenen Charakter (Maskottchen, Gastgeber im Look der Marke) als Körper eines Bot oder einer Bot Conversation einsetzt.
- **README-Stand:** 07fadc025 (API-Level 8), Quelle README §4.33 ab „Your own brand bot — step by step“ (die Abschnitte `#bot-body`, `bot-body-use-cases`, `#bot-body-pitfalls` bleiben in der README)

<a id="bot-body-brand-bot"></a>

## Dein eigener Marken-Bot, Schritt für Schritt

Für einen Charakter mit Gesicht (ein Maskottchen, ein Gastgeber im Look deiner Marke), der mit einem Bot (README `#bot`)
und einer Bot Conversation (README `#bot-conversation`) arbeitet.

1. **Modell.** Importiere deinen Charakter (FBX oder GLB) mit Gesichts-Blendshapes. Setze ihn als Kind deiner Station,
   **nicht** auf das eigene Objekt des Bot und nicht auf ein Elternobjekt davon. Lass die Skalierung aller Eltern auf 1.
2. **Animator.** Setze einen Animator auf die Wurzel des Modells. Nenne die Zustände von Layer 0 genau `Appear`, `Idle`,
   `Thinking`, `Talking`, `Disappear` (alle optional; Schreibweise und Groß-/Kleinschreibung müssen stimmen). `Thinking`
   läuft, während die Stimme vorbereitet wird (beim ersten Abspielen eines Textes) und bei einer Bot Conversation, während
   sie an einer Antwort arbeitet. Ohne `Disappear` wird das Modell abgeschaltet; mit `Disappear` läuft der Zustand und
   das Modell bleibt an, also lass diesen Clip verborgen oder auf null skaliert enden.
3. **Bot Body.** Füge Bot Body auf der Wurzel des Modells hinzu. Setze *Animator* und *Mouth Renderer* (den Skinned Mesh
   Renderer mit dem Gesicht), dann drücke **Auto-map mouth shapes from blendshape names**. Es erkennt Namen im
   Expression-Stil (FACS), Meta-Viseme und ARKit und füllt die 22 Mundformen; passe einzelne Zeilen in der Liste darunter
   an, falls nötig. Setze *Mouth Strength* (beginne mit 0.7 für Expression-Gesichter) und lass *Mouth Blend Seconds* auf
   0.07. Optional: *Mouth Material Property*, *Look At Bone*.
4. **Verbinden.** Setze am Bot oder an der Bot Conversation *Body* = *Custom* und *Custom Body* = dein Bot Body. Ein
   eigener Körper hat keine Caption-Karte: Verdrahte *On Caption Changed* mit einem TextMeshPro-Text neben dem Modell.
5. **Prüfen und testen.** Starte `RAUM → Building Blocks`, Tab Check. Er warnt vor falsch geschriebenen Animator-Zuständen,
   Blendshape-Indizes, die es nicht gibt, einer leeren Mundtabelle, nur ein oder zwei abgebildeten Formen und einer Bot
   Conversation ohne *Default Persona Id*. Teste dann in der RAUM-App (der Bot spricht nicht im Play Mode).

**Abbildung für Modelle mit Expression-Blendshapes (FACS-Stil).** Diese Tabelle wurde mit `jawDrop`, `lipFunneler`,
`lipPucker`, `lipStretcher`, `lipPressor`, `lipSuck` und `upperLipRaiser` getestet. Sieben Blendshapes decken alle 22
Formen ab.

| Mundform-Ids | Blendshape | Sieht aus wie |
|---|---|---|
| 0 | none (-1) | Stille |
| 1, 2, 9, 11, 12, 20 | `jawDrop` | offen |
| 3, 5, 8, 10, 13, 16 | `lipFunneler` | gerundet |
| 4, 6, 15 | `lipStretcher` | breit |
| 7 | `lipPucker` | gespitzt |
| 14, 17, 19 | `upperLipRaiser` | Zungen- und Zahnlaute |
| 18 | `lipSuck` | f, v: Unterlippe unter den Zähnen |
| 21 | `lipPressor` | p, b, m: Lippen geschlossen |

*Auto-map* erzeugt für Expression-Namen genau diese Tabelle; die Liste im Inspector zeigt sie als Form → Blendshape-Name.

**Andere Modelltypen.** *Auto-map* füllt diese wie unten (gegen ihre Benennung geprüft, noch nicht an einem echten Modell
dieser Art):
- *Fertige Viseme-Blendshapes* (Oculus/Meta-Stil: `viseme_aa`, `viseme_O`, `viseme_PP` …): Bilde jede der 22 Formen auf
  den nächsten Viseme-Blendshape ab, z. B. 21 → `viseme_PP`, 18 → `viseme_FF`, 7 und 8 → `viseme_O`.
- *Blendshapes im ARKit-Stil:* offen → `jawOpen`; gerundet → `mouthFunnel`; gespitzt → `mouthPucker`; breit →
  `mouthStretch_L` oder `_R` (wähle eine Seite oder nimm eine kombinierte Form, wenn dein Modell eine hat); geschlossen →
  `mouthClose` oder `mouthPressLeft`; f, v → `mouthRollLower`.

<a id="bot-body-best-practices"></a>

## Bewährtes und typische Fehler

- **Genaue Zustandsnamen.** Ein Zustand namens `talking` oder `Talking ` (Leerzeichen am Ende) wird stillschweigend nicht
  benutzt. Der Check warnt.
- **Stärke und Überblendung abstimmen.** Die gesprochene Form geht auf *Mouth Strength* × 100, die anderen zurück auf 0,
  überblendet über *Mouth Blend Seconds*. Expression-Blendshapes sind meist für volle Emotionen gebaut: Öffnet sich der
  Kiefer zu weit, senke *Mouth Strength* (0.6–0.8 ist typisch für Gesichter im FACS-Stil); ein Mund, der springt, wirkt
  roboterhaft, einer, der länger als 0.1 s überblendet, wirkt genuschelt. Erst wenn eine einzelne Form bei jeder Stärke
  noch falsch aussieht, baue dafür einen eigenen „Speech“-Blendshape.
- **5–8 unterscheidbare Formen nutzen.** Eine oder zwei Formen sehen aus wie eine Puppe, die den Mund auf- und zuklappt.
- **Look At Bone richtet +Z auf den Betrachter** (bis zu 120° pro Sekunde, auf jedem Gerät zu dieser Person). Das Gesicht
  muss entlang +Z dieses Bones schauen. Schaut dein Modell entlang einer anderen Achse, zeigt es den Hinterkopf (in einem
  Test gesehen: ein Modell um etwa 155° gedreht). Abhilfe: ein leeres „LookAt“-Objekt anlegen, dessen +Z aus dem Gesicht
  zeigt, den Kopf darunter setzen und es als *Look At Bone* eintragen.
- **Animierte Köpfe sind in Ordnung.** Das Look-at wird nach dem Animator angewendet, es funktioniert also über
  Animationen. Animiere die Rotation des Look At Bone nicht in den Clips `Talking` oder `Idle`.
- **Charaktere ohne Gesichts-Blendshapes** (stilisiert, ein Roboter): Nimm *Mouth Material Property* (1, während ein Laut
  gesprochen wird, 0 bei Stille). Sie lässt sich mit Blendshapes kombinieren.
- **Antworten ohne Mund-Daten.** Manche Stimmen einer Bot Conversation senden keine Mundformen. Der Mund folgt dann der
  Lautstärke der Stimme: geschlossen (Form 0), dann zunehmend offene Formen 6, 3, 4 und 2. Bilde auch die Formen 2, 3, 4
  und 6 ab.
- **Ein Skinned Mesh Renderer für das Gesicht,** und halte das Gesichtsmesh im üblichen Budget für Charaktere auf einer
  Quest.
- **Captions sind deine Sache.** Ein eigener Körper hat keine Caption-Karte: Verdrahte *On Caption Changed* oder
  *On Full Text Changed* des Bot mit einem Text.

**Testliste (in der RAUM-App):**
- Der Mund bewegt sich mit den Worten.
- `Thinking` erscheint vor dem ersten Text (und während eine Bot Conversation an einer Antwort arbeitet).
- Der Kopf dreht sich dir zu, nicht von dir weg.
- `Disappear` und `Appear` sehen richtig aus.
- Captions erscheinen in deinem Textfeld.
