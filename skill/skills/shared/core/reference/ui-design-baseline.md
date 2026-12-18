# Minimum design for 3D UI elements and objects

A neutral floor for anything the user sees and touches in VR: buttons, panels, labels, displays and small objects.
It sets no brand look — colours, typeface and style come from the brief (a short UI style note per element class).
Its only job is to stop the usual result: a flat box with text on it. Base device is Quest with tracked hands and
controllers.

The press mechanics, sizes and component settings of RAUM buttons are rules **B1–B12** in
`content-guide.sdk.md` §3.7. They are not repeated here, and their numbers win. If a number below ever disagrees
with a B rule, keep the B rule and report the conflict; do not pick silently.

Every number carries its source and the date the page was read. Where no verified source exists, the text says
"measure in the headset" instead of inventing a value.

---

## 1. Anatomy of a button

A pressable element has these parts, each its own object so it can be moved, tinted or hidden alone (B14):

| Part | What it does | Minimum |
|---|---|---|
| Backplate | Carries and groups. One shared plate for a row of buttons, opaque. | Opaque, not transparent [S3] |
| Hub / base | Fixed body the cap sits in. Gives the button a place to go back to. | Visible gap or step between hub and cap |
| Cap | The part that moves when pressed. Has real thickness. | Thickness and a rounded or chamfered edge, never a bare plane or sharp-cornered box |
| Edge | Bevel or radius catches light and shows the shape from the side. | At least one highlight line along the rim under typical light |
| Label | Short text (B3), optional icon. | Sits on or above the cap, lit separately from it |
| Spacing | Room between neighbours and from the plate edge. | B1 (neighbour spacing) |

Rules of thumb:

- The cap must read as a physical object from the side, not only from the front. Check it from 45° left and right.
- Rounder shapes are easier to hit by eye or ray and look less like a blockout. visionOS guidance states this for
  eye targeting [S5]; the same shape works for fingertips.
- Visual size and hit size are two things: a small icon may stay small if the invisible trigger reaches the
  minimum (B1; [S1] calls this hit slop).
- Group related buttons on one shared backplate, not one plate per button [S3].

## 2. Sizes

| What | Value | Source |
|---|---|---|
| Pressable face and trigger, spacing | B1 (≥ 3 × 3 cm, 4–5 cm recommended) | `content-guide.sdk.md` |
| Hit target for hand and controller use (Quest) | at least 48 dp; primary controls at least 60 dp; adjacent targets must not overlap | [S1] |
| Direct-touch button minimum (HoloLens 2 design, as cross-check) | 3.2 × 3.2 cm at 45 cm distance | [S3] |
| Direct-touch target minimum | 1.6 × 1.6 cm, not below 2° visual angle at 45 cm | [S3] |
| Ray or gaze target | not below 1° at 2 m (3.5 × 3.5 cm) | [S3] |
| Recommended target / icon / offset (flat XR panels) | 56 dp / 48 dp / 4 dp | [S4] |
| Space between targets (flat XR panels) | at least 8 dp | [S4] |
| Text on flat XR panels | 14 dp or larger, normal weight or heavier, sentence case | [S4] |

Note for review: B1 allows 3 cm as the smallest face, [S3] asks 3.2 cm for buttons at arm's length. The gap is
2 mm and B1 recommends 4–5 cm anyway. Use 4 cm or more for anything primary. Open question for the maintainers: raise
the B1 minimum to 3.2 cm or keep 3 cm.

How dp map to centimetres depends on the panel scale and distance, so for a 3D object use the B1 centimetre
values and use dp only for panels and text inside a canvas.

## 3. Material minimum

- No default grey, no unlit flat colour for any pressable part. The cap, hub and backplate each get their own material.
- PBR: base colour, roughness and metallic set deliberately. Metals read as metals (high metallic, lower roughness);
  plastic and rubber stay non-metallic. Do not leave every value at its default.
- Cap and backplate differ in value (light vs dark) or material class, so the cap separates from the plate even
  without colour. Test in greyscale.
- Label contrast: the label must be clearly lighter or darker than the cap; check it in the headset in both a bright
  and a dim location, not on the monitor. Heavier weights help legibility [S4].
- Opaque backplates. A transparent plate hides how deep the press goes, hurts legibility on busy surroundings and can
  swim with depth stabilisation [S3].
- The on / selected colour follows B6 (one accent per location, plus a difference in shape or brightness).
- Emission only on the state indicator, not on the whole cap.
- Baked shadows and cavity darkening follow content-guide §2.4; a button that moves may not be baked static.

## 4. States and feedback

RAUM has no hover (B12). The state before touch is **near**: the fingertip or controller tip is close but has not
touched. Vocabulary follows the shared state set of the component catalogue (`default`, `disabled`, `active`,
`selected`, `locked`, `pending`); `near` is the proximity form of hover and is the one a RAUM design must not skip.

| State | Visual | Audio | Haptic |
|---|---|---|---|
| idle (`default`) | Resting look, readable label | none | none |
| near | Subtle rim light or brightening of the cap that grows as the fingertip comes closer; no layout change | optional very soft tick | none |
| pressed | Cap travels visibly towards the hub, less than the trigger offset of B1; stays down while held | click on press; a separate, softer one on release | Pulse on press, within 0.1 s (B5) |
| disabled / locked | Dimmed and flatter; a visible lock or reason (B8); no near response | none, or a muted "denied" tick if touched | none or a short weak pulse |
| active / on / selected | Persistent accent plus a shape or brightness difference (B4, B6); toggle shows the latched state | none on idle; click on change | Pulse on change |
| busy / pending | Distinct from disabled, for example a slow progress ring or pulse on the label (B10) | none | none |

Feedback rules:

- Three channels at once for every press: seen, heard, felt. A button that only changes colour is not finished
  (touch has no physical stop in VR, so feedback has to carry it [S3]).
- Press and release use separate sounds. Contact start and end are both cues [S3].
- Use a firing threshold with hysteresis: it fires on the way down past a press point and only re-arms after the
  cap has come back past a lower release point, so a trembling hand does not double-trigger. The ui component
  catalogue lists a press point of 0.6 and release point of 0.35 of the travel as defaults; these are catalogue
  defaults, not field-verified for Quest, so tune them in the headset.
- Near-state distance: Meta's poke guidance enters the hover zone at 15 cm and leaves it at 20 cm on the normal axis
  [S2]. Use 15 / 20 cm as the start values for the near effect and the gap as hysteresis.
- Always give a second way to activate (ray plus trigger) for users who cannot poke [S3].
- Reduce motion: no overshoot or bouncing springs; travel is a straight, short ease.

## 5. Panels, labels and displays

- A panel is an object: a plate with thickness and an edge, not a floating plane. It carries a heading, content, and
  keeps text well inside the plate edge.
- Rounded corners on panels read better and look finished; Android XR panels default to 32 dp corners [S4].
- Place primary content inside a 41° field of view so the head does not have to turn [S4].
- Displays (counters, scores, timers) get a bezel or recessed frame and a distinct display surface, not text on a
  wall. Numbers use one weight and stay in one place; changing digits do not shift the layout.
- Do not attach text to moving objects [S4].
- Text follows the content guide T rules (font asset, size, outline); this file adds no text numbers.

## 6. Objects (props, furniture, signs)

- Every object has a clear silhouette from the distances it is seen from; if it looks like a box from 3 m, add a
  break in the outline (chamfer, step, taper).
- Three scales of detail: a large form, a medium part (handle, seam, edge) and a small material cue (texture or
  normal map). A single flat colour on a cube has none of the three.
- Interactive parts look interactive: handle, cap or grip is visually separate from the body (B14: separate objects
  too).
- Materials follow section 3; scale and texel density follow the model rules in the model segment.

## 7. Acceptance checklist: more than a box with text

Every item must be answered yes, in the headset, before an interactive element counts as done.

- [ ] The cap has thickness and a rounded or chamfered edge; from 45° to the side it still reads as a pressable
      object.
- [ ] Hub, cap and backplate are separate objects with separate materials; no default or unlit grey anywhere.
- [ ] The backplate is opaque; related buttons share one plate.
- [ ] The face, trigger and spacing meet B1; hit target is at least 48 dp, primary controls 60 dp [S1].
- [ ] The label is short (B3), lit separately, readable in a dim and in a bright location.
- [ ] States exist and look different: idle, near, pressed, disabled with a visible lock, active with a persistent
      indicator; none relies on hover (B12).
- [ ] Press gives picture, sound and haptic within 0.1 s (B5); release has its own cue.
- [ ] Press has a visible travel and a firing point with hysteresis.
- [ ] A second activation path (ray plus trigger) works.
- [ ] Greyscale test: cap, plate and label still separate.
- [ ] No design from another location was copied; the look comes from this location's brief.

## 8. Reference comparison

Compared against: Meta Horizon OS design pages, Apple visionOS Human Interface Guidelines, Android XR design pages.

| Field | Meta Horizon OS | visionOS | Android XR | This baseline |
|---|---|---|---|---|
| Minimum target | 48 dp, 60 dp primary [S1] | Not a number in the sources read; guidance is on shape and eye targeting [S5] | 56 dp recommended, 48 dp icon [S4] | B1 plus [S1]; Quest is the base device |
| Visual size vs hit size | Hit slop allowed [S1] | not read | 4 dp offset between target and icon [S4] | adopted as the trigger larger than the face (B1) |
| Near / hover | Hover zone enters 15 cm, leaves 20 cm [S2] | Standard hover effect on controls; scale effects can distract on frequent controls [S5] | Add hover and focus states; eye tracking hides hover from the app [S4] | `near` state, 15 / 20 cm start values |
| Depth / travel | Not specified in the pages read [S2] | Not found in the sources read | Not specified | Gap: travel is tuned in the headset, limited by B1 trigger offset |
| Text size | not read | not read | 14 dp or larger [S4] | Text numbers stay with the T rules; no new number |
| Spacing | Targets must not overlap, no number [S1] | not read | 8 dp [S4] | B1 for 3D; 8 dp only for panel content |
| Feedback | not read | Hover effect (visual) [S5] | Hover states [S4] | Three channels (seen, heard, felt) |

Gaps left on purpose (YAGNI):

- **Hub height in millimetres and travel depth:** no verified source for Quest was found. A guessed number would look
  precise and be wrong. Measure in the headset; B1 gives the trigger offset as the upper bound.
- **visionOS point sizes and spacing:** the sources read give no usable number for a Quest build. Not adopted.
- **Text angle in degrees:** only the cross-check in section 2 is verified; the T rules decide text size.
- **Eye and gaze targeting:** Quest in RAUM uses hands and controllers; gaze rules are not needed.
- **Materials per brand:** brand colours and typeface are out of scope; the brief carries them.

## Sources

Page dates are the dates shown on the pages when read.

- **[S1]** Meta Horizon OS, "Hit targets": developers.meta.com/horizon/design/styles_inputs_hit_targets/ (page last updated 2026-12-07). 48 dp minimum, 60 dp for primary controls, hit slop, adjacent targets must not overlap.
- **[S2]** Meta Horizon OS, "Touch specs": developers.meta.com/horizon/design/touch_specs/ (page last updated 2026-05-07). Hover zone enter 15 cm, exit 20 cm on the normal axis.
- **[S3]** Microsoft Learn, "Button — Mixed Reality": learn.microsoft.com/windows/mixed-reality/design/button (updated 2026-10-26). 3.2 × 3.2 cm button minimum at 45 cm, 1.6 cm / 2° direct touch, 1° at 2 m far targets, opaque backplate, shared backplate, audio cues, voice or ray alternative.
- **[S4]** Android XR, "Scale, sizes, and visual design": developer.android.com/design/ui/xr/guides/visual-design (no page date shown). 56 / 48 / 4 dp, 8 dp spacing, 14 dp text, 41° field of view, 32 dp panel corners, hover states, avoid text on moving objects.
- **[S5]** Apple, visionOS Human Interface Guidelines, "Eyes": developer.apple.com/design/human-interface-guidelines/eyes (no page date shown). Rounder shapes are easier to target by eye. Standard hover effects on controls. Apple WWDC25 session 303 gives the scale effect caution.

Not adopted because it could not be verified from the pages read: a 7 mm hub height attributed to Meta, and 24 / 32 mm
MRTK target sizes (the page read gives 3.2 cm instead).
