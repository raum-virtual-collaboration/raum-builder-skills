# RAUM Content Guide — buttons and components (Creator SDK)

> **Creator SDK.** The general rules (text **T**, shadows and lighting **S**) are in [content-guide.md](content-guide.md). Here are the button rules **B** and the lines of text and shadows that name an SDK component. Rule numbers and section numbers are unchanged; every rule lives in exactly one of the two files.

How to build text, shadows and buttons so your content looks like part of RAUM and runs smoothly on Quest
headsets. This guide adds to the SDK README: the README says *what* a component does, this guide says *how to
use it well*. Rules are numbered **T** (text), **S** (shadows and lighting), **B** (buttons) so they can be
referenced, like the README's R-rules.

The **RAUM baseline** values below are the same kind of reference values as in [content-guide.md](content-guide.md).

---

## 1. Text — component parts

### 1.5 Performance (continues [content-guide.md](content-guide.md) §1.5)

- **Rich Text off** on static text; on only where you wire *Room Label → On Label Text Changed*.
- Text that changes (Timer Display, Room Label) is fine — they send only when the value changes. Don't drive text
  from anything that fires every frame.
- Texts that change at runtime with names from RAUM (Room Label) may contain characters that are not in your
  atlas — they show as boxes. If your workspace uses non-Latin names, add a **Dynamic** fallback font asset
  (Noto Sans) to your font's *Fallback Font Assets*; that is the only case for a dynamic atlas.

### 1.6 Languages

RAUM has no translation system for content. For bilingual content either show both languages (primary large,
second language smaller below), use a **Synced Selector** with one option per language (a language switch for
everyone), or keep signs language-neutral (icons, pictograms).

### 1.7 Text rules (T9; T1–T8 and T10–T12 are in [content-guide.md](content-guide.md))

| # | Rule |
|---|---|
| T9 | Texts filled from RAUM (Room Label): word wrap on, Overflow *Ellipsis*, a Dynamic fallback font if non-Latin names are possible. |

---

## 2. Shadows and lighting — component parts

### 2.4 Interactive and movable objects (continues [content-guide.md](content-guide.md) §2.4)

How each kind gets its shadow:

| Object | Shadow |
|---|---|
| Grabbable object (Grabbable Spawner) | Contact shadow as a **separate child** with the shadow material. Hide it while the object is held or lifted — there is no automatic fade; a shadow floating under a lifted object looks wrong. Simplest: no contact shadow, rely on probes. |
| Spawnable Object (media library) | Contact shadow mesh as part of the model (it is placed on any floor, there is no lightmap). Bake cavities/self-shadowing into the texture (§2.6). |
| Door, flap, lid (Interactive Hinge) | Frame and floor are static and baked. The moving leaf: settings above, a slim contact shadow on the floor at the pivot side (RAUM doors do exactly this). Exclude the leaf from the bake, otherwise its shadow stays on the floor when opened. |
| Drawer, lift, exploded part (Synced Mover, Synced Animator) | Moving part: settings above, cavity darkening baked into its texture. The opening it moves out of is baked with the part in the rest position. |
| Button, switch, small fixed part on a static object | May stay static and be baked if it does not move (visual press travel of a few mm is fine). Otherwise settings above. |
| Things only shown/hidden (Active When On, Selector options) | Static and baked only if they are visible in the baked state; otherwise treat as movable, since a baked shadow stays when they are hidden. |

---

## 3. Buttons

### 3.1 How RAUM buttons behave

- *On Press Started* fires the moment the hand touches the trigger collider, *On Clicked* when it lets go (README
  `#interactive-button`) — there is no travel to push through. Repeated touches within 0.05 s are ignored (core
  `ButtonBase.doublePressThreshold`).
- Every accepted press vibrates the controller briefly (the button's *Haptics* setting).
- RAUM buttons have **no built-in click sound**: use the Feedback component (`PlaySuccess()` / `PlayFail()` from *On Clicked*, built-in chime/buzz and flash, README `#feedback`), or wire an Audio Source by hand ([Erstes interaktives Objekt](../../../interactive-assets/interactions/reference/erstes-interaktives-objekt.sdk.md#first-interactive-object)). RAUM has **no hover
  state** (the SDK button has no hover event).
- Every 3D Audio Source (Spatial Blend 1) has **Spatialize on** and Doppler Level 0: RAUM runs a spatializer, a 3D
  source without it is only panned. Spatialize needs a Spatial Blend above 0 (use 1); at 0 the source stays 2D
  whatever the checkbox says. The checkbox is greyed out in the SDK project (no spatializer plugin there) but
  the value is kept and read by the app: set it by script (`spatialize = true`) or with the Check fix
  `audio-not-spatialized` (README `#sounds`). Spatialized is the rule: a source is 2D (heard everywhere alike) only
  when that is explicitly wanted — an announcement, an ambient bed — and the choice is written down (Check Info
  `audio-heard-everywhere` lists every 2D source).
- "On" is shown with a warm accent (RAUM menus: #FFC306; RAUM content buttons: an orange ring #CC6748 around the
  button). Tiles are dark grey (#53565D) with a white icon or label. These are values measured in RAUM's own content,
  not SDK rules.
- Controls only certain roles may use are **hidden** from everyone else (RAUM's own content buttons are host and
  above, hidden for others; the SDK default *When Role Not Allowed* = Hide).
- A control that is on but may not be changed right now stays visible in its *on* look, greyed out
  ("active but locked").

### 3.2 Anatomy and size

```
ButtonRoot        Interactive Button + trigger collider (Is Trigger)
├─ Cap            the visible, pressable part
│  ├─ Label/Icon  TextMeshPro 3D or icon, on the cap or directly above it
├─ IndicatorOn    state visual: ring, LED, lit icon (Active When On)
├─ IndicatorOff   optional: dim version (Active When Off)
└─ LockedHint     optional: grey overlay or lock icon (see §3.4)
```

| Part | Value |
|---|---|
| Pressable face | ≥ 3 × 3 cm, 4–5 cm recommended for standing use; large wall/floor buttons as big as you like (RAUM: 2–5 cm) |
| Trigger collider | 0.5–1 cm larger than the cap on each side and ≈ 1 cm in front of the face, so a fingertip hits it before the hand collides with the cap (RAUM baseline; the README only asks for a trigger collider on the object or a child) |
| Spacing | ≥ 1.5 cm between the trigger colliders of neighbouring buttons |
| Press directions | *Allowed Press Directions* = the side the hand really comes from: *Up* for a cap or plate pressed from above, *Front* for a button facing the player on a wall or panel; all sides when unsure. RAUM takes the side from the hand's approach in the button's axes (README `#interactive-button`); a wrong restriction refuses every press by hand |
| Height | standing: 0.9–1.5 m, seated: 0.7–1.1 m |
| Label | ≤ 2 words, icon + word preferred, cap height 0.8–1.5 cm (T5) |
| Sensor an object presses | A tool's tip, a key, a placed part: *Trigger Tags* = a prefixed Tag Component tag on exactly the pressing part, *Hands Press* off (current apps), otherwise every hand presses it. *Trigger Object Names* only as a fallback for older apps (README `#interactive-button`, pitfalls) |

### 3.3 States and how to show them

| State | Must show | How to build it with the SDK |
|---|---|---|
| Idle / pressable | That it is a button: raised cap, contrasting icon or label | Model and material; dark tile + white icon matches RAUM |
| Pressed | Immediate feedback (≤ 0.1 s) | Haptics on (default). Optional press animation: *On Press Started* → Animator Set Bool `pressed` = true, *On Clicked* **and** *On Press Cancelled* → false (a press can end without a click: hidden, locked, role taken away — README `#interactive-button`); cap moves 2–5 mm in over 0.1 s |
| On / Off (Toggle) | The state, visible **on the button itself**, also for late joiners | *Active When On* = `IndicatorOn`, *Active When Off* = `IndicatorOff`. Never only via the label text, never only via the effect somewhere else in the room |
| Selected (one of several) | Which option is chosen | Synced Selector: each option's *Active When Selected* also lists that button's `IndicatorOn` |
| Not allowed for my role | Either nothing (hidden) or clearly locked | §3.4 |
| Locked right now | That pressing does nothing, and ideally why | A group of controls: an **Interaction Scope** on their parent with a condition from shared state (README `#interaction-scope`); a single control: `SetInteractable(false)`. Either way show `LockedHint` from the same shared state (§3.5) |
| Busy (effect still running) | That the press was taken and something is happening | Disable the button until the effect ends (§3.5 recipe) and/or show a running indicator |

Use one accent color for "on/selected" in the whole location. Don't use pure green/red as the only difference
between on and off (color blindness) — the indicator also changes shape or brightness.

### 3.4 Roles

Roles: guest, user, host, admin, owner, support, superadmin (plus billinguser).

| Situation | Build |
|---|---|
| Controls others should not know about (presenter remote, staff functions) | **Hide** — the RAUM default. Put all of them under one object with **Role Visibility** instead of setting each button. |
| Controls whose existence matters to everyone ("Start presentation — host only") | *When Role Not Allowed* = **Disable** + a visible lock: a `LockedHint` child with **Role Visibility** *Visible For Roles* = the roles that may **not** press (e.g. guest, user). |
| Explain why | A small static label next to the button, e.g. "Host only", shown by the same Role Visibility as the lock. RAUM gives no "not allowed" message for content buttons. |
| Different controls per role at the same place | Two sets under two Role Visibility objects (e.g. host sees *Start*, guests see a *Waiting for host* sign). |
| Diagnostics, test buttons, debug lamps (only while testing) | Under one **Debug Visibility** (README `#debug-visibility`): shown only while the workspace's *Debug* setting is on (backend: workspace configuration, Developer Mode). Role = *who*, Debug = *when*; staff-only diagnostics = Debug Visibility inside a Role Visibility (README `#debug-or-role`). Never a builder switch that ships the diagnostics to everyone. |

Role presets (Presenter, Staff, Everyone) and why restricted presets always include **support** and **superadmin**:
README `#roles`. Use the presets consistently in one location.

Disable mode alone makes the button look exactly like an enabled one — pressing it does nothing, with no feedback.
**Never use Disable without a visible lock.**

### 3.5 Recipes

**Toggle with indicator (light switch):** Interactive Button (Toggle), *Active When On* = `Lamp` + `IndicatorOn`,
*Active When Off* = `IndicatorOff`.

**Presenter button everyone sees but only presenters press:** Interactive Button, *Allowed Roles* = Presenter
preset, *When Role Not Allowed* = Disable. Child `LockedHint` (lock icon + "Host only" label) with Role Visibility,
*Visible For Roles* = guest, user.

**Busy while a motion runs (drawer, lift):** Toggle button → *On Toggle On*: `MoveToDestination()` and
`SetInteractable(false)` on the button → Synced Mover *On Reached Destination*: `SetInteractable(true)` (same for
Off / rest). The button's events run on every device, so every device locks and unlocks (R4, R7). For several
controls: an Interaction Scope with the condition *Button On* (Invert) on their parent instead of per-button calls.

**Tabs:** Synced Selector; each tab button (Button mode) has an `IndicatorOn` child listed in its option's
*Active When Selected*. *Start Selection* = 0 so one tab is always visibly selected.

**Destructive action (Reset):** a two-step selector ("Reset?" → "Confirm") or a Hold Action that must be held for
a set time ([Rezept `hold-to-confirm`](../../../interactive-assets/interactions/reference/rezepte/steuerung.sdk.md#hold-to-confirm)), physically apart from the everyday buttons, labelled with what it
resets. *Hold* mode alone is no protection: it fires at the first touch, there is no hold time (README
`#interactive-button`).

### 3.6 Heuristics checklist

Before delivering, go through every button:

- [ ] **Recognizable** — looks pressable without explanation (cap, icon/label, T5 size).
- [ ] **Status visible** — Toggle/selected state shown on the button itself, also for someone joining later (R5).
- [ ] **Feedback** — haptics on; for buttons whose effect is far away or delayed, a visual reaction on the button.
- [ ] **Consistent** — same size, height, press direction, accent color and role handling across the location.
- [ ] **Error prevention** — destructive actions confirmed (two-step, or a Hold Action — README
      [Rezept `hold-to-confirm`](../../../interactive-assets/interactions/reference/rezepte/steuerung.sdk.md#hold-to-confirm); not Hold mode alone: no hold time), apart from other buttons; triggers of
      neighbours don't overlap.
- [ ] **Locked is explained** — no silent dead button: disabled buttons show a lock and, where helpful, why.
- [ ] **Roles** — restricted presets include support and superadmin; hidden vs locked chosen on purpose (§3.4).
- [ ] **Multiplayer** — indicators wired to state, not to *On Clicked*; step calls (`ToggleState()`,
      `SelectNext()`, `Add()` …) only from *On Clicked*, never from state events (R4).

### 3.7 Button rules

How a button must look (anatomy, material minimum, states, acceptance list) is in [ui-design-baseline.md](ui-design-baseline.md); the rules below set sizes and behaviour and win on every number.

| # | Rule |
|---|---|
| B1 | Pressable face ≥ 3 × 3 cm (4–5 cm recommended); trigger 0.5–1 cm larger and ≈ 1 cm in front; ≥ 1.5 cm between neighbouring triggers. |
| B2 | *Allowed Press Directions* match where the hand comes from (*Up* for buttons pressed from above), or all sides. Never *Front* only on a cap or plate pressed from above (Check `button-up-not-allowed`). |
| B3 | Label ≤ 2 words, TextMeshPro 3D on or above the cap (a UI canvas on the button stays visible when the button is hidden). |
| B4 | Every Toggle shows its state on the button with Active When On/Off; every selector option marks its button with Active When Selected. |
| B5 | Haptics on; press feedback within 0.1 s. |
| B6 | One accent color for on/selected per location; on and off also differ in shape or brightness. |
| B7 | Role-restricted controls: Hide by default, grouped under Role Visibility. |
| B8 | Disable only with a visible lock (Role Visibility on a `LockedHint`); `SetInteractable(false)` only together with a visible locked/busy look. A group of controls is locked by an Interaction Scope (README `#interaction-scope`), not by calls on each control. |
| B9 | Restricted role presets always include support and superadmin. |
| B10 | Long-running effects lock their button until they finish (busy recipe). |
| B11 | Destructive actions: confirmation step or a Hold Action ([Rezept `hold-to-confirm`](../../../interactive-assets/interactions/reference/rezepte/steuerung.sdk.md#hold-to-confirm)), placed apart. Hold mode alone has no hold time and protects nothing. |
| B12 | No design that depends on hover — RAUM has none. |
| B13 | Diagnostic and test parts (lamps, test buttons, debug bars) sit under one Debug Visibility, not behind a build-time switch; older apps without the component show them to everyone (README `#debug-visibility-pitfalls`). |
| B14 | Parts hidden per role, badge or debug are separate objects in the model export, never joined into the main mesh: Role / Badge / Debug Visibility switch whole objects (case: the pink refill grip is joined into the magazine mesh, so only the button could be hidden, the grip stays visible). |

### 3.8 What buttons can't do yet

| Missing | Workaround today |
|---|---|
| Event or haptic for a press refused up front (wrong role, not interactable, scope closed) — *On Press Cancelled* fires only when a running press is ended | Visible lock + explanation (B8) |
| Built-in disabled look for *Disable* mode | `LockedHint` with Role Visibility |
| Hover / hand-near event | none — make buttons recognizable without hover |
| Adjustable haptic strength/duration | fixed short pulse |
| Built-in press travel or color tint | Feedback for a flash/chime on the visible renderer, not on a zone (README `#feedback`); press travel: Animator + Animator Set Bool/Float |
| Networked `SetInteractable` | a group of controls: Interaction Scope, decided per person from shared state (README `#interaction-scope`); a single control: call it from the events of a networked button or of shared state (R7) |
