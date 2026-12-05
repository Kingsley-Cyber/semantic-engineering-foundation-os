# Lookup: quaternion key pose → direction / level / fold reading

Source of the labels: the layered-motion-spec cookbook (`references/quaternion-cookbook.md` in that skill). These are the author's own names for each quaternion; the degree values are read from those names, not computed, because the spec declares no bone axis. Quats are `[w,x,y,z]`, local to parent for joints, world for the root. Exact quaternions always ride along in `cpcs:keypose`; this table only decides the *native* words.

## Upper leg / upper arm swings (MovementXML `move` with direction + level; LabanXML 9×3 word)

| quat | label | MovementXML direction° | MovementXML level° | LabanXML word |
|---|---|---|---|---|
| `[0.71,-0.71,0,0]` | back 90 | 180 | 0 | back / middle |
| `[0.87,0.5,0,0]` | forward 60 | 0 | -30 | forward / middle |
| `[0.87,-0.5,0,0]` | back 60 | 180 | -30 | back / middle |
| `[0.92,0.38,0,0]` | forward 45 | 0 | -45 | forward / low |
| `[0.92,-0.38,0,0]` | back 45 | 180 | -45 | back / low |
| `[0.97,0.26,0,0]` | forward 30 | 0 | -60 | forward / low |
| `[0.97,-0.26,0,0]` | back 30 | 180 | -60 | back / low |
| `[0.71,0.71,0,0]` | forward 90 | 0 | 0 | forward / middle |
| `[0.5,-0.87,0,0]` | back 120 | 180 | 30 | back / middle |
| `[0.5,0.87,0,0]` | forward 120 | 0 | 30 | forward / middle |
| `[0.38,0.92,0,0]` | forward 135 | 0 | 45 | forward / high |
| `[0.09,1,0,0]` | overhead 170 (via front) | 0 | 80 | forward / high |
| `[0.09,-1,0,0]` | overhead 170 (driven up through the front) | 0 | 80 | forward / high |
| `[1,0,0,0]` | rest / straight | — (return-to-normal) | — | place / middle |

Level rule: a limb hanging straight down is −90; a swing of θ° from hanging gives level θ−90 (forward 60 → −30; forward 90 → 0; forward 120 → +30; overhead 170 → +80). Direction 0 = swing toward the front, 180 = toward the back.

## Spine (trunk) tilts (`move` on `body`)

| quat | label | direction° | level° |
|---|---|---|---|
| `[0.97,0.26,0,0]` | pitched 30 forward | 0 | 60 |
| `[0.97,-0.26,0,0]` | arched 30 back | 180 | 60 |
| `[0.92,0.38,0,0]` | pitched 45 forward | 0 | 45 |
| `[0.92,-0.38,0,0]` | arched 45 back | 180 | 45 |
| `[0.97,0,0,0.26]` | side-bent 30 (toward the performer's right/left per handedness under the +X=left/right decision) | ±90 per handedness | 60 |
| `[1,0,0,0]` | upright | — | 90 |

Level rule for the trunk: a tilt of t° from vertical gives level 90−t (30° pitch → 60). Side-bend direction depends on the frame handedness decision (see `workflow-5w1h.md`).

## Forearm / lower leg bends (`fold`/`unfold` with `degree`)

| quat | label | fold degree (−7..7, = round(7·bend/180)) |
|---|---|---|
| `[0.71,-0.71,0,0]` | bent 90 | 4 |
| `[0.92,-0.38,0,0]` | bent 45 | 2 |
| `[1,0,0,0]` | straight | unfold 7 (straight) |
| `[0.5,-0.87,0,0]` | bent 120 | 5 |

Ordinal, not angular: the exact bend survives only in the `cpcs:` extension. Log every such quantisation (see `example-quantization-log.md`).

## Root (world) rotations → whole-body reading

| quat | reading |
|---|---|
| `[1,0,0,0]` | upright, facing +Z |
| `[0.97,0.26,0,0]` | upright, 30 forward lean |
| `[0.97,-0.26,0,0]` | upright, 30 back arch |
| `[0.71,0,0,0.71]` | cartwheel quarter: 90 about Z, body sideways (head toward the performer's left or right per handedness) |
| `[0,0,0,1]` | cartwheel half: inverted (180 about Z) |
| `[0.71,0,0,-0.71]` | cartwheel three-quarter: 270 about Z |
| `[0.87,-0.5,0,0]` | 60 back lean (wall-run) |
| `[0.71,-0.71,0,0]` | horizontal, back to floor (wall push-off) |
| `[0.5,0.87,0,0]` | head-first dive, 120 forward pitch |
| `[0.38,0.92,0,0]` | head-first dive, 135 forward pitch |

Facing + up/down go to MovementXML `set-orientation` (side + target direction/level); the cartwheel phases go to `cartwheel` + hand supports; roll about the facing axis has no native carrier.

## Handedness switch (gen.py argument 3: `left` | `right`)

| decision | MovementXML y_m | +90° about Z tips the head toward | cartwheel `direction` | spine `[0.97,0,0,0.26]` |
|---|---|---|---|---|
| +X = performer's left (right-handed frame; owner decision 2026-10-06) | −x_spec | performer's right | right (CONFLICTS with left-hand-first contacts) | right (90) |
| +X = performer's right (Unity-style) | +x_spec | performer's left | left (matches contacts) | left (−90) |

Render prompts always follow the *contact order* (left hand down first = leftward), because that is what a viewer scores; archival XML follows the rotation sign under the chosen frame. State which you did.
