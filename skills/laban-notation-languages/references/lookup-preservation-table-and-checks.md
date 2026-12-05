# Lookup: preservation / loss codes, the 30 spec fields, the 8 required checks, and the withheld-field dossiers

Copied from the 2026-10-06 courtyard check (`~/Downloads/untitled folder/LABAN/notation_comparison/README.md`). Line citations are `sources_text/<file>.txt:line` in that folder (pdftotext layers of the four PDFs) plus printed pages. Use the same row set and codes for any new choreography so results stay comparable.

## Cell codes

**N** native documented syntax · **I** disclosed interpretation of native syntax (meaning kept, mapping stated) · **X** namespaced CPCS extension (meaning kept, syntax not native) · **W** weakened (meaning quantised or partial, loss stated) · **L** lost in that representation · **–** outside the notation's own domain.

## Field-by-field preservation / loss

Columns: LMA (the spec's Effort layer) · Labanotation (word score, `labanotation/`) · LabanXML annex DTD (`labanxml/courtyard_*.labanxml.xml`; the CPCS profile files add X where noted) · MovementXML prose vocabulary (`movementxml/courtyard.movementxml.xml`).

| # | Spec field | LMA | Labanotation | LabanXML (annex DTD) | MovementXML (prose) |
|---|---|---|---|---|---|
| 1 | `fps` 24 | – | L: no frame concept | L: no unit at all; X in profile `cpcs:fps` | L natively (0 hits for fps); X `cpcs:fps` in `complex` |
| 2 | `dur` 10 s, key times in seconds | – | I: Labanotation time = measures and beats, not seconds | I: `beat`/`beat-type` are musical (`ncd09047.txt:93-94`); tick = 0.05 s declared in a comment; `ticknum`/`duration` carry it (`ncd09047.txt:190-206`) | N: `beat-type="second"` is a listed beat type (`etd2344.txt:916-918`, p. 18); `start`/`duration` in beats (`etd2344.txt:1072-1078`, p. 22) |
| 3 | units (spec never declares them) | – | – | L: no unit vocabulary | N but ADDED: `stage unit`, `coordinate unit`, `distance unit` (`etd2344.txt:735, 1440, 1455`). Metres is an assumption the spec did not state; see section 6 |
| 4 | axes/frame (`ax` line) | – | I: Labanotation directions are body-relative (standard cross of axes) | I: body-relative symbol grid only (Fig. 2) | I: `set-cross-of-axes standard` (`etd2344.txt:1744-1774`, p. 39–40) + the thesis's stage frame (`etd2344.txt:1449-1462`, p. 32): mapped x_m=z_spec, y_m=−x_spec, z_m=y_spec under the owner's decision +X = performer's left (section 6, item 1). Exact `ax` text in `cpcs:axes` |
| 5 | action chain (A, B) | N: it is the LMA line | I: the chain is what the score encodes beat by beat | I: encoded as symbols; no free-text slot → X `cpcs:effort chain` in profile | I: encoded as movements; X `cpcs:intent chain` keeps the words |
| 6 | Effort (weight/time/space/flow; bound at impacts) | N: spec vocabulary | L: Effort is a separate Laban system; none of the PDFs contains it; nearest native is accent 1–3 at the strikes (`etd2344.txt:1420-1424`) | L natively (grep effort/dynamic/speed = 0 in `ncd09047`, `kaken`); X `cpcs:effort` in profile | L natively (1 non-technical hit, `etd2344.txt:2074`); I: `accent 3` on each strike carries "bound at impacts" only; X `cpcs:intent effort` |
| 7 | root position per key (world) | – | W: floor plan only (location/path), no 3-D point | W: `path` direction only (`ncd09047.txt:185`); X profile `cpcs:root_pos` | N: `set-location` + `coordinate x y z unit` (`etd2344.txt:1449-1462`, Fig. 3.4, Fig. 3.25) — all 16 keys emitted |
| 8 | root rotation per key (facing + inversion) | – | I: front signs for facing; inversion read from hand support + cartwheel sign | W: `turn type` CDATA undocumented; cartwheel word is interpretation; X `cpcs:root_q` | I: `set-orientation side/target` with `level` for 3-D (`etd2344.txt:1830-1860`, p. 42; 5.4.9 p. 53) — carries facing + up/down, 2 of 3 DoF |
| 9 | root rotation: roll about the facing axis | – | L | L; X profile | L natively (direction+level = 2 DoF); X `cpcs:keypose root_q` |
| 10 | joint local quats: swing (limb direction) | – | W: 9 directions × 3 levels | W: same 9×3 grid, enumerated in no DTD text; quantisation logged per key in `shared/quantization_log.md` (52 rows); X profile `cpcs:exact` keeps the degrees and the quaternion | I: `direction` float degrees + `level` float degrees (`etd2344.txt:1348-1360`, Tables 3.3–3.4, p. 29–30); values read from the cookbook labels, not computed from the quaternion (section 6) |
| 11 | joint local quats: twist | – | L | L; X profile | L natively (a body-part `turn` exists, `etd2344.txt:1140-1146`, but the spec's quats never carry twist, so nothing to map); X `cpcs:keypose` |
| 12 | joint bends (forearm, lower leg) | – | I: contraction/folding signs | W: `contraction` is undocumented CDATA (`ncd09047.txt:175, 226`); degree written in | I: `fold`/`unfold` with `degree` −7..7 (`etd2344.txt:1260-1267, 1378-1386`); ordinal not angular; exact angle in `cpcs:keypose` |
| 13 | contacts: support (which part bears weight) | – | N: the support column is exactly this (`etd2344.txt:1004-1009`) | N: `support side` + `bodypart` (`ncd09047.txt:86-87, 103-105, 187-191`) | N: support-channel `move` naming `hand`/`foot`, every movement names its part (`etd2344.txt:2109-2119`, 5.4.1 p. 50) |
| 14 | contacts: airborne | – | N: absent support = jump (`etd2344.txt:1016-1017`) | N: measure without `<support>` (DTD `support?`) | N: `lift` (`etd2344.txt:1220-1224`, Figs. 3.11–3.12) |
| 15 | contacts: strikes (`limb>target`) | I: "bound at impacts" is the Effort reading of a strike | I: double contact bow + accent 3; Labanotation has no strike sign | L: `relationship` needs `others`, undeclared in the annex (xmllint: no declaration) and no accent symbol → comment only; X profile `relationship cpcs:kind="strike"` | I: `touch duration="0"` (transient double bow, `etd2344.txt:1489-1492`) + `accent 3` (`etd2344.txt:1420-1424`); target as `head performer="B"` (`etd2344.txt:1585-1588`) or `stage-prop`/`floor` |
| 16 | contacts: wall support (`f:alt_on_wall`, push-off) | – | I: support taken from an object; Labanotation marks support on objects with the carry/support bow | I: `bodypart` text "foot on wall"; no object construct | I: `carry` with `parts=stage-prop wall`, `other-parts=foot` (`etd2344.txt:1532-1535`, Fig. 3.20 bench→knee) + `distance 1.1 m` with `high` |
| 17 | prop identity, single instance | – | – (props are not notated in the PDFs' Labanotation account) | L: no object concept in the DTD | N: `define-stage-prop name="kunai"`, unique names (`etd2344.txt:822-830`, p. 15) |
| 18 | prop state names and order | – | L | L; X profile `cpcs:prop` | X `cpcs:prop-state` inside `define-stage-prop` (the thesis never moves a prop) |
| 19 | prop position / velocity pre–post / spin | – | L | L; X profile | L natively (velocity 0 hits; one coordinate at `initial-location` only, `etd2344.txt:832-834`); X `cpcs:prop-state` |
| 20 | prop handling: release, catch, reverse grip | – | I: contact bow begins/ends; grip orientation not notated | L in annex; X profile | N: `carry action="surround"` for grasp (`etd2344.txt:1472-1480`), ended by the next relationship; `cpcs:grip` for orientation |
| 21 | opponent track (B) and "never stands after 5" | I: B's Effort line | I: B's support column; seated/lying support is retained (`etd2344.txt:1017-1020`) | N: separate B document (no performer construct in the DTD) with support on pelvis/back from 5 s | N: B staff; `move` to `pelvis`+`body` support + `hold type="body"` (`etd2344.txt:1195-1210`) |
| 22 | camera per beat | – | – | L; X profile `cpcs:cam` | L natively (camera 0 hits); X `cpcs:presentation/cpcs:cam` |
| 23 | anime stylisation incl. impact holds | – | – (a Labanotation hold sign is a body retention, not a camera freeze: `etd2344.txt:1195-1210`; must not be conflated) | L; X profile `cpcs:anime` | X `cpcs:anime`; `hold` deliberately not used for this |
| 24 | rules: slerp joints, root exact | – | I: Labanotation already means "arrive at the symbol by its end" (`16.txt:200-206`, key-frame reading) | L; X profile `cpcs:rules` | I: timed-element semantics are key-frame-like; X `cpcs:rules` verbatim |
| 25 | rules: ONE kunai, never dup/lost | – | – | L; X profile | I: uniqueness native (`etd2344.txt:826-827`); never-lost not expressible; X `cpcs:rules` |
| 26 | rules: wall solid, feet contact on wall-run | – | – | L; X profile | I: `carry` by the wall implies support; solidity itself is X `cpcs:solid` |
| 27 | rules: hold impact poses | – | I: hold sign at each strike would retain the pose (`etd2344.txt:1195-1200`) — not emitted because the spec's "hold" is a camera/anime hold | L | I: not emitted as `hold` for the same reason; X `cpcs:anime holds` |
| 28 | world geometry (wall plane z=6, floor) | – | L | L | I: wall as `define-stage-prop prop-type="wall"` at a `coordinate` (prop-type is free text, `etd2344.txt:829-830`); `floor` is predefined (`etd2344.txt:755, 777-783`); plane extent X `cpcs:solid` |
| 29 | two performers in one score | – | N: two staves | L: one `laban` root, no performer element → two documents | N: `performers/define-performer` + one `staff` each (`etd2344.txt:795-810`, Fig. 3.4) |
| 30 | beat / phase labels | – | I: measure numbers | I: `measure num` per key interval | I: `measure number` (prose `etd2344.txt:912`); labels kept in `cpcs:keypose beat` |

Nothing in rows 1–30 was dropped silently: every W and L is either carried by an X in the same column's profile/extension file or stated as lost in that column.


## Required movement constraints × representation

Output of `checks.py` (re-run with `./validate_all.sh`):

| Required constraint | LMA | Labanotation (word score) | LabanXML (annex DTD) | LabanXML (CPCS profile) | MovementXML (prose vocabulary) |
|---|---|---|---|---|---|
| 1 kunai thrown by B, deflected up by A's foot at 1.2 s, one kunai only | – | I | L | X | N |
| 2 sky cartwheel is a lateral cartwheel, not a front flip | – | I | I | I | N |
| 3 uppercut is left-handed; B's feet leave the ground | – | I | L (strike) / N (B airborne) | X (strike) / N (B airborne) | N |
| 4 aerial leg-cartwheel kick rotates (keys: 90/180/270 about Z) before the 4.3 s heel contact | – | I | I | X | I |
| 5 A runs up the wall with foot contact (not a jump) | – | I | I | I | I |
| 6 kunai returns and is caught at 6.6 s, used at 7.5 s | – | I | L | X | N |
| 7 impact holds at 1.2 / 3.05 / 4.3 / 7.5 s | – | – | L | X | X |
| 8 B never stands after 5.0 s | – | I | N | N | N |

Observation on check 4: the spec's keys put the root at 270° about Z at the moment of the 4.3 s heel contact (upright at 3.05, 90° at 3.6, 180° at 4.0, 270° at 4.3) and complete the rotation by 5.5. The check's wording says "one full vertical rotation before contact". The renderings follow the keys, which are the spec's data; the wording mismatch is flagged, not resolved.

Observation on check 2 under +X = performer's left: the root quaternion `[0.71,0,0,0.71]` (+90° about Z) moves the head toward −X, which is now the performer's right, so the rotation data give a **rightward** cartwheel and both `cartwheel` elements carry `direction="right"`. The contact tokens (`h:L` at 0.9 s, `h:both`, `h:R` at 1.6 s) put the left hand down first, which is the hand order of a **leftward** cartwheel. Check 2 itself (lateral, not a flip) holds either way. The two layers of the spec disagree under this frame; the files follow the rotation for the direction attribute and the contacts for the support moves, and the disagreement is recorded here and in the file comments rather than resolved.


## Withheld-field dossiers

For each field a previous agent would plausibly have withheld as unsupported: where the source speaks, what stays uncertain, and the route per representation.

**Effort (Weight/Time/Space/Flow).** Source: no PDF mentions Effort; MovementXML's descriptors section calls descriptors the measurements or dynamics of a movement (`etd2344.txt:1343`, p. 29) and the only dynamic one is accent, 1–3 (`etd2344.txt:1420-1424`). LabanXML papers: zero hits. Uncertainty: none; the absence is clear. Route: LMA column native (it is the LMA layer); Labanotation/LabanXML/MovementXML: extension (`cpcs:effort`, `cpcs:intent`), with `accent 3` as the one native echo at strikes. Withholding Effort from the native columns is correct; withholding it from the deliverable is not.

**Quaternion key poses.** Source: the thesis frames itself against key-framed quaternion data as playback-only (`etd2344.txt:365-371`, p. 1) and offers direction/level in degrees instead (`etd2344.txt:642`, p. 10; Tables 3.3–3.4). Uncertainty: the spec's local quats declare no bone axis or handedness, so a mathematical quat→direction/level conversion needs an assumption; the cookbook's labels were used as the author's intended reading instead (section 6). Route: MovementXML interpretation (degrees) + extension (`cpcs:keypose` keeps the exact numbers); LabanXML weakened to the 9×3 grid, exact values only in the profile; Labanotation weakened the same way.

**Velocity, pre/post impact, spin.** Source: velocity 0 hits in all PDFs; the LabanEditor paper only has speed as a tempo-like header in LND (`16.txt`, Fig. 4 `#speed 120`) and a joint-speed profile option Normal/Vivid/Smooth (`16.txt:244-245`, p. 238), which is a renderer setting, not notation. Uncertainty: none. Route: extension only (`cpcs:prop-state`, `cpcs:track`).

**Prop trajectory / state machine.** Source: props exist as named stage objects with an initial location and a type (`etd2344.txt:822-830`); relationships can target them (`carry` Fig. 3.20; `address` Fig. 3.23–3.24). The thesis never moves a prop. Uncertainty: whether a `move` with `parts=stage-prop` would be legal; the prose restricts `parts` to body areas (`etd2344.txt:1087-1095`), so it was not used. Route: identity and contacts native (checks 1 and 6 land on native `touch`/`carry`); the flight states extension.

**Strikes.** Source: contact bow and the transient double bow (`etd2344.txt:1489-1492`), accent as sudden momentary energy (`etd2344.txt:1420-1424`), hooks as foot-to-floor contact (`etd2344.txt:1528-1530`). Uncertainty: Labanotation's own striking convention (contact bow with accent) is not spelled out in these PDFs; the reading touch(0)+accent 3 is an interpretation and is labelled as one in every emitted element. LabanXML: the annex's `relationship` cannot be instantiated against the pristine DTD because `others` is undeclared (`ncd09047.txt:184`, measured in `labanxml/validation.log`), and the published example's `type="grasp"` attribute is not in the DTD either; so strikes are lost in pristine LabanXML and carried in the profile.

**Wall / world geometry.** Source: wall 0 hits; floor is a predefined stage object (`etd2344.txt:755, 777-783`); stage has width/depth/height (`etd2344.txt:725-740`); `coordinate` places any stage part (`etd2344.txt:1449-1462`). Uncertainty: `prop-type` is free text, so "wall" is admissible but undocumented as a value. Route: MovementXML interpretation (wall as a stage prop at a coordinate, feet carried by it); solidity extension; LabanXML lost (no object concept).

**Camera, anime stylisation, impact holds.** Source: camera 0 hits everywhere; `hold` in both Labanotation and MovementXML is a *body* retention (`etd2344.txt:1195-1210`). Uncertainty: none. Route: extension only; the native `hold` is deliberately not used for impact frames so that a notation reader is not told the body freezes.

**Rules block.** Source: nothing in any PDF carries clip-wide invariants; the nearest native facts are unique prop names (`etd2344.txt:826-827`) and retention semantics (`etd2344.txt:1017-1020`). Route: extension verbatim, plus the native fragments noted in rows 24–27.

**Absolute time / fps.** Source: MovementXML lists second as a beat type (`etd2344.txt:916`); LabanXML follows MusicXML's musical time (`ncd09047.txt:67-68, 93-94`). Uncertainty: LabanXML has no unit, so tick = 0.05 s is a declared convention, not native. Route: MovementXML native; LabanXML interpretation; fps extension everywhere.

**Two performers.** Source: MovementXML `define-performer`/`staff` (`etd2344.txt:795-810`); the LabanXML DTD has one root and no performer element (`ncd09047.txt:177-179`). Route: MovementXML native; LabanXML two documents (the inter-performer strike then has no native carrier, see Strikes).

