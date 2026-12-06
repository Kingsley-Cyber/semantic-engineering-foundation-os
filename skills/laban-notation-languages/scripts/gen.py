#!/usr/bin/env python3
"""Render the courtyard choreography (layered-motion-spec example, 3,984 chars) into
Labanotation word-score, LabanXML (pristine-DTD + cpcs-extended) and MovementXML,
from ONE mapping table, so every preservation/loss decision is checkable."""
import json, re, sys, os, html
SRC = sys.argv[1]      # example-courtyard-10s.txt (layered-motion-spec skill asset)
OUT = sys.argv[2]      # output root
os.makedirs(OUT, exist_ok=True)
raw = open(SRC).read()
preface, body = raw.split("\n", 1)
spec = json.loads(body)
NS = "urn:cpcs:layered-motion-spec:1"
# Frame handedness (owner decision 2026-10-06): which side of the performer +X points to when A faces +Z with Y up.
# "left" = right-handed frame (X = Y x Z). "right" = Unity-style left-handed frame.
XPLUS = sys.argv[3] if len(sys.argv) > 3 else "left"
LAT = -1 if XPLUS == "left" else 1          # MovementXML +y is stage right; y_m = LAT * x_spec
CART_DIR = "right" if XPLUS == "left" else "left"   # +90 deg about Z moves the head toward -X
SB_DIR, SB_WORD = (90, "right") if XPLUS == "left" else (-90, "left")  # +30 deg about Z tilts the spine toward -X
CART_NOTE = ("CONFLICT: the contact order (left hand down first) implies a LEFT cartwheel; the rotation sign under +X=left implies RIGHT. "
             "direction follows the rotation data; support moves follow the contacts; flagged in README section 6." if CART_DIR == "right"
             else "consistent with the contact order (left hand down first).")
def fy(x): return 0 if x == 0 else round(LAT * x, 3)

# ---------- quaternion -> Labanotation reading (DISCLOSED INTERPRETATION) ----------
# Labels come from references/quaternion-cookbook.md (the spec author's own glossary).
# dir = MovementXML direction degrees (Table 3.3: forward 0, right 90, back 180, left -90),
# lvl = MovementXML level degrees (Table 3.4: high 90, mid 0, low -90). For a limb hanging
# straight down the level is -90; "forward 60 deg" = 60 deg of swing from hanging = level -30.
# kind: 'swing' -> gesture move with direction+level; 'fold' -> fold/unfold with degree.
JOINT = {
 # upper leg / upper arm swings  (quat key -> label, dir, lvl)
 "[0.71,-0.71,0,0]": ("back 90", 180, 0, "swing"),
 "[0.87,0.5,0,0]":   ("forward 60", 0, -30, "swing"),
 "[0.87,-0.5,0,0]":  ("back 60", 180, -30, "swing"),
 "[0.92,0.38,0,0]":  ("forward 45", 0, -45, "swing"),
 "[0.92,-0.38,0,0]": ("back 45", 180, -45, "swing"),
 "[0.97,0.26,0,0]":  ("forward 30", 0, -60, "swing"),
 "[0.97,-0.26,0,0]": ("back 30", 180, -60, "swing"),
 "[0.71,0.71,0,0]":  ("forward 90", 0, 0, "swing"),
 "[0.5,-0.87,0,0]":  ("back 120", 180, 30, "swing"),
 "[0.5,0.87,0,0]":   ("forward 120", 0, 30, "swing"),
 "[0.38,0.92,0,0]":  ("forward 135", 0, 45, "swing"),
 "[0.09,1,0,0]":     ("overhead 170 (via front)", 0, 80, "swing"),
 "[0.09,-1,0,0]":    ("overhead 170 (driven up through the front)", 0, 80, "swing"),
 "[1,0,0,0]":        ("rest / straight", None, None, "rest"),
}
SPINE = {  # spine (trunk) tilts: body part 'body'; tilt t deg from vertical -> level 90-t
 "[0.97,0.26,0,0]":  ("pitched 30 forward", 0, 60),
 "[0.97,-0.26,0,0]": ("arched 30 back", 180, 60),
 "[0.92,0.38,0,0]":  ("pitched 45 forward", 0, 45),
 "[0.92,-0.38,0,0]": ("arched 45 back", 180, 45),
 "[0.97,0,0,0.26]":  (f"side-bent 30 (toward the performer's {SB_WORD} under the +X={XPLUS} decision)", SB_DIR, 60),
 "[1,0,0,0]":        ("upright", None, 90),
}
FOREARM = {  # fold degree: round(7*bend/180); exact angle kept in cpcs extension
 "[0.71,-0.71,0,0]": ("bent 90", 4), "[0.92,-0.38,0,0]": ("bent 45", 2), "[1,0,0,0]": ("straight", 0),
 "[0.5,-0.87,0,0]": ("bent 120", 5),
}
ROOT = {  # world root rotation -> whole-body reading
 "[1,0,0,0]": "upright, facing +Z",
 "[0.97,0.26,0,0]": "upright, 30 forward lean",
 "[0.97,-0.26,0,0]": "upright, 30 back arch",
 "[0.71,0,0,0.71]": f"cartwheel quarter: 90 about Z, body sideways (head toward the performer's {CART_DIR})",
 "[0,0,0,1]": "cartwheel half: inverted (180 about Z)",
 "[0.71,0,0,-0.71]": "cartwheel three-quarter: 270 about Z",
 "[0.87,-0.5,0,0]": "60 back lean (wall-run)",
 "[0.71,-0.71,0,0]": "horizontal, back to floor (wall push-off)",
 "[0.5,0.87,0,0]": "head-first dive, 120 forward pitch",
 "[0.38,0.92,0,0]": "head-first dive, 135 forward pitch",
}
LEGEND = {"Sp":"body","LUL":("upper-leg","left"),"RUL":("upper-leg","right"),"LL":("lower-leg","left"),"RL":("lower-leg","right"),
          "LA":("upper-arm","left"),"RA":("upper-arm","right"),"LFA":("lower-arm","left"),"RFA":("lower-arm","right")}
def q(v): return "[" + ",".join(str(x) for x in v) + "]"
def deg2lxml(d):
    """MovementXML degrees -> LabanXML coarse direction word (9-way) : QUANTIZATION = LOSS, logged."""
    if d is None: return "place"
    table = {0:"forward",45:"right-forward",90:"right",135:"right-back",180:"back",-45:"left-forward",-90:"left",-135:"left-back"}
    nearest = min(table, key=lambda k: abs(((d-k+180)%360)-180))
    return table[nearest]
def lvl2lxml(l):
    if l is None: return "middle"
    return "high" if l > 30 else "low" if l < -30 else "middle"

keys = spec["A"]
events = []   # (t, who, kind, text) for the word score
loss_log = [] # quantization / interpretation records
# ---------------- MovementXML ----------------
def esc(s): return html.escape(str(s), quote=True)
mx = []
w = mx.append
w('<?xml version="1.0" encoding="UTF-8"?>')
w(f'<!-- MovementXML rendering of the layered-motion-spec courtyard example. Vocabulary follows Hatol (2006) chapter 3 prose and figures;')
w(f'     the printed Appendix A schema rejects the thesis\'s own figures, so schema validity is NOT claimed (see validation.log).')
w(f'     Everything in the cpcs: namespace is a CPCS extension, never native MovementXML. -->')
w(f'<score xmlns:cpcs="{NS}" title="Courtyard fight, 10 s (layered-motion-spec example)" date-created="2026-10-06">')
w(' <authors><author last-name="King" given-names="Kingsley"/></authors>')
w(' <categories><category name="anime fight" type="fight choreography"/></categories>')
w(' <defined-movements/>')
w(' <!-- stage: thesis 3.2, coordinate frame 3.8.9: origin centre of floor, +x front, +y stage right, +z up. -->')
w(f' <!-- Spec frame (Y up, A faces +Z, +X = performer {XPLUS}; owner decision 2026-10-06) maps x_m = z_spec, y_m = {"-" if LAT < 0 else ""}x_spec, z_m = y_spec. -->')
w(' <stage width="12" depth="12" height="8" unit="meter"/>')
w(' <staffs>')
# ---- staff A
w('  <staff name="A">')
w('   <!-- base-measure: starting pose/location/orientation (thesis 3.4.3). -->')
w('   <base-measure number="0" beats="1" beat-type="second" beat-duration="1" meter="60">')
w('    <support><move start="0" duration="0"><parts><foot side="both"/></parts><description><place/><level>0</level></description></move></support>')
w('    <gesture/>')
w('    <location><set-location start="0"><stage-part><coordinate x="0" y="0" z="0" unit="meter"/></stage-part></set-location>')
w('              <set-orientation start="0"><side><forward/></side><target><direction>0</direction></target></set-orientation></location>')
w('    <state><set-cross-of-axes start="0">standard</set-cross-of-axes><set-focal-point start="0"><performer name="B"/></set-focal-point></state>')
w('    <complex/>')
w('   </base-measure>')
w('   <!-- one measure of 10 beats, beat-type second (thesis 3.4.2 names "second" as a beat type), so start/duration are seconds. -->')
w('   <measure number="1" beats="10" beat-type="second" beat-duration="1" meter="60">')
# support channel for A, derived from contacts
sup = []
def kdur(i):
    return round((keys[i+1][0] if i+1 < len(keys) else spec["dur"]) - keys[i][0], 2)
sup.append('    <!-- sprint 0-0.9: alternating steps; the spec ("f:alt") does not fix which foot leads, so side="any" (thesis 3.10.1). -->')
sup.append('    <move start="0" duration="0.45" path="relative"><parts><foot side="any"/></parts><description><forward/><level>0</level></description></move>')
sup.append('    <move start="0.45" duration="0.45" path="relative"><parts><foot side="any"/></parts><description><forward/><level>0</level></description></move>')
sup.append('    <!-- sky cartwheel 0.9-2.2: a cartwheel is a rotation on the sagittal axis (thesis 3.7.2, p.25); whole body = body-part-range head..toe (Fig 3.21).')
sup.append(f'         Direction "{CART_DIR}" follows the root rotation sign under +X={XPLUS}. {CART_NOTE} Check 2 = cartwheel element, NOT somersault. -->')
sup.append(f'    <cartwheel start="0.9" duration="1.3" direction="{CART_DIR}"><parts><body-part-range><from-part><head/></from-part><to-part><toe side="both"/></to-part></body-part-range></parts>')
sup.append('      <description><direction>360</direction></description></cartwheel>')
sup.append('    <!-- hand supports in sequence (weight on hands = support channel, thesis 3.5.1 + 5.4.1: every movement names its body part) -->')
sup.append('    <move start="0.9" duration="0.3"><parts><hand side="left"/></parts><description><place/><level>-90</level></description></move>')
sup.append('    <move start="1.2" duration="0.4"><parts><hand side="both"/></parts><description><place/><level>-90</level></description></move>')
sup.append('    <move start="1.6" duration="0.6"><parts><hand side="right"/></parts><description><place/><level>-90</level></description></move>')
sup.append('    <move start="2.2" duration="0.6"><parts><foot side="any"/></parts><description><forward/></description></move>')
sup.append('    <move start="2.8" duration="0.25"><parts><foot side="both"/></parts><description><place/></description></move>')
sup.append('    <!-- 3.05 uppercut: right toes only -->')
sup.append('    <move start="3.05" duration="0.55"><parts><foot side="right" part="toe-pad"/></parts><description><place/><level>0</level></description></move>')
sup.append('    <!-- 3.6-4.3 aerial leg-cartwheel kick: lift + cartwheel (aerial turn pattern, thesis 3.7.5 / Fig 3.12). Keys give 90/180/270 about Z at 3.6/4.0/4.3. -->')
sup.append('    <lift start="3.6" duration="1.9"><parts><foot side="both"/></parts><description/></lift>')
sup.append(f'    <cartwheel start="3.6" duration="1.9" direction="{CART_DIR}"><parts><body-part-range><from-part><head/></from-part><to-part><toe side="both"/></to-part></body-part-range></parts>')
sup.append('      <description><direction>360</direction></description></cartwheel>')
sup.append('    <!-- 5.5-5.9 wall-run: feet supported by the wall. Native route = carry (thesis 3.9.4, Fig 3.20, bench supports knee): the wall prop carries the feet. -->')
sup.append('    <carry start="5.5" duration="0.4"><parts><stage-prop name="wall"/></parts><other-parts><foot side="any"/></other-parts></carry>')
sup.append('    <move start="5.5" duration="0.4" path="relative"><parts><foot side="any"/></parts><description><high/><distance unit="meter">1.1</distance></description></move>')
sup.append('    <carry start="5.9" duration="0"><parts><stage-prop name="wall"/></parts><other-parts><foot side="right"/></other-parts></carry>')
sup.append('    <!-- 5.9-8.4 push-off and dive: airborne -->')
sup.append('    <lift start="5.9" duration="2.5"><parts><foot side="both"/></parts><description/></lift>')
sup.append('    <!-- 8.4 land crouched, both feet -->')
sup.append('    <move start="8.4" duration="1.6"><parts><foot side="both"/></parts><description><place/><level>-45</level></description></move>')
w('    <support>'); mx.extend(sup); w('    </support>')
# gesture channel for A: per key per joint
ges = []
ges.append('    <!-- Each key pose: one move per defining joint, direction/level in degrees (thesis 3.8.1-3.8.2, Tables 3.3-3.4), duration = time to the next key (the spec slerps). -->')
ges.append('    <!-- The degree values are READ from the cookbook labels of each quaternion (disclosed interpretation); the exact quaternions ride in cpcs:keypose in the complex channel. -->')
for i, k in enumerate(keys):
    t, beat, pos, rq, joints, contacts = k
    d = kdur(i)
    ges.append(f'    <!-- t={t} {beat}: root {ROOT.get(q(rq), "UNMAPPED "+q(rq))} -->')
    for j, qq in joints.items():
        qs = q(qq)
        if j == "Sp":
            lab, dr, lv = SPINE.get(qs, ("UNMAPPED", None, None))
            if dr is None and lv == 90:
                ges.append(f'    <return-to-normal start="{t}" duration="0"><parts><body/></parts><description/></return-to-normal>')
            else:
                ges.append(f'    <move start="{t}" duration="{d}"><parts><body/></parts><description><direction>{dr}</direction><level>{lv}</level></description></move><!-- Sp {qs} = {lab} -->')
        elif j in ("LFA","RFA","LL","RL"):
            part, side = LEGEND[j]
            lab, deg = FOREARM.get(qs, ("UNMAPPED", None))
            if deg == 0:
                ges.append(f'    <unfold start="{t}" duration="{d}"><parts><{part} side="{side}"/></parts><description><degree>7</degree></description></unfold><!-- {j} {qs} = {lab} -->')
            else:
                ges.append(f'    <fold start="{t}" duration="{d}"><parts><{part} side="{side}"/></parts><description><degree>{deg}</degree></description></fold><!-- {j} {qs} = {lab}; degree = round(7*bend/180), exact angle in cpcs:keypose -->')
                loss_log.append((t, j, qs, f"fold degree {deg} (-7..7 scale) for a {lab} bend: ordinal, not angular -> exact angle only in cpcs extension"))
        else:
            part, side = LEGEND[j]
            lab, dr, lv, kind = JOINT.get(qs, ("UNMAPPED", None, None, "swing"))
            if kind == "rest":
                ges.append(f'    <return-to-normal start="{t}" duration="0"><parts><{part} side="{side}"/></parts><description/></return-to-normal>')
            else:
                ges.append(f'    <move start="{t}" duration="{d}"><parts><{part} side="{side}"/></parts><description><direction>{dr}</direction><level>{lv}</level></description></move><!-- {j} {qs} = {lab} -->')
    # strikes / prop handling from contacts -> relationship elements live in the gesture channel (they are movements of non-weight-bearing parts)
    for tok in contacts.split(","):
        tok = tok.strip()
        m = re.match(r"(Rfoot|Rheel|Lfist|Rfist\+pommel)>(\w+)(?: by (\w))?", tok)
        if m:
            limb, target, byb = m.groups()
            partxml = {"Rfoot":'<foot side="right"/>',"Rheel":'<foot side="right" part="full-heel"/>',"Lfist":'<hand side="left"/>',"Rfist+pommel":'<hand side="right"/><stage-prop name="kunai"/>'}[limb]
            tgt = {"kunai":'<stage-prop name="kunai"/>',"Bchin":'<head side="any" performer="B"/>',"Bjaw":'<head side="any" performer="B"/>',"ground":'<floor/>'}[target]
            ges.append(f'    <!-- STRIKE {tok}: Labanotation has no strike sign; reading = transient contact bow (touch, duration 0, thesis 3.9 double bow) + strongest accent (3.8.5). Disclosed interpretation. -->')
            ges.append(f'    <touch start="{t}" duration="0" action="normal" action-part="primary"><parts>{partxml}</parts><other-parts>{tgt}</other-parts><description><accent>3</accent></description></touch>')
        if tok.startswith("Rhand catch kunai"):
            ges.append(f'    <!-- catch: carry = one part takes weight of another (3.9.4); action="surround" = grasping (3.9) -->')
            ges.append(f'    <carry start="{t}" action="surround" action-part="primary"><parts><hand side="right"/></parts><other-parts><stage-prop name="kunai"/></other-parts></carry>')
        if "reverse grip" in tok:
            ges.append(f'    <!-- reverse grip: no native grip-orientation vocabulary; the hold of the grasp is native (carry retained until cancelled, 3.9), the orientation is a cpcs extension. -->')
            ges.append(f'    <carry start="{t}" action="surround" action-part="primary"><parts><hand side="right"/></parts><other-parts><stage-prop name="kunai"/></other-parts><cpcs:grip orientation="reverse"/></carry>')
w('    <gesture>'); mx.extend(ges); w('    </gesture>')
# location channel: root position per key via set-location + coordinate; facing/inversion via set-orientation
loc = []
loc.append(f'    <!-- Root position per key: set-location + coordinate (thesis 3.12.1, 3.8.9) is native and exact. x_m=z_spec, y_m={"-" if LAT < 0 else ""}x_spec, z_m=y_spec (metres). -->')
for i, k in enumerate(keys):
    t, beat, pos, rq, joints, contacts = k
    x, y, z = pos
    loc.append(f'    <set-location start="{t}"><stage-part><coordinate x="{z}" y="{fy(x)}" z="{y}" unit="meter"/></stage-part></set-location><!-- spec root_pos {pos} -->')
loc.append('    <!-- Facing: A faces +Z (= stage front, direction 0) throughout; set-orientation (3.12.2) carries facing (+ level for 3-D orientation, 5.4.9). -->')
loc.append('    <set-orientation start="0"><side><forward/></side><target><direction>0</direction></target></set-orientation>')
loc.append('    <!-- Inversion (handstand keys): front surface faces forward but the body is upside down -> side=top-of-head, target level -90 (down). Roll about the facing axis is NOT carried by direction+level (2 DoF vs 3): see cpcs:keypose. -->')
loc.append('    <set-orientation start="1.2"><side><head side="any"/></side><target><direction>0</direction><level>-90</level></target></set-orientation>')
loc.append('    <set-orientation start="2.2"><side><forward/></side><target><direction>0</direction></target></set-orientation>')
loc.append('    <set-orientation start="4"><side><head side="any"/></side><target><direction>0</direction><level>-90</level></target></set-orientation>')
loc.append('    <set-orientation start="5.5"><side><forward/></side><target><direction>0</direction><level>60</level></target></set-orientation><!-- 60 back lean on the wall -->')
loc.append('    <set-orientation start="6.6"><side><head side="any"/></side><target><direction>0</direction><level>-30</level></target></set-orientation><!-- head-first dive -->')
loc.append('    <set-orientation start="8.4"><side><forward/></side><target><direction>0</direction></target></set-orientation>')
loc.append('    <set-path start="0" duration="0.9" type="straight" strict="true"><movements/><description><forward/><distance unit="meter">1.6</distance></description></set-path>')
w('    <location>'); mx.extend(loc); w('    </location>')
w('    <state><set-cross-of-axes start="0">standard</set-cross-of-axes><set-focal-point start="0"><performer name="B"/></set-focal-point></state>')
# complex channel: cpcs extension payloads (anyType slot in the printed schema)
cx = []
cx.append('    <!-- CPCS EXTENSION (namespaced). The complex channel is the only slot whose printed schema type (xs:anyType) admits foreign elements; semantically it is for multi-channel movements (3.5.5), so this is an extension, not native meaning. -->')
cx.append(f'    <cpcs:intent effort="{esc(spec["laban"]["A"].split(";")[1].strip())}" chain="{esc(spec["laban"]["A"].split(";")[0].strip())}"/>')
cx.append(f'    <cpcs:axes>{esc(spec["ax"])}</cpcs:axes><cpcs:legend>{esc(spec["key"])}</cpcs:legend><cpcs:fps>{spec["fps"]}</cpcs:fps>')
for k in keys:
    t, beat, pos, rq, joints, contacts = k
    js = " ".join(f'{j}="{",".join(str(x) for x in v)}"' for j, v in joints.items())
    cx.append(f'    <cpcs:keypose t="{t}" beat="{beat}" root_pos="{",".join(str(x) for x in pos)}" root_q="{",".join(str(x) for x in rq)}" contacts="{esc(contacts)}"{(" " + js) if js else ""}/>')
cx.append('    <cpcs:rules>' + esc(spec["rules"]) + '</cpcs:rules>')
w('    <complex>'); mx.extend(cx); w('    </complex>')
w('   </measure>')
w('  </staff>')
# ---- staff B
w('  <staff name="B">')
w('   <base-measure number="0" beats="1" beat-type="second" beat-duration="1" meter="60">')
w('    <support><move start="0" duration="0"><parts><foot side="both"/></parts><description><place/></description></move></support><gesture/>')
w('    <location><set-location start="0"><stage-part><coordinate x="4.5" y="0" z="0" unit="meter"/></stage-part></set-location>')
w('              <set-orientation start="0"><side><forward/></side><target><direction>180</direction></target></set-orientation></location><!-- "z4.5 face-Z" -->')
w('    <state><set-cross-of-axes start="0">standard</set-cross-of-axes><set-focal-point start="0"><performer name="A"/></set-focal-point></state><complex/>')
w('   </base-measure>')
w('   <measure number="1" beats="10" beat-type="second" beat-duration="1" meter="60">')
w('    <support>')
w('     <move start="0" duration="3.05"><parts><foot side="both"/></parts><description><place/></description></move>')
w('     <!-- 3.05 "hit chin, head back, feet lift": check 3 = feet leave the ground -> lift (3.7.5) -->')
w('     <lift start="3.05" duration="1.95"><parts><foot side="both"/></parts><description/></lift>')
w('     <!-- 4.3 "launch" airborne until 5.0; 5.0 "slam wall base, stunned": support on the back/pelvis; 3.5.1: support on parts other than feet is retained, so B stays down (check 8) -->')
w('     <move start="5" duration="5"><parts><pelvis/><body/></parts><description><place/><level>-90</level></description></move>')
w('     <hold start="5" type="body"><parts><body-part-range><from-part><head/></from-part><to-part><toe side="both"/></to-part></body-part-range></parts><description/></hold>')
w('    </support>')
w('    <gesture>')
w('     <!-- 0 windup, 0.5 release: hand holds (carry) then releases the kunai toward A -->')
w('     <carry start="0" duration="0.5" action="surround" action-part="primary"><parts><hand side="right"/></parts><other-parts><stage-prop name="kunai"/></other-parts></carry>')
w('     <move start="0" duration="0.5"><parts><upper-arm side="right"/></parts><description><backward/><high/></description></move><!-- windup: direction/level READ from "windup", not from a quaternion (B has none) -->')
w('     <move start="0.5" duration="0.3" path="final-spot"><parts><arm side="right"/></parts><description><towards><performer name="A"/></towards></description></move><!-- "R arm to A" (towards descriptor, 3.8.4) -->')
w('     <move start="2.6" duration="0.45"><parts><arm side="both"/></parts><description><forward/><high/></description></move><!-- "brace high" -->')
w('     <move start="3.05" duration="1.25"><parts><head/></parts><description><backward/><high/></description></move><!-- "head back" -->')
w('     <touch start="5" duration="0" action="normal"><parts><body/></parts><other-parts><stage-prop name="wall"/></other-parts><description><accent>3</accent></description></touch><!-- slam wall base -->')
w('     <contract start="7.5" duration="0.2" axis="all"><parts><body/></parts><description><degree>3</degree></description></contract><!-- "flinch": 3-D contraction (3.7.6 axis="all"); degree is the only extent vocabulary (3.8.3) -->')
w('    </gesture>')
w('    <location>')
w('     <set-location start="0"><stage-part><coordinate x="4.5" y="0" z="0" unit="meter"/></stage-part></set-location>')
w('     <set-location start="5"><stage-part><coordinate x="6" y="0" z="0" unit="meter"/></stage-part></set-location><!-- wall base at z_spec=6 -->')
w('    </location>')
w('    <state><set-focal-point start="0"><performer name="A"/></set-focal-point></state>')
w('    <complex>')
w('     <cpcs:intent effort="' + esc(spec["laban"]["B"].split(";")[1].strip()) + '" chain="' + esc(spec["laban"]["B"].split(";")[0].strip()) + '"/>')
for ev in spec["B"]:
    w(f'     <cpcs:track t="{ev.split(" ",1)[0]}">{esc(ev.split(" ",1)[1])}</cpcs:track>')
w('     <!-- launch velocity v[0,1.5,3.5] has no native carrier anywhere in the thesis (no velocity vocabulary: grep count 0) -->')
w('    </complex>')
w('   </measure>')
w('  </staff>')
w(' </staffs>')
w(' <performers>')
w('  <define-performer name="A" gender="neutral" staff="A"><initial-location><stage-part><coordinate x="0" y="0" z="0" unit="meter"/></stage-part></initial-location></define-performer>')
w('  <define-performer name="B" gender="neutral" staff="B"><initial-location><stage-part><coordinate x="4.5" y="0" z="0" unit="meter"/></stage-part></initial-location></define-performer>')
w(' </performers>')
w(' <stage-props>')
w('  <!-- ONE kunai: define-stage-prop names are unique per thesis 3.2.3 -> the singleton half of the rule is native; "never lost/dup" is not. -->')
w('  <define-stage-prop name="kunai" prop-type="kunai"><initial-location><stage-part><coordinate x="4.3" y="0" z="1.5" unit="meter"/></stage-part></initial-location>')
w('   <!-- Prop MOTION has no native channel (props are stage objects used as targets; thesis never moves one). The flight is a CPCS extension: -->')
for st in spec["kunai"]:
    w(f'   <cpcs:prop-state t="{st.split(" ",1)[0]}">{esc(st.split(" ",1)[1])}</cpcs:prop-state>')
w('  </define-stage-prop>')
w('  <define-stage-prop name="wall" prop-type="wall"><initial-location><stage-part><coordinate x="6" y="0" z="0" unit="meter"/></stage-part></initial-location><cpcs:solid extent="x=6 plane, 8 m high">wall solid, feet contact on wallrun</cpcs:solid></define-stage-prop>')
w(' </stage-props>')
w(' <!-- Presentation (camera, anime stylisation, impact holds) is not movement notation; it is carried ONLY as a CPCS extension so check 7 (impact holds at 1.2/3.05/4.3/7.5) is not lost. -->')
w(' <cpcs:presentation>')
for c in spec["cam"]: w(f'  <cpcs:cam t="{c.split(" ",1)[0]}">{esc(c.split(" ",1)[1])}</cpcs:cam>')
w(f'  <cpcs:anime impact="{",".join(str(x) for x in spec["anime"]["impact"])}" holds="{",".join(str(x) for x in spec["anime"]["holds"])}" smear="{esc(";".join(spec["anime"]["smear"]))}" speedlines="{esc(";".join(spec["anime"]["speedlines"]))}" fx="{esc(spec["anime"]["fx"])}" ink="{esc(spec["anime"]["ink"])}"/>')
w(' </cpcs:presentation>')
w('</score>')
os.makedirs(f"{OUT}/movementxml", exist_ok=True)
open(f"{OUT}/movementxml/courtyard.movementxml.xml","w").write("\n".join(mx)+"\n")

# ---------------- LabanXML (pristine DTD) + cpcs profile ----------------
# Time (DISCLOSED): the annex DTD has beat/beat-type only. Here beat=20, beat-type=20 = twentieths of a second (tick 0.05 s,
# needed because key 3.05 s is not on a 0.1 s grid). One <measure> per key interval (variable length, num = key index),
# ticknum=0 at the key, duration = ticks to the next key. The DTD allows ONE left/support/right per measure and ONE
# hand/arm/body/leg element per side, so joints of one column are grouped inside one element with <bodypart> sub-groups
# = Labanotation's divided column (16.pdf p.236, Fig 6: upper leg and lower leg written separately).
TICK = 20
def tk(t): return int(round(t*TICK))
def lx_group(bodypart, dword, lword, extra=""):
    return f'<bodypart>{bodypart}</bodypart><direction>{dword}</direction><level>{lword}</level>{extra}'
def lx_docs(profile):
    docs = {}
    dtd = "labanxml-2006-cpcs-profile.dtd" if profile else "labanxml-2006.dtd"
    for who in ("A","B"):
        L = []; a = L.append
        a('<?xml version="1.0" encoding="UTF-8"?>')
        a(f'<!DOCTYPE laban SYSTEM "{dtd}">')
        if profile:
            a('<!-- CPCS PROFILE of LabanXML: validated against a MODIFIED DTD (annex 2006 + declared <others> + cpcs:* elements/attributes). NOT native LabanXML. Performer ' + who + '. -->')
        else:
            a('<!-- LabanXML, annex-DTD vocabulary only (Nakamura & Hachimura 2006, pp.52-53). Performer ' + who + ' (LabanXML has no performer construct, so one document per performer). Time: beat 20 / beat-type 20 = tick 0.05 s (disclosed; the DTD carries no unit). -->')
        a('<laban' + (f' xmlns:cpcs="{NS}"' if profile else '') + '>')
        a(' <attribute><beat>20</beat><beat-type>20</beat-type></attribute>')
        a(' <notation>')
        if who == "A":
            for i, k in enumerate(keys):
                t, beat, pos, rq, joints, contacts = k
                d = tk(kdur(i))
                a(f'  <measure num="{i+1}"><!-- t={t} s, {beat}: {d} ticks; root {ROOT.get(q(rq),"")} -->')
                strikes = [tok.strip() for tok in contacts.split(",") if ">" in tok and not tok.strip().startswith(("f:","h:"))]
                for tok in strikes:
                    if profile:
                        limb = "hand" if "fist" in tok else "leg"
                        a(f'   <relationship cpcs:kind="strike" cpcs:accent="3" cpcs:contact="{esc(tok)}"><others>{esc(tok.split(">")[1])}</others><{limb}>{lx_group("fist" if limb=="hand" else "foot","forward","middle")}</{limb}></relationship>')
                    else:
                        a(f'   <!-- STRIKE {esc(tok)}: NOT REPRESENTABLE in the annex DTD. <relationship> requires <others>, which the annex never declares (xmllint: No declaration for element others); there is no strike/accent symbol. LOST here; carried in the profile document. -->')
                if i == 0: a('   <path><direction>forward</direction></path><!-- sprint path 0-0.9 s -->')
                cols = {"left": {}, "right": {}}
                for j, qq in joints.items():
                    qs = q(qq)
                    if j == "Sp":
                        lab, dr, lv = SPINE.get(qs, ("UNMAPPED", None, None))
                        ext = f'spine: dir {dr} lvl {lv} q {",".join(map(str,qq))}' if profile else ''
                        cols["left"].setdefault("body", []).append((lx_group("spine", deg2lxml(dr), lvl2lxml(lv)), f'Sp {qs} = {lab}', ext))
                        if not profile and dr is not None: loss_log.append((t,"Sp",qs,f"LabanXML 9x3 grid: {lab} -> {deg2lxml(dr)}/{lvl2lxml(lv)} (quantized from dir {dr}, level {lv})"))
                    elif j in ("LFA","RFA","LL","RL"):
                        lab, deg = FOREARM.get(qs, ("UNMAPPED", 0))
                        side = "left" if j[0]=="L" else "right"; el = "arm" if "FA" in j else "leg"
                        ext = f'{"forearm" if "FA" in j else "lower leg"}: fold {deg} q {",".join(map(str,qq))}' if profile else ''
                        cols[side].setdefault(el, []).append((lx_group("forearm" if "FA" in j else "lower leg", "place", "middle", f'<contraction>{deg}</contraction>'), f'{j} {qs} = {lab}; contraction is undocumented CDATA, value = fold degree (-7..7 scale)', ext))
                    else:
                        lab, dr, lv, kind = JOINT.get(qs, ("UNMAPPED", None, None, "swing"))
                        side = "left" if j[0]=="L" else "right"; el = "arm" if j in ("LA","RA") else "leg"
                        ext = f'{"upper arm" if el=="arm" else "upper leg"}: dir {dr} lvl {lv} q {",".join(map(str,qq))}' if profile else ''
                        cols[side].setdefault(el, []).append((lx_group("upper arm" if el=="arm" else "upper leg", deg2lxml(dr), lvl2lxml(lv)), f'{j} {qs} = {lab}', ext))
                        if not profile and dr is not None: loss_log.append((t,j,qs,f"LabanXML 9x3 grid: {lab} -> {deg2lxml(dr)}/{lvl2lxml(lv)} (quantized from dir {dr}, level {lv})"))
                def emit_side(side):
                    order = ["hand","arm","body","leg"]
                    if not cols[side] and side == "left": return
                    a(f'   <{side}>')
                    for el in order:
                        if el in cols[side]:
                            groups = cols[side][el]
                            exts = (' cpcs:exact="' + esc("; ".join(g[2] for g in groups if g[2])) + '"') if profile and any(g[2] for g in groups) else ""
                            a(f'    <{el} ticknum="0" duration="{d}"{exts}>' + "".join(g[0] for g in groups) + f'</{el}><!-- ' + "; ".join(g[1] for g in groups) + ' -->')
                    if side == "right":
                        a('    <head ticknum="0" duration="' + str(d) + '"><direction>place</direction><level>middle</level></head><!-- REQUIRED by the annex: right (hand?, arm?, body?, leg?, head). No head data in the spec: filler, disclosed. -->')
                    a(f'   </{side}>')
                emit_side("left")
                supp = contacts.split(",")[0].strip()
                if supp == "air":
                    a('   <!-- airborne: NO <support> element = no support symbol = jump/lift (Labanotation reading, etd2344 3.5.1 footnote 2) -->')
                else:
                    side = "left" if supp == "h:L" else "right" if supp in ("h:R","f:Rtoes","f:R_on_wall") else "both"
                    part = "hand" if supp.startswith("h:") else "foot"
                    turn = '<turn type="cartwheel">90</turn>' if "cart" in beat else ""
                    extra = f' cpcs:root_pos="{",".join(map(str,pos))}" cpcs:root_q="{",".join(map(str,rq))}" cpcs:contacts="{esc(contacts)}"' if profile else ""
                    partword = part + (" (toe-pad)" if "toes" in supp else " on wall" if "wall" in supp else "")
                    lvl = "low" if (part == "hand" or "both,Rhand" in contacts) else "middle"
                    a(f'   <support side="{side}" ticknum="0" duration="{d}"{extra}>{lx_group(partword, "place", lvl, turn)}</support><!-- {esc(contacts)} -->')
                    if "cart" in beat and not profile: loss_log.append((t,"root",q(rq),"LabanXML turn type is undocumented CDATA; cartwheel + 90 is an interpretation; the exact root quaternion is lost in the pristine form"))
                emit_side("right")
                a('  </measure>')
        else:
            btimes = [(float(ev.split(" ",1)[0]), ev.split(" ",1)[1]) for ev in spec["B"]]
            for i, (t, txt) in enumerate(btimes):
                d = tk((btimes[i+1][0] if i+1 < len(btimes) else spec["dur"]) - t)
                a(f'  <measure num="{i+1}"><!-- t={t} s: {esc(txt)} -->')
                if "feet lift" in txt or "launch" in txt:
                    a('   <!-- airborne: no <support> (jump reading). Check 3: B feet leave the ground at 3.05. -->')
                    hd = ("back","high") if "head back" in txt else ("place","middle")
                    a(f'   <right><head ticknum="0" duration="{d}"><direction>{hd[0]}</direction><level>{hd[1]}</level></head></right>')
                elif "slam wall" in txt or "on ground" in txt or txt == "down":
                    a(f'   <support side="both" ticknum="0" duration="{d}">{lx_group("pelvis/back","place","low")}</support><!-- weight on the pelvis/back, low = down; retained (check 8: B never stands after 5.0) -->')
                else:
                    a(f'   <support side="both" ticknum="0" duration="{d}">{lx_group("foot","place","middle")}</support>')
                    if "windup" in txt or "release" in txt or "brace" in txt:
                        a(f'   <right><arm ticknum="0" duration="{d}">{lx_group("upper arm","back" if "windup" in txt else "forward","high")}</arm><head ticknum="0" duration="{d}"><direction>place</direction><level>middle</level></head></right>')
                a('  </measure>')
        a(' </notation>')
        if profile:
            chain, eff = [x.strip() for x in spec["laban"][who].split(";")]
            parts = [x.strip() for x in eff.split(",")]
            a(f' <cpcs:effort who="{who}" chain="{esc(chain)}" weight="{parts[0]}" time="{parts[1]}" space="{parts[2] if len(parts)>2 else ""}" flow="{esc(",".join(parts[3:]))}"/>')
            if who == "A":
                for k in keys:
                    t, beat, pos, rq, joints, contacts = k
                    a(f' <cpcs:keypose t="{t}" beat="{beat}" root_pos="{",".join(map(str,pos))}" root_q="{",".join(map(str,rq))}" joints="{esc(json.dumps(joints,separators=(",",":")))}" contacts="{esc(contacts)}"/>')
                for st in spec["kunai"]: a(f' <cpcs:prop name="kunai" t="{st.split(" ",1)[0]}" state="{esc(st.split(" ",1)[1])}"/>')
                for c in spec["cam"]: a(f' <cpcs:cam t="{c.split(" ",1)[0]}" shot="{esc(c.split(" ",1)[1])}"/>')
                an = spec["anime"]
                a(f' <cpcs:anime impact="{",".join(map(str,an["impact"]))}" holds="{",".join(map(str,an["holds"]))}" smear="{esc(";".join(an["smear"]))}" speedlines="{esc(";".join(an["speedlines"]))}" fx="{esc(an["fx"])}" ink="{esc(an["ink"])}"/>')
                a(f' <cpcs:rules>{esc(spec["rules"])}</cpcs:rules>')
            else:
                for ev in spec["B"]: a(f' <cpcs:track t="{ev.split(" ",1)[0]}">{esc(ev.split(" ",1)[1])}</cpcs:track>')
        a('</laban>')
        docs[who] = "\n".join(L)+"\n"
    return docs
os.makedirs(f"{OUT}/labanxml", exist_ok=True)
for who, x in lx_docs(False).items(): open(f"{OUT}/labanxml/courtyard_{who}.labanxml.xml","w").write(x)
for who, x in lx_docs(True).items(): open(f"{OUT}/labanxml/courtyard_{who}.labanxml.cpcs-profile.xml","w").write(x)
pristine = open(os.path.join(OUT, "labanxml", "labanxml-2006.dtd")).read()  # the pristine DTD is tracked in comparison/labanxml/
prof = pristine.replace("<!ELEMENT laban (attribute, notation)>", "<!ELEMENT laban (attribute, notation, cpcs:effort*, cpcs:keypose*, cpcs:prop*, cpcs:cam*, cpcs:anime?, cpcs:rules?, cpcs:track*)>\n<!ATTLIST laban xmlns:cpcs CDATA #FIXED \"" + NS + "\">")
prof = prof.replace("<!ELEMENT relationship (others, %bodyp;)>", "<!ELEMENT relationship (others, %bodyp;)>\n<!ELEMENT others (#PCDATA)>\n<!ATTLIST relationship cpcs:kind CDATA #IMPLIED cpcs:accent CDATA #IMPLIED cpcs:contact CDATA #IMPLIED>")
prof = prof.replace("<!-- LabanXML DTD, transcribed", "<!-- CPCS PROFILE DTD = the 2006 annex DTD plus: a declaration for the annex's undeclared <others>; cpcs:* extension elements/attributes. NOT the native DTD. Base text:\n     LabanXML DTD, transcribed")
prof += "\n".join([
 "", "<!-- ===== CPCS profile additions (namespace urn:cpcs:layered-motion-spec:1) ===== -->",
 "<!ELEMENT cpcs:effort EMPTY><!ATTLIST cpcs:effort who CDATA #IMPLIED chain CDATA #IMPLIED weight CDATA #IMPLIED time CDATA #IMPLIED space CDATA #IMPLIED flow CDATA #IMPLIED>",
 "<!ELEMENT cpcs:keypose EMPTY><!ATTLIST cpcs:keypose t CDATA #REQUIRED beat CDATA #IMPLIED root_pos CDATA #IMPLIED root_q CDATA #IMPLIED joints CDATA #IMPLIED contacts CDATA #IMPLIED>",
 "<!ELEMENT cpcs:prop EMPTY><!ATTLIST cpcs:prop name CDATA #REQUIRED t CDATA #REQUIRED state CDATA #REQUIRED>",
 "<!ELEMENT cpcs:cam EMPTY><!ATTLIST cpcs:cam t CDATA #REQUIRED shot CDATA #REQUIRED>",
 "<!ELEMENT cpcs:anime EMPTY><!ATTLIST cpcs:anime impact CDATA #IMPLIED holds CDATA #IMPLIED smear CDATA #IMPLIED speedlines CDATA #IMPLIED fx CDATA #IMPLIED ink CDATA #IMPLIED>",
 "<!ELEMENT cpcs:rules (#PCDATA)>",
 "<!ELEMENT cpcs:track (#PCDATA)><!ATTLIST cpcs:track t CDATA #REQUIRED>",
 "<!ATTLIST arm cpcs:exact CDATA #IMPLIED>",
 "<!ATTLIST leg cpcs:exact CDATA #IMPLIED>",
 "<!ATTLIST body cpcs:exact CDATA #IMPLIED>",
 "<!ATTLIST support cpcs:root_pos CDATA #IMPLIED cpcs:root_q CDATA #IMPLIED cpcs:contacts CDATA #IMPLIED>", ""])
open(f"{OUT}/labanxml/labanxml-2006-cpcs-profile.dtd","w").write(prof)

# ---------------- Labanotation word score ----------------
ws = ["# Courtyard fight — Labanotation reading (word score)", "",
      "Read bottom-to-top in a real score; here top-to-bottom by time. Column vocabulary from the four PDFs only:",
      "support column (weight), gesture columns (arm/leg/body/head), direction symbol = horizontal direction, shading = level, length = duration (ncd09047 p.48; 16.pdf p.235);",
      "turn signs incl. somersault (lateral axis) and cartwheel (sagittal axis) (etd2344 3.7.2); contact bow / double bow = transient contact, hooks, accent 1–3 (3.8.5, 3.9); path sign (3.12.3); hold/retention signs (3.7.3).",
      "What Labanotation does NOT have in these sources: Effort/dynamics beyond accent, velocity, camera, stylisation, prop trajectories, exact quaternions. Those lines are marked [CPCS] and are not Labanotation.", "",
      "| t (s) | Performer A — support column | A — gesture columns (symbol reading) | A — contact / relationship | B | kunai [CPCS, no prop track in Labanotation] |", "|---|---|---|---|---|---|"]
kun = {s.split(" ",1)[0]: s.split(" ",1)[1] for s in spec["kunai"]}
btr = {s.split(" ",1)[0]: s.split(" ",1)[1] for s in spec["B"]}
for i, k in enumerate(keys):
    t, beat, pos, rq, joints, contacts = k
    ges_words = []
    for j, qq in joints.items():
        qs = q(qq)
        if j == "Sp": ges_words.append(f"body {SPINE.get(qs,('?',None,None))[0]}")
        elif j in ("LFA","RFA","LL","RL"): ges_words.append(f"{j} {FOREARM.get(qs,('?',0))[0]}")
        else: ges_words.append(f"{j} {JOINT.get(qs,('?',None,None,''))[0]}")
    supp = contacts.split(",")[0]
    supp_word = {"f:alt":"steps, alternating feet (forward)","h:L":"weight on LEFT hand (cartwheel: sagittal-axis turn sign, hands in sequence)","h:both,Rfoot>kunai":"weight on BOTH hands (inverted)","h:both":"weight on both hands","h:R":"weight on RIGHT hand","f:both":"both feet, place","f:Rtoes":"right foot, toe-pad hook only","air":"NO support symbol = airborne (jump/lift)","f:alt_on_wall":"feet alternating ON WALL (support taken by the wall = carried by an object)","f:R_on_wall,pushoff":"right foot on wall, push-off","f:both,Rhand kunai reverse grip":"both feet, deep crouch"}.get(supp, supp)
    rel = [tok for tok in contacts.split(",") if ">" in tok and not tok.startswith(("f:","h:"))]
    rel_words = "; ".join(f"double contact bow {tok} + accent 3 (strike reading)" for tok in rel) + ("; catch = contact bow to kunai, retained" if "catch" in contacts else "") + ("; reverse grip [CPCS]" if "reverse grip" in contacts else "")
    ws.append(f"| {t} | {supp_word}; root: {ROOT.get(q(rq),'')} | {', '.join(ges_words) or '(hold previous)'} | {rel_words or ''} | {btr.get(str(t) if str(t) in btr else '', '')} | {kun.get(str(t) if str(t) in kun else '', '')} |")
for tb, txt in btr.items():
    if tb not in {str(k[0]) for k in keys}: ws.append(f"| {tb} |  |  |  | {txt} | {kun.get(tb,'')} |")
for tk_, txt in kun.items():
    if tk_ not in {str(k[0]) for k in keys} and tk_ not in btr: ws.append(f"| {tk_} |  |  |  |  | {txt} |")
ws += ["", "Effort line (LMA, not Labanotation): A — " + spec["laban"]["A"].split(";")[1].strip() + "; B — " + spec["laban"]["B"].split(";")[1].strip(), "",
       "Camera / anime / rules: not Labanotation; see the CPCS block in the shared spec."]
os.makedirs(f"{OUT}/labanotation", exist_ok=True)
open(f"{OUT}/labanotation/courtyard_labanotation_wordscore.md","w").write("\n".join(ws)+"\n")

# ---------------- LMA ----------------
lma = ["# Courtyard fight — LMA layer (Effort / Shape / Body / Space)", "",
 "Source status: NONE of the four PDFs in this folder documents LMA (Effort, Shape, Bartenieff). The only dynamics word in them is Labanotation's accent (etd2344 3.8.5). LMA lines below are the spec's own Effort vocabulary and the CPCS closed sets; they cannot be checked against these PDFs and are kept separate from Labanotation on purpose.", "",
 "| Performer | Action chain (Body / Space) | Effort (Weight, Time, Space, Flow) |", "|---|---|---|"]
for who in ("A","B"):
    chain, eff = [s.strip() for s in spec["laban"][who].split(";")]
    lma.append(f"| {who} | {chain} | {eff} |")
lma += ["", "Per-beat Effort reading (interpretation, derived from the chain + the contact tokens; not in the spec as data):", "",
 "| Beat | A Effort state | Shape | Bartenieff connectivity |", "|---|---|---|---|",
 "| sprint 0–0.9 | strong, sudden, direct, free | advancing | upper-lower, cross-lateral (contralateral arm/leg) |",
 "| skycart 0.9–2.2 | strong, sudden, direct; flow BOUND at the 1.2 kunai deflect | rising → spreading (inverted) | body-half → cross-lateral (hand sequence) |",
 "| close/upcut 2.2–3.05 | strong, sudden, direct; bound at 3.05 impact | rising (uppercut) | upper-lower (drive from legs) |",
 "| aircart 3.6–4.3 | strong, sudden, direct, free; bound at 4.3 heel impact | rising, spreading | core-distal (aerial extension) |",
 "| wallrun 5.5–5.9 | strong, sudden, direct, free | advancing/rising | upper-lower |",
 "| dive 6.6–7.5 | strong, sudden, direct; bound at 7.5 ground strike | sinking (head-first) | head-tail (spine line into the dive) |",
 "| land 8.4–10 | strong → light, sustained; bound | enclosing (crouch), settle | core-distal |",
 "| B throughout | heavy (strong), sustained, bound | retreating / sinking after 5.0 | — |",
 "", "Everything in this file beyond the two Effort lines is an interpretation added for completeness and is labelled as such."]
os.makedirs(f"{OUT}/lma", exist_ok=True)
open(f"{OUT}/lma/courtyard_lma.md","w").write("\n".join(lma)+"\n")

# ---------------- shared spec + loss log ----------------
os.makedirs(f"{OUT}/shared", exist_ok=True)
open(f"{OUT}/shared/courtyard_spec_verbatim.txt","w").write(raw if raw.endswith("\n") else raw+"\n")
json.dump(spec, open(f"{OUT}/shared/courtyard_spec.json","w"), indent=1)
with open(f"{OUT}/shared/quantization_log.md","w") as f:
    f.write(f"# Quantization / interpretation log (auto-generated by gen.py; frame decision +X = performer {XPLUS})\n\n| t | field | value | what happened |\n|---|---|---|---|\n")
    for t, j, qs, msg in loss_log: f.write(f"| {t} | {j} | `{qs}` | {msg} |\n")
print("keys:", len(keys), "loss rows:", len(loss_log))
print("unmapped quats:", sorted({q(v) for k in keys for j,v in k[4].items() if (j=='Sp' and q(v) not in SPINE) or (j in ('LFA','RFA','LL','RL') and q(v) not in FOREARM) or (j not in ('Sp','LFA','RFA','LL','RL') and q(v) not in JOINT)}))
print("unmapped roots:", sorted({q(k[3]) for k in keys if q(k[3]) not in ROOT}))
