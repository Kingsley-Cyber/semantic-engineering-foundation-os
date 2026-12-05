#!/usr/bin/env python3
"""Vocabulary conformance check: every non-cpcs element, attribute and enumerated value used in
courtyard.movementxml.xml must be documented in Hatol (2006) chapter 3 prose/figures. The allowed
vocabulary below is compiled from the thesis with page references; anything outside it is reported."""
import sys, xml.etree.ElementTree as ET
doc = sys.argv[1]
ELEMENTS = {  # name: thesis reference
 "score":"3.1 p.10","authors":"3.1.1","author":"3.1.1","categories":"3.1.2","category":"3.1.2","defined-movements":"3.1.3/3.3",
 "stage":"3.2 p.12","staffs":"3.1.3","staff":"3.4 p.16","base-measure":"3.4.3 p.18","measure":"3.4.2 p.18",
 "support":"3.5.1","gesture":"3.5.2","location":"3.5.3","state":"3.5.4","complex":"3.5.5",
 "move":"3.7.1 p.23","turn":"3.7.2","somersault":"3.7.2 p.24","cartwheel":"3.7.2 p.25","hold":"3.7.3 p.25","return-to-normal":"3.7.4",
 "lift":"3.7.5 p.26","contract":"3.7.6 (schema name 'contract')","extend":"3.7.6","fold":"3.7.7 p.27","unfold":"3.7.7","shift":"3.7.8","position":"3.7.9",
 "parts":"3.7 p.22, Fig 3.9","description":"3.7 p.22","other-parts":"3.9 p.33","reference":"3.7.9 Fig 3.14",
 "direction":"3.8.1 p.29","level":"3.8.2","degree":"3.8.3 p.30","towards":"3.8.4","away-from":"3.8.4","accent":"3.8.5 p.31","follow":"3.8.6",
 "cross-of-axes":"3.8.7","distance":"3.8.8 p.31","coordinate":"3.8.9 p.32",
 "address":"3.9.1","approach":"3.9.2","touch":"3.9.3 p.34","carry":"3.9.4 p.34",
 "body-part":"3.10.1","body-part-range":"3.10.2 Fig 3.21","from-part":"3.10.2","to-part":"3.10.2","body-part-surface":"3.10.3","phrase":"3.10.4",
 "set-cross-of-axes":"3.11.1 p.39","set-focal-point":"3.11.2 p.40 Fig 3.23","focal-point":"3.11.2 Fig 3.24",
 "set-location":"3.12.1 p.41 Fig 3.25","set-orientation":"3.12.2 p.42 Fig 3.26","side":"3.12.2","target":"3.12.2","set-path":"3.12.3 p.42 Fig 3.27","movements":"3.12.3",
 "performers":"3.2.2 Fig 3.4","define-performer":"3.2.2 p.14","initial-location":"3.2.2 Fig 3.4","performer":"3.2.2 / Fig 3.17",
 "stage-props":"3.2.3 Fig 3.5","define-stage-prop":"3.2.3 p.15","stage-prop":"3.2.3 / Fig 3.20","stage-part":"3.2.1 Table 3.1 / Fig 3.4","floor":"3.2.1 / Fig 3.19",
 # direction/level convenience elements (Tables 3.3, 3.4)
 "forward":"Table 3.3","front":"Table 3.3","forward-right":"Table 3.3","right":"Table 3.3","backward-right":"Table 3.3","backward":"Table 3.3","back":"Table 3.3",
 "forward-left":"Table 3.3","left":"Table 3.3","backward-left":"Table 3.3","place":"Table 3.3","center":"Table 3.3 / Fig 3.25","high":"Table 3.4","top":"Table 3.4","mid":"Table 3.4","low":"Table 3.4","bottom":"Table 3.4",
 # body parts (Table 3.6 p.37)
 "head":"T3.6","neck":"T3.6","body":"T3.6","shoulder":"T3.6","chest":"T3.6","waist":"T3.6","pelvis":"T3.6","arm":"T3.6","upper-arm":"T3.6","lower-arm":"T3.6","elbow":"T3.6","wrist":"T3.6","hand":"T3.6","finger":"T3.6","hip":"T3.6","leg":"T3.6","upper-leg":"T3.6","lower-leg":"T3.6","knee":"T3.6","ankle":"T3.6","foot":"T3.6","toe":"T3.6","center-of-gravity":"T3.6",
}
ATTRS = {
 "score":{"title","date-created"}, "author":{"last-name","given-names"}, "category":{"name","type"},
 "stage":{"width","depth","height","unit"}, "staff":{"name"},
 "measure":{"number","beats","beat-type","beat-duration","meter"}, "base-measure":{"number","beats","beat-type","beat-duration","meter"},
 "repeat":{"count","repeat-type","exclude-path"},
 "move":{"start","duration","path"}, "shift":{"start","duration","path"}, "turn":{"start","duration","direction"}, "somersault":{"start","duration","direction"}, "cartwheel":{"start","duration","direction"},
 "hold":{"start","duration","type"}, "return-to-normal":{"start","duration"}, "lift":{"start","duration"}, "contract":{"start","duration","axis"}, "extend":{"start","duration","axis"}, "fold":{"start","duration"}, "unfold":{"start","duration"},
 "position":{"start","duration"}, "address":{"start","duration","action","action-part"}, "approach":{"start","duration","action","action-part"}, "touch":{"start","duration","action","action-part"}, "carry":{"start","duration","action","action-part"},
 "distance":{"unit"}, "coordinate":{"x","y","z","unit"},
 "set-cross-of-axes":{"start","duration"}, "set-focal-point":{"start","duration"}, "set-location":{"start","duration"}, "set-orientation":{"start","duration"}, "set-path":{"start","duration","type","strict","direction"},
 "define-performer":{"name","gender","staff"}, "define-stage-prop":{"name","prop-type"}, "stage-prop":{"name"}, "performer":{"name"},
 "body-part":{"name","side","performer"}, "finger":{"side","performer","number","part"}, "toe":{"side","performer","number","part"}, "foot":{"side","performer","part"},
}
BODYPARTS = {k for k,v in ELEMENTS.items() if v == "T3.6"}
for bp in BODYPARTS: ATTRS.setdefault(bp, {"side","performer"})
VALUES = {
 ("move","path"):{"relative","start-direction","end-direction","final-spot"}, ("shift","path"):{"relative","start-direction","end-direction","final-spot"},
 ("turn","direction"):{"clockwise","counter-clockwise","any"}, ("cartwheel","direction"):{"left","right","any"}, ("somersault","direction"):{"forward","backward","any"},
 ("hold","type"):{"body","space","spot"}, ("contract","axis"):{"longitudinal","lateral","all"}, ("extend","axis"):{"longitudinal","lateral","all"},
 ("touch","action"):{"normal","surround","penetrate"}, ("carry","action"):{"normal","surround","penetrate"}, ("touch","action-part"):{"primary","other","both","any"}, ("carry","action-part"):{"primary","other","both","any"},
 ("set-path","type"):{"straight","circular","stationary","any"}, ("set-path","strict"):{"true","false"}, ("set-path","direction"):{"clockwise","counter-clockwise","any"},
 ("define-performer","gender"):{"male","female","neutral"}, ("measure","beat-type"):{"note","second"}, ("base-measure","beat-type"):{"note","second"},
 ("foot","part"):{"whole","full-heel","half-heel","eight-ball","quarter-ball","half-ball","full-ball","toe-pad","full-toe","toe-nail"},
}
SIDE = {"left","right","any","both"}
tree = ET.parse(doc); root = tree.getroot()
problems = []; counts = {}
for el in root.iter():
    if el.tag.startswith("{"):  # namespaced = cpcs extension, skipped by design
        continue
    counts[el.tag] = counts.get(el.tag, 0) + 1
    if el.tag not in ELEMENTS: problems.append(f"UNDOCUMENTED ELEMENT <{el.tag}>")
    for k, v in el.attrib.items():
        if k.startswith("{"): problems.append(f"NAMESPACED ATTRIBUTE on native <{el.tag}>: {k} (not native)"); continue
        allowed = ATTRS.get(el.tag, set())
        if k not in allowed: problems.append(f"UNDOCUMENTED ATTRIBUTE <{el.tag} {k}=...>")
        if (el.tag, k) in VALUES and v not in VALUES[(el.tag, k)]: problems.append(f"UNDOCUMENTED VALUE <{el.tag} {k}=\"{v}\">")
        if k == "side" and v not in SIDE: problems.append(f"UNDOCUMENTED side value {v} on <{el.tag}>")
    if el.tag in ("direction","level") and el.text and el.text.strip():
        try:
            f = float(el.text)
            if el.tag == "direction" and not (-179.99 <= f <= 360): problems.append(f"direction out of range: {f}")
        except ValueError: problems.append(f"non-numeric {el.tag} text: {el.text}")
print(f"document: {doc}")
print(f"native elements used: {len(counts)} distinct, {sum(counts.values())} total; cpcs extension elements: {sum(1 for e in root.iter() if e.tag.startswith('{'))}")
print("native element inventory with thesis refs:")
for k in sorted(counts): print(f"  {k:22s} x{counts[k]:3d}  -> {ELEMENTS.get(k,'???')}")
print("problems:", len(problems))
for p in problems: print("  -", p)
sys.exit(1 if problems else 0)
