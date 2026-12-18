# Tool-Positionierung und Verhalten — Bauteile des Weges Kunde (Creator SDK)

> **Nur mit dem Creator SDK.** Die allgemeinen Regeln (Höhen, Abstände, Zonenlogik) stehen in [tool-placement-and-behavior-rules.md](tool-placement-and-behavior-rules.md). Hier steht, wie das Creator SDK sie umsetzt (Quelle: [SDK-README](../../../../sdk/README.md)). Die Regel-IDs bleiben unverändert.


### 4.2 Türen und Sprachzonen

> *Zusatz:* Prüfung der Türzone: SDK-Check `door-zone-large` (ab 4× dem Raumvolumen). Doppeltür: Event Gate *Any Of* aus beiden *On Opened*.

> *Zusatz:* Treppenzone in der Etagen- **und** der Sektorstufe: *Voice Levels* Floors Or Areas + Sectors. Lückenlose Abdeckung je Stufe: SDK-Check `voice-level-gap`, Offline-Prüfung RAUM/Voice Check.

> *Zusatz:* `VoiceZone` mit **Private Room** an (die Raumzone = *Voice Zone When Closed* der Hinge).

> Im SDK gibt es keinen zentralen Stufen-Controller; jede `VoiceZone` sagt selbst, in welchen Stufen sie gilt: Feld **Voice Levels** (Flags *Whole Location* = Global, *Floors Or Areas* = Levels, *Sectors*; Standard alle drei). Die Zone wird beim Aufbau gegen `QualitySettings.voiceZoneLevel` geprüft und sonst wie eine geschlossene Tür 250 m tief geparkt — kein `Update` pro Zone. Räume, Türzonen und Bühnen bleiben auf allen drei Stufen. Ab etwa 40 m Ausdehnung oder mehreren Etagen alle drei Stufen anlegen (Check `voice-levels-suggested`); die Sektorstufe muss vollständig sein. Braucht eine aktuelle RAUM-App; eine ältere App nutzt jede Zone in jeder Stufe — die *Whole Location*-Zone daher Priority Low, dann verhält sich die alte App wie die Stufe Global.

### 4.3 Audio

> Im SDK gibt es keinen Trigger-Baustein für Audiozonen; Audiozonen baut man aus **Sound Group** (Audio Sources, die gemeinsam lauter/leiser werden; Kategorie Ambience / Music / Effects) und **Sound Zone** (Fläche aus allen Trigger-Collidern am Objekt und darunter, optional per *Shape Tag* weitere getaggte Collider; je Zeile Gruppe + Pegel drinnen). Die Lautstärke ist *Volume der Quelle* × Gruppenpegel × Zonenpegel × Workspace-Faktor der Kategorie (`soundAmbienceVolume` usw., fehlt = 1). Bei Überlappung gewinnt je Gruppe die höhere **Priority**, bei gleicher der leisere Pegel — nicht „zuletzt betreten“, nicht multipliziert. Muster A (ein Umgebungsbett): eine Gruppe, Quelle mit *Volume* 0,01, Zone über dem Gebäude mit Pegel 0. Muster B (mehrere Klangbetten): mehrere Gruppen, jede Zone listet ihre Pegel für alle betroffenen Gruppen, verschachtelte Zonen mit steigender Priority — keine UnityEvents, keine Collider-Schaltungen. Tür: zwei Zonen über derselben Fläche (Tür zu / Tür offen) per `SetZoneActive` vom Hinge. Rein lokal, kein `Update` pro Zone. Offline-Test: RAUM/Sound Check; Demo-Station `l-sound-zones`. Eine SDK-Voice-Zone hat im Authoring keinen Collider (das Tag-Verfahren gilt im SDK nicht): die Boxen der Sound Zone eigens anlegen. Braucht eine aktuelle RAUM-App.
