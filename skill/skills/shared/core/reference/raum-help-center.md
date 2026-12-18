# RAUM Help Center (Bedienung von RAUM)

- **Wofür:** Einziger Ort im Skill, der die Adresse des RAUM Help Center nennt und die Stellen aufzählt, auf die der Skill dorthin verweist.
- **Wer liest das:** Jede Rolle, die erklären müsste, wie RAUM selbst bedient wird (App, Portal, Upload, Workspace, Rollen, Geräte).

## Regel

Anleitungen zur Bedienung von RAUM selbst stehen **nicht** im Skill: die App, RAUM Central und das Manage-Portal, der Upload von 3D Assets, Workspaces, Rollen, die Tools in der App, Geräte und Versionen. Der Skill beschreibt, was gebaut und geprüft wird (Modell, Szene, Bundle, Komponenten); wie man es in der RAUM-Oberfläche hochlädt, freigibt oder bedient, steht im Help Center. Verweise darauf gehen immer auf diese Datei und nicht auf die Adresse selbst. So bleibt die Adresse an einer Stelle austauschbar.

## Adresse

Help Center: <https://beta.raum.app/academy/help>

Das Help Center ist eine einzige Seite. Die Anker folgen dem Muster `#hc-NN-<kapitel>-<titel>`. Die Adresse kann sich ändern; ändere sie nur hier.

## Genutzte Anker

Alle Anker sind gegen die Seite geprüft. Läuft ein Anker trotzdem ins Leere, öffnet er die Seite, und der Artikel ist über das Inhaltsverzeichnis zu finden.

| Thema | Anker | Stand |
|---|---|---|
| 3D Assets hochladen und herunterladen | <a id="hc-07-asset-management-upload-download-3d-media-assets"></a>`#hc-07-asset-management-upload-download-3d-media-assets` | geprüft |
| Media Assets verwalten | <a id="hc-07-asset-management-managing-media-assets"></a>`#hc-07-asset-management-managing-media-assets` | geprüft |
| 3D Assets vorbereiten, allgemein | <a id="hc-08-asset-preparation-general-3d-asset-preparation"></a>`#hc-08-asset-preparation-general-3d-asset-preparation` | geprüft |
| Metadaten von 3D Assets | <a id="hc-08-asset-preparation-metadata-3d-assets"></a>`#hc-08-asset-preparation-metadata-3d-assets` | geprüft |
| Converter | <a id="hc-08-asset-preparation-converter"></a>`#hc-08-asset-preparation-converter` | geprüft |
| Anforderungen an ein Modell | <a id="hc-08-asset-preparation-model-requirements"></a>`#hc-08-asset-preparation-model-requirements` | geprüft |
| Anforderungen an eine Szene | <a id="hc-08-asset-preparation-scene-requirements"></a>`#hc-08-asset-preparation-scene-requirements` | geprüft |
| Anforderungen an ein Symbol | <a id="hc-08-asset-preparation-symbol-requirements"></a>`#hc-08-asset-preparation-symbol-requirements` | geprüft |
| Location (Workspace) | <a id="hc-05-team-workspace-location"></a>`#hc-05-team-workspace-location` | geprüft |
| Einen Workspace anlegen | <a id="hc-05-team-workspace-create-a-workspace"></a>`#hc-05-team-workspace-create-a-workspace` | geprüft |
| Funktionen und Tools im Workspace | <a id="hc-05-team-workspace-features-tools"></a>`#hc-05-team-workspace-features-tools` | geprüft |
| Bearbeitungsmodus | <a id="hc-05-team-workspace-edit-mode"></a>`#hc-05-team-workspace-edit-mode` | geprüft |
| Speichern und Konfiguration (Persistenz) | <a id="hc-05-team-workspace-persistence-settings-and-configuration"></a>`#hc-05-team-workspace-persistence-settings-and-configuration` | geprüft |
| Zugang zum Workspace | <a id="hc-06-access-management-workspace-access"></a>`#hc-06-access-management-workspace-access` | geprüft |
| Rollen und Mitglieder | <a id="hc-14-deep-dive-membership-member-management-user-roles"></a>`#hc-14-deep-dive-membership-member-management-user-roles` | geprüft |
| Tool Archiv | <a id="hc-10-tools-features-archive"></a>`#hc-10-tools-features-archive` | geprüft |
| Tool Music Box | <a id="hc-10-tools-features-music-box"></a>`#hc-10-tools-features-music-box` | geprüft |
| Tool Whiteboard | <a id="hc-10-tools-features-whiteboard"></a>`#hc-10-tools-features-whiteboard` | geprüft |
| App-Version | <a id="hc-11-access-and-navigation-version"></a>`#hc-11-access-and-navigation-version` | geprüft |
| Unterstützte Geräte | <a id="hc-13-it-considerations-integrators-guide-supported-devices"></a>`#hc-13-it-considerations-integrators-guide-supported-devices` | geprüft |

Die vollständige Adresse eines Ankers ist die Adresse oben plus der Anker, also `…/academy/help#hc-07-asset-management-upload-download-3d-media-assets`.

## Wann der Skill hierher verweist

Der Skill bereitet vor (Bundles bauen, Dateinamen je Plattform, Upload-Ordner, Abnahme vor dem Upload) und nennt den Bundle-Typ je Bundle. Alles danach steht hier im Help Center und nicht im Skill:

- **Hochladen** eines Bundles oder 3D Assets in RAUM (Anmeldung, Portal, welcher Bereich oder Tab für welchen Typ, Schalter beim Hochladen, ausgegraute Schaltflächen, Hilfe bei Problemen): Artikel zu Upload und Media Assets verwalten. Ist unklar, welcher Bereich für den Typ gilt, fragt der Skill den Nutzer.
- **Workspace und 3D Assets:** Workspace anlegen, Zugang, Rollen und Mitglieder, 3D Assets verwalten und vorbereiten (Artikel unter Workspace, Zugang, Asset Management).
- **Bedienung der App:** Tools in der App, Bearbeitungsmodus, Geräte einrichten, App-Version und unterstützte Geräte.
- Anforderungen an Modell, Szene und Symbol aus Sicht der RAUM-Oberfläche: die Help-Center-Artikel zu den Anforderungen. Die Regeln des Skills ([model-scene-rules.md](model-scene-rules.md)) gelten weiter; bei einem Unterschied zwischen beiden beide Aussagen nennen und nicht still ausgleichen.

## Was hier nicht steht

Kein Schritt-für-Schritt aus dem Help Center, keine Kopie seiner Texte. Wer die Bedienung braucht, öffnet die Seite.
