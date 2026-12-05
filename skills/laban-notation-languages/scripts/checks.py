#!/usr/bin/env python3
"""Presence check of the 8 required movement constraints (ablation-protocol.md) in every representation file.
Prints a Markdown table. N = carried by native documented syntax, I = disclosed interpretation of native syntax,
X = only in a cpcs: extension, L = lost (absent), - = outside the notation's domain by its own definition."""
import re, os, sys, xml.etree.ElementTree as ET
root = sys.argv[1]
def rd(p): return open(os.path.join(root, p), encoding="utf-8").read()
mx = rd("movementxml/courtyard.movementxml.xml"); lxA = rd("labanxml/courtyard_A.labanxml.xml"); lxB = rd("labanxml/courtyard_B.labanxml.xml")
pxA = rd("labanxml/courtyard_A.labanxml.cpcs-profile.xml"); ws = rd("labanotation/courtyard_labanotation_wordscore.md"); lma = rd("lma/courtyard_lma.md")
NS = "{urn:cpcs:layered-motion-spec:1}"
t = ET.fromstring(mx)
def has(pattern, text): return re.search(pattern, text, re.S) is not None
checks = []
# 1 kunai thrown by B, deflected by A's foot ~1.2, never duplicated
k1_mx = ("N" if (has(r'<carry start="0" duration="0.5"[^>]*>.*?<hand side="right"/>.*?<stage-prop name="kunai"/>', mx) and has(r'<touch start="1.2"[^>]*>.*?<foot side="right"/>.*?<stage-prop name="kunai"/>', mx) and mx.count('<define-stage-prop name="kunai"') == 1) else "L")
k1_lx = "L" if "STRIKE Rfoot&gt;kunai: NOT REPRESENTABLE" in lxA else "?"
k1_px = "X" if has(r'cpcs:kind="strike"[^>]*cpcs:contact="Rfoot&gt;kunai"', pxA) and "cpcs:prop" in pxA else "L"
checks.append(("1 kunai thrown by B, deflected up by A's foot at 1.2 s, one kunai only", "-", "I" if "double contact bow Rfoot>kunai" in ws else "L", k1_lx, k1_px, k1_mx))
# 2 cartwheel lateral (about Z), not front flip
checks.append(("2 sky cartwheel is a lateral cartwheel, not a front flip", "-", "I" if "sagittal-axis turn sign" in ws else "L",
               "I" if 'type="cartwheel"' in lxA else "L", "I" if 'type="cartwheel"' in pxA else "L",
               "N" if ("<cartwheel " in mx and "<somersault" not in mx) else "L"))
# 3 uppercut left-handed, B feet leave ground
k3_mx = "N" if (has(r'<touch start="3.05"[^>]*>.*?<hand side="left"/>.*?performer="B"', mx) and has(r'<lift start="3.05"', mx)) else "L"
k3_lxA = "L" if "STRIKE Lfist&gt;Bchin: NOT REPRESENTABLE" in lxA else "?"
k3_lxB = "N" if has(r't=3.05 s:[^\n]*\n\s*<!-- airborne: no <support>', lxB) else "L"
checks.append(("3 uppercut is left-handed; B's feet leave the ground", "-", "I" if "double contact bow Lfist>Bchin" in ws else "L", f"{k3_lxA} (strike) / {k3_lxB} (B airborne)", "X (strike) / N (B airborne)" if 'cpcs:contact="Lfist&gt;Bchin"' in pxA else "L", k3_mx))
# 4 aerial kick rotation before contact
k4_mx = "I" if (has(r'<lift start="3.6"', mx) and has(r'<cartwheel start="3.6"[^>]*direction="(left|right)">.*?<direction>360</direction>', mx) and has(r'<touch start="4.3"', mx)) else "L"
checks.append(("4 aerial leg-cartwheel kick rotates (keys: 90/180/270 about Z) before the 4.3 s heel contact", "-", "I" if "aircart" in ws or "4.3" in ws else "L",
               "I" if has(r't=3.6 s, aircart.*?airborne: NO <support>', lxA) and 'type="cartwheel"' in lxA else "L", "X" if "cpcs:keypose" in pxA else "L", k4_mx))
# 5 wall-run with foot contact, not a jump
k5_mx = "I" if has(r'<carry start="5.5"[^>]*>.*?<stage-prop name="wall"/>.*?<foot', mx) else "L"
checks.append(("5 A runs up the wall with foot contact (not a jump)", "-", "I" if "ON WALL" in ws else "L", "I" if "foot on wall" in lxA else "L", "I" if "foot on wall" in pxA else "L", k5_mx))
# 6 kunai caught 6.6, used 7.5
k6_mx = "N" if (has(r'<carry start="6.6"[^>]*action="surround"[^>]*>.*?<hand side="right"/>.*?<stage-prop name="kunai"/>', mx) and has(r'<touch start="7.5"[^>]*>.*?<stage-prop name="kunai"/>.*?<floor/>', mx)) else "L"
checks.append(("6 kunai returns and is caught at 6.6 s, used at 7.5 s", "-", "I" if "catch = contact bow to kunai" in ws else "L", "L", "X" if 'cpcs:prop name="kunai" t="6.6"' in pxA else "L", k6_mx))
# 7 impact holds at four times
k7_mx = "X" if has(r'cpcs:anime impact="1.2,3.05,4.3,7.5"', mx) else "L"
checks.append(("7 impact holds at 1.2 / 3.05 / 4.3 / 7.5 s", "-", "-", "L", "X" if 'impact="1.2,3.05,4.3,7.5"' in pxA else "L", k7_mx))
# 8 B stays down after 5.0
k8_mx = "N" if has(r'<move start="5" duration="5"><parts><pelvis/><body/></parts>', mx) and has(r'<hold start="5" type="body">', mx) else "L"
k8_lx = "N" if lxB.count("pelvis/back") >= 3 and not has(r't=7.5[^\n]*\n\s*<support side="both"[^>]*><bodypart>foot', lxB) else "L"
checks.append(("8 B never stands after 5.0 s", "-", "I" if "down" in ws else "L", k8_lx, k8_lx, k8_mx))
print("| Required constraint | LMA | Labanotation (word score) | LabanXML (annex DTD) | LabanXML (CPCS profile) | MovementXML (prose vocabulary) |")
print("|---|---|---|---|---|---|")
for row in checks: print("| " + " | ".join(row) + " |")
print()
print("Legend: N native documented syntax · I disclosed interpretation of native syntax · X carried only by a cpcs: extension · L lost in that file · - outside the notation's own domain (LMA has no spatial/temporal score; the stylisation check is not movement notation).")
