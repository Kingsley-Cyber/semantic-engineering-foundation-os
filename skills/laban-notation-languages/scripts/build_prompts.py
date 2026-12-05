#!/usr/bin/env python3
"""Build four render prompts (one movement language each) + the control, from the notation files.
Same preface, same camera/anime/rules footer in every prompt; only the MOVEMENT block changes."""
import re, os, sys
root = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "comparison")
out = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(os.path.dirname(root), "prompts")
os.makedirs(out, exist_ok=True)
PREFACE = "10s anime fight, 24fps, moonlit bamboo courtyard, stone wall at back. A: lean, dark coat, red scarf. B: broad, grey armor. Render spec exactly."
FOOTER = """CAMERA: 0 low side track A fov40; 0.9 low arc orbit 90 round A; 1.2 hold 3 frames kunai/foot impact; 2.6 over B shoulder slow push; 3.05 hold 4 frames slow-mo 0.25 low uppercut; 3.6 wide crane rise with A; 4.3 hold 3 frames profile kick impact; 4.8 rear track up wall, tilt up; 5.9 top-down over wall slow-mo 0.5 tilt with dive; 7.5 hold 5 frames ground wide shockwave; 8.4 dolly-in on crouch fov35 1.6s.
ANIME: impact frames 1.2, 3.05, 4.3, 7.5; smears legs 1-1.4 and 3.7-4.3, body 6.8-7.4; speed lines 0-0.9, 4.8-5.9, 6-7.4; anticipation holds 2.75, 5.85; fx 1.2 spark ring, 3.05 chin shock arc, 4.3 heel flash, 7.5 stone crack dust ring, 8.4-10 embers and moon rim; ink heavy on A, broken in smears, clean on holds.
RULES: ONE kunai, states in order, never duplicated, lost or in two hands; B never stands after 5.0; wall solid, feet contact on wall-run; hold impact poses."""

LMA = """MOVEMENT LANGUAGE: LMA (Laban Movement Analysis: Body / Effort / Shape / Space). No symbols, no coordinates. Times in seconds.
A baseline Effort: Strong Weight, Sudden Time, Direct Space, Free Flow; Flow snaps to Bound at each impact (1.2, 3.05, 4.3, 7.5) then releases. B baseline Effort: Strong (heavy) Weight, Sustained Time, Bound Flow.
0.0-0.9 SPRINT. Body: upper-lower connectivity, contralateral arms and legs, torso 30 deg forward. Effort: Strong Sudden Direct Free. Shape: Advancing. Space: straight sagittal path toward B. B stands 4.5 m ahead facing A, winding up; at 0.5 B releases ONE kunai at A's chest (Effort Strong Sudden Direct Bound).
0.9-2.2 SKY CARTWHEEL, a lateral wheel on the sagittal axis, NOT a flip. Body: weight travels LEFT hand (0.9) -> BOTH hands, fully inverted (1.2) -> RIGHT hand (1.6) -> feet (2.2); legs open wide in the air. Effort: Strong Sudden Direct Free, Bound at 1.2. Shape: Rising into Spreading. Space: high side plane. At 1.2, inverted, A's RIGHT foot strikes the kunai and deflects it straight UP; it spins end over end and rises out of frame.
2.2-3.05 CLOSE AND RISING UPPERCUT. Body: two driving steps, then weight onto both feet, sink, drive from legs through torso into the LEFT fist; torso arches back as the fist rises. Effort: Strong Sudden Direct, Bound at 3.05. Shape: Sinking then Rising. Space: vertical. 3.05 LEFT fist hits B's chin; B's head whips back and BOTH of B's feet leave the ground; A finishes on right toes.
3.6-4.3 AERIAL LEG-CARTWHEEL KICK. Body: airborne, core-distal, body rotates sideways 90 (3.6) -> inverted 180 (4.0) -> 270 (4.3), legs split. Effort: Strong Sudden Direct Free, Bound at 4.3. Shape: Rising, Spreading. 4.3 RIGHT heel hits B's jaw; B is launched back and up, lands and slams into the wall base at 5.0, stunned, and stays down for the rest of the clip.
5.5-5.9 WALL-RUN. Body: two alternating foot contacts ON the wall, torso 60 deg back, then right foot pushes off at the top. Effort: Strong Sudden Direct Free. Shape: Rising, Advancing. Space: vertical plane of the wall; feet touch stone, no jump.
6.6-7.5 DIVE. Body: head-first, head-tail connectivity, spine a straight line; at 6.6 the falling kunai drops into A's RIGHT hand (catch, grip). Effort: Strong Sudden Direct Free, Bound at 7.5. Shape: Sinking. 7.5 RIGHT fist with the kunai pommel strikes the ground beside B; B flinches on the ground.
8.4-10 LAND. Body: deep crouch on both feet, kunai in RIGHT hand reverse grip. Effort: Strong -> Light, Sustained, Bound. Shape: Enclosing then still. Hold to 10."""

LABAN = """MOVEMENT LANGUAGE: LABANOTATION as words. Each line = one measure of a vertical staff: SUPPORT (what bears weight) | LEFT gesture columns | RIGHT gesture columns | bows. Symbols: place / forward / back / left / right / diagonals; levels high / middle / low; a symbol lasts until the next line. Turn signs name the axis; a contact bow joins parts; a double bow is momentary; an accent sign = strong accent. No support symbol = airborne. Staves A and B. Seconds.
0.00 A: SUPPORT steps forward alternating | L leg back-mid, L arm forward-mid, body forward-high (30 lean) | R leg forward-mid, R arm back-mid | path: straight forward to B.
0.00 B: SUPPORT both feet place-mid | R arm back-high (wind-up); contact bow R hand-kunai, retained.
0.50 B: R arm forward-high toward A; bow to kunai ENDS (release, kunai flies at A).
0.90 A: SUPPORT LEFT hand place-low + cartwheel sign (sagittal-axis lateral wheel, to A's left) | L arm overhead, L leg forward-low | R arm forward-mid, R leg back-low.
1.20 A: SUPPORT BOTH hands place-low (inverted) | body side-bent, L leg back-low, L arm overhead | R leg forward-mid, lower leg straight, R arm overhead | DOUBLE BOW R foot-kunai + accent: kunai struck UP, spins, rises away.
1.60 A: SUPPORT RIGHT hand place-low | L leg forward-mid | R arm overhead, R leg forward-low.
2.20 A: SUPPORT steps forward alternating | body forward-high, L leg back-mid | R leg forward-mid.
2.60 B: SUPPORT both feet | both arms forward-high (brace).
2.80 A: SUPPORT both feet place-mid | body forward-mid (45), L arm forward-mid, lower arm folded 90, L leg back-mid.
3.05 A: SUPPORT R toe-pad hook only | body back-high (arch), L arm overhead rising through the front, lower arm unfolding | R arm forward-low | DOUBLE BOW LEFT fist-B chin + accent.
3.05 B: NO SUPPORT (feet leave the floor) | head back-high.
3.60 A: NO SUPPORT + cartwheel sign continuing, legs wide | L leg back-high, L arm forward-mid | R leg forward-high, R arm forward-mid.
4.00 A: NO SUPPORT, inverted | L leg back-high | R leg forward-high, both lower legs straight.
4.30 A: NO SUPPORT, three-quarters round | L leg back-mid | R leg forward-high, lower leg straight | DOUBLE BOW R heel-B jaw + accent.
4.30 B: NO SUPPORT, launched back and up.
5.00 B: SUPPORT pelvis and back place-low (down at the wall base); hold sign to the end.
5.50 A: SUPPORT feet alternating ON THE WALL (support taken by the wall); body back-high (60 lean); L leg back-mid, R leg forward-low; path: straight UP the wall.
5.90 A: SUPPORT R foot on the wall, push-off | R leg back-high.
6.60 A: NO SUPPORT, head-first downward, body a straight line | R arm forward-high, L arm forward-low | contact bow R hand-kunai (catch), retained.
7.50 A: NO SUPPORT, near vertical head-down | R arm overhead-forward, lower arm straight, L arm back-mid | DOUBLE BOW R fist + kunai pommel-floor + accent.
7.50 B: SUPPORT pelvis/back place-low; flinch (small contraction).
8.40 A: SUPPORT both feet place-low (deep crouch), legs folded | body forward-mid, L leg forward-high | R leg forward-mid | bow R hand-kunai retained, reverse grip.
10.0 A: SUPPORT both feet place-low, hold sign. B: down, hold sign."""

def compact_xml(path, drop_patterns, keep_header=None):
    s = open(path, encoding="utf-8").read()
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    for pat in drop_patterns: s = re.sub(pat, "", s, flags=re.S)
    s = re.sub(r">\s+<", "><", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s

# LabanXML prompt: profile documents A and B (the pristine DTD cannot say strike/prop), minus quats, Effort (LMA, not LabanXML), camera/anime (footer).
lxA = compact_xml(os.path.join(root, "labanxml/courtyard_A.labanxml.cpcs-profile.xml"), [r"<\?xml[^>]*\?>", r"<!DOCTYPE[^>]*>", r"<cpcs:keypose[^>]*/>", r"<cpcs:effort[^>]*/>", r"<cpcs:cam[^>]*/>", r"<cpcs:anime[^>]*/>", r"<cpcs:rules>.*?</cpcs:rules>", r' cpcs:exact="[^"]*"', r' cpcs:root_q="[^"]*"', r' cpcs:root_pos="[^"]*"'])
lxB = compact_xml(os.path.join(root, "labanxml/courtyard_B.labanxml.cpcs-profile.xml"), [r"<\?xml[^>]*\?>", r"<!DOCTYPE[^>]*>", r"<cpcs:effort[^>]*/>", r"<cpcs:track[^>]*>.*?</cpcs:track>"])
# make the cartwheel side follow the contact order (left hand first) in every prompt: see README
LABANXML = ("MOVEMENT LANGUAGE: LabanXML (Nakamura & Hachimura 2006 DTD vocabulary; one <laban> document per performer; beat-type 20 = ticks of 0.05 s; ticknum/duration in ticks; <bodypart> sub-groups = divided column). Elements in the cpcs: namespace are extensions for what LabanXML cannot say (strikes, the kunai).\n"
            "PERFORMER A: " + lxA + "\nPERFORMER B: " + lxB)

# MovementXML prompt: native document minus the extension blocks that belong to other languages (quaternion key poses, Effort, axes/legend) and minus presentation (footer). Keep cpcs:prop-state (kunai flight) and cpcs:solid (wall) because no native construct carries them.
mx = compact_xml(os.path.join(root, "movementxml/courtyard.movementxml.xml"), [r"<\?xml[^>]*\?>", r"<cpcs:keypose[^>]*/>", r"<cpcs:intent[^>]*/>", r"<cpcs:axes>.*?</cpcs:axes>", r"<cpcs:legend>.*?</cpcs:legend>", r"<cpcs:fps>.*?</cpcs:fps>", r"<cpcs:rules>.*?</cpcs:rules>", r"<cpcs:track[^>]*>.*?</cpcs:track>", r"<cpcs:presentation>.*?</cpcs:presentation>"])
mx = re.sub(r"<complex>\s*</complex>", "<complex/>", mx)
mx = re.sub(r'(<coordinate [^>]*?) unit="meter"/>', r'\1/>', mx).replace(' path="relative"', '').replace(' action="normal"', '')  # stage keeps its unit (required); coordinates inherit it (thesis 3.8.9)
# prompts follow the CONTACT ORDER for the cartwheel side (left hand down first = leftward); the archival file follows the rotation sign under +X=left (right). See README.
mx = mx.replace('<cartwheel start="0.9" duration="1.3" direction="right">', '<cartwheel start="0.9" duration="1.3" direction="left">').replace('<cartwheel start="3.6" duration="1.9" direction="right">', '<cartwheel start="3.6" duration="1.9" direction="left">')
MOVEMENTXML = ("MOVEMENT LANGUAGE: MovementXML (Hatol 2006; chapter-3 vocabulary). beat-type second, so start/duration are seconds; direction and level in degrees (forward 0, right 90, back 180, left -90; high 90, mid 0, low -90); coordinate frame origin at centre floor, +x front, +y stage right, +z up, metres. Elements in the cpcs: namespace are extensions for what MovementXML cannot say (kunai flight, wall solidity).\n" + mx)

def write(name, block):
    text = PREFACE + "\n" + block + "\n" + FOOTER + "\n"
    open(os.path.join(out, name), "w", encoding="utf-8").write(text)
    return len(text)
sizes = {}
sizes["P1_LMA.txt"] = write("P1_LMA.txt", LMA)
sizes["P2_Labanotation.txt"] = write("P2_Labanotation.txt", LABAN)
sizes["P3_LabanXML.txt"] = write("P3_LabanXML.txt", LABANXML)
sizes["P4_MovementXML.txt"] = write("P4_MovementXML.txt", MOVEMENTXML)
# --- lean variants (Tier 2 of the layered-motion-spec: intent + root + contacts, NO per-joint poses). Same language, less content; for platforms with tight limits.
def strip_gesture_moves(x):
    def clean(m):
        g = m.group(0)
        keep = re.findall(r"<(?:touch|carry|contract)\b.*?</(?:touch|carry|contract)>", g, flags=re.S)
        return "<gesture>" + "".join(keep) + "</gesture>"
    return re.sub(r"<gesture>.*?</gesture>", clean, x, flags=re.S)
mx_lean = strip_gesture_moves(mx)
sizes["P4b_MovementXML_lean_tier2.txt"] = write("P4b_MovementXML_lean_tier2.txt", MOVEMENTXML.split("\n",1)[0].replace("chapter-3 vocabulary", "chapter-3 vocabulary; LEAN: support, contacts, strikes, prop and root location only, no per-joint gestures") + "\n" + mx_lean)
lx_lean_A = re.sub(r"<left>.*?</left>", "", lxA, flags=re.S); lx_lean_A = re.sub(r"<right>.*?</right>", "", lx_lean_A, flags=re.S)
lx_lean_B = re.sub(r"<right>.*?</right>", "", lxB, flags=re.S)
sizes["P3b_LabanXML_lean_tier2.txt"] = write("P3b_LabanXML_lean_tier2.txt", LABANXML.split("\n",1)[0].replace("Elements in the cpcs:", "LEAN: support column, path, strikes and the kunai only, no gesture columns. Elements in the cpcs:") + "\nPERFORMER A: " + lx_lean_A + "\nPERFORMER B: " + lx_lean_B)
ctrl = open(os.path.join(root, "shared/courtyard_spec_verbatim.txt"), encoding="utf-8").read()
open(os.path.join(out, "P0_control_layered_JSON.txt"), "w").write(ctrl); sizes["P0_control_layered_JSON.txt"] = len(ctrl)
for k, v in sizes.items(): print(f"{k:32s} {v:6d} chars")
# which side does each prompt give the cartwheel?
for k in sizes:
    t = open(os.path.join(out, k)).read()
    print(k, "cartwheel side words:", sorted(set(re.findall(r'direction="(left|right)"', t)) | set(re.findall(r"to A's (left|right)", t))))
