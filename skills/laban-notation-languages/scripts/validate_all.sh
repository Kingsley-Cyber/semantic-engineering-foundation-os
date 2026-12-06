#!/bin/bash
# Re-runs every proof. Usage: tools/validate_all.sh <comparison_dir>. Needs xmllint + python3 (stdlib only).
set -u; C="${1:-comparison}"; fail=0
echo "== LabanXML: pristine documents vs the UNMODIFIED 2006 annex DTD =="
for f in courtyard_A.labanxml.xml courtyard_B.labanxml.xml; do (cd "$C/labanxml" && xmllint --noout --valid "$f" 2>&1) && echo "VALID   $f" || { echo "INVALID $f"; fail=1; }; done
echo "== LabanXML: profile documents vs the CPCS PROFILE DTD (modified, not native) =="
for f in courtyard_A.labanxml.cpcs-profile.xml courtyard_B.labanxml.cpcs-profile.xml; do (cd "$C/labanxml" && xmllint --noout --valid "$f" 2>&1) && echo "VALID   $f (profile DTD)" || { echo "INVALID $f"; fail=1; }; done
echo "== Control: profile document A vs the UNMODIFIED DTD (must be INVALID) =="
sed 's/labanxml-2006-cpcs-profile.dtd/labanxml-2006.dtd/' "$C/labanxml/courtyard_A.labanxml.cpcs-profile.xml" > "$C/labanxml/._ctrl.xml"
n=$(cd "$C/labanxml" && xmllint --noout --valid ._ctrl.xml 2>&1 | grep -c 'validity error'); rm -f "$C/labanxml/._ctrl.xml"
[ "$n" -gt 0 ] && echo "INVALID as expected: $n validity errors" || { echo "UNEXPECTED: profile doc valid against native DTD"; fail=1; }
echo "== MovementXML: well-formed? vocabulary documented? =="
xmllint --noout "$C/movementxml/courtyard.movementxml.xml" && echo "WELL-FORMED courtyard.movementxml.xml" || fail=1
python3 "$(dirname "$0")/vocab_check.py" "$C/movementxml/courtyard.movementxml.xml" | tail -1 | grep -q "problems: 0" && echo "VOCABULARY: 0 undocumented names" || { echo "VOCABULARY: problems found"; fail=1; }
echo "== MovementXML: the printed Appendix A schema rejects the thesis's own figures (schema validity is not claimable) =="
for f in thesis_figB1 probe_move probe_direction; do (cd "$C/movementxml" && xmllint --noout --schema movementxml-appendixA.xsd $f.xml 2>&1 | tail -1); done
echo "== Required-constraint presence table =="
python3 "$(dirname "$0")/checks.py" "$C" | head -11
exit $fail
