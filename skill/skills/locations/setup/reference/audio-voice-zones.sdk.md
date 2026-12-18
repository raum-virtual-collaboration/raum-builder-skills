# Audio- und Voice-Zonen — Bauteile des Weges Kunde (Creator SDK)

> Die allgemeinen Regeln stehen in [audio-voice-zones.md](audio-voice-zones.md) (Zonenaufteilung, Zählwerte, Höhen). Hier steht, wie das Creator SDK die Raumtrennung umsetzt (Quelle: [SDK-README](../../../../sdk/README.md)). Die Abschnittsnummern bleiben.

## 1. Kernregel

**Mit aktueller RAUM-App:** Beide Muster ohne UnityEvents mit Sound Group + Sound Zone ([Sound-Zone-Regel](tool-placement-and-behavior-rules.sdk.md), README `#sound-zones`): Muster A = eine Gruppe und Zonen mit Pegel; Muster B = eine Gruppe je Klangbett, jede Zone nennt die Pegel aller betroffenen Gruppen, Verschachtelung über Priority statt Verdrängungsgraph. Damit entfallen NULL-Ziele und asymmetrische Collider-Schaltungen strukturell.

## 7. Raumtrennung im Creator-SDK

Im Creator-SDK ([placeholders-and-zones.sdk.md](placeholders-and-zones.sdk.md), keine eigenen Scripts) bauen SDK-Komponenten die Trennung von Stimmen und Klang zwischen Räumen. Die Rezepte stehen in der README, nicht hier; dieser Abschnitt sagt nur, welches Werkzeug wofür gilt.

- **Stimmen zweier Räume mit Türen:** [Rezept `two-rooms-music`](../../../interactive-assets/interactions/reference/rezepte/raum-ton-anzeige.sdk.md#two-rooms-music) (Voice Zone über die ganze Location in Priority Low, je Raum eine Voice Zone mit *Private Room*, ein Event Gate *Any Of* über beide Türen schaltet die Raumzonen). Bei **einer** Tür genügt *Voice Zone When Closed* am Interactive Hinge, ohne Gate (`#interactive-hinge`). Ein Besprechungsraum in der Location-Zone: *Private Room* (`#voice-zone`, Regeln [Sound-Zone-Regel](tool-placement-and-behavior-rules.md) und [Sound-Zone-Regel](tool-placement-and-behavior-rules.md)). Große Locations mit Etagen: *Voice Levels* (`#voice-levels`, [Sound-Zone-Regel](tool-placement-and-behavior-rules.sdk.md)).
- **Klang** (Außengeräusche drinnen leiser, ruhige Kabine, Hallenmusik draußen leise): Sound Group + Sound Zone (`#sound-zones`, [Sound-Zone-Regel](tool-placement-and-behavior-rules.sdk.md)); Überlappung über Priority; offline prüfen mit RAUM/Sound Check.
- **Musik pro Raum:** eine Music Speaker Group je Raum, in der Tür ein Lautsprecher, der den anderen Raum spielt und mit demselben Gate eingeblendet wird ([Rezept `two-rooms-music`](../../../interactive-assets/interactions/reference/rezepte/raum-ton-anzeige.sdk.md#two-rooms-music), `#music-speaker-group`). Musik folgt nicht den Voice-Zonen: Zonen betreffen nur Stimmen.
- Ein Host-Test steht aus: Verhalten im Host als UNVERIFIED führen, solange es niemand im Host getestet hat.

**Nur für Apps, die Sound Group und Sound Zone noch nicht kennen** (sie spielen jede Quelle in der eigenen Lautstärke, README `#sound-zones`): ein Muster mit Event Gate (Host-Test nicht belegt). Ein Event Gate (*Any Of*) aus *On Opened* / *On Closed* beider Türen, je Raum eine Presence Zone; das Ergebnis gilt pro Person lokal (*All Of* → Stumm-Gruppe des anderen Raums). Der SDK Doctor meldet dafür den Befund `event-gate-local-input` (README `#check-findings`: das Ergebnis weicht zwischen Personen ab; Abhilfe ist ein geteiltes Event als Eingang); bleibt er stehen, in der Checkliste mit dem Code als „bewusst“ begründen. Für neue Arbeit gilt der Weg oben.
