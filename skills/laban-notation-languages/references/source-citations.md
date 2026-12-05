# Sources: what each PDF is and where the key passages are

Text layers (pdftotext -layout) live in `~/Downloads/untitled folder/LABAN/notation_comparison/sources_text/`; cite as `file.txt:line` plus the printed page. Figures that are images (thesis Figs. 3.1–3.25, LabanXML Fig. 5, kaken 図4) are not in the text layer; render the page (PyMuPDF) to read them. Paraphrase; keep verbatim quotation minimal.

| file | work | use it for |
|---|---|---|
| `etd2344.pdf` (95 pp.) | Hatol, J. 2006. *MovementXML: A Representation of Semantics of Human Movement Based on Labanotation.* MSc thesis, Simon Fraser University. | MovementXML definition (ch. 3), comparison with LabanXML/LabanWriter (ch. 5, Table 5.1), schema sketch (App. A), examples (App. B). Also the clearest second-hand account of Labanotation semantics (support vs gesture, jumps, holds, bows, accent, cross of axes). |
| `ncd09047.pdf` (7 pp.) | Nakamura, M. & Hachimura, K. 2006. *An XML Representation of Labanotation, LabanXML, and its Implementation on the Notation Editor LabanEditor2.* Pregled NCD 9, 47–53. | LabanXML design concepts (measure/column, MusicXML time), element overview, the annex DTD, the Mayim example (Fig. 5). |
| `kaken.nii.ac.jp_23501098seika.pdf` (5 pp., Japanese) | Nakamura, M. 2014. KAKENHI 23501098 final report, *Development of LabanXML editor for dance education.* | A second LabanXML example (図4, support `num`, `rpin` Forward/Backward, `repeat times`), the admission that LabanXML stayed a prototype, and the Labanotation XML redesign (symbols as elements, DSL/extensible database). |
| `16.pdf` (8 pp., Japanese/English) | Kojima, K., Hachimura, K. & Nakamura, M. 2002. *LabanEditor: Graphical Editor for Dance Notation.* Art Research 3, 233–240. | Labanotation staff and symbol anatomy (direction = shape, level = shading, duration = length), the LND text format (`direction r_arm right high 0.00 1.00 standard`, `#speed`), divided columns (Fig. 6), the symbol → joint-angle template (Fig. 9), key-frame reading, Normal/Vivid/Smooth motion modes. |

## Most-used passages (thesis text-layer lines, printed page)

| topic | lines | page |
|---|---|---|
| against quaternion playback data | 365–371 | 1 |
| directions in degrees, no intermediate symbols | 642 | 10 |
| stage, units | 725–740 | 12 |
| stage objects, floor predefined | 755, 777–783 | 13–14 |
| performers | 795–810 | 14–15 |
| stage props, unique names, prop-type | 822–834 | 15 |
| measure attributes, beat-type second | 912–922 | 18 |
| support channel, jumps, retained support | 1004–1032 | 20 |
| timed element start/duration | 1072–1078 | 22 |
| movement = parts + description | 1087–1095 | 22 |
| turn / somersault / cartwheel | 1140–1192 | 23–25 |
| hold types | 1195–1210 | 25 |
| lift | 1220–1224 | 26 |
| fold / unfold | 1260–1267 | 27 |
| descriptors are the dynamics | 1343 | 29 |
| direction, level tables | 1348–1365 | 29–30 |
| degree −7..7 | 1378–1386 | 30 |
| accent 1–3 | 1420–1424 | 31 |
| distance, coordinate frame | 1437–1462 | 31–32 |
| relationships, action, transient contact | 1467–1531 | 32–34 |
| carry | 1532–1535 | 34 |
| body part side / performer | 1585–1588 | 35 |
| state channel, cross of axes values | 1744–1774 | 39–40 |
| set-orientation with level | 1830–1860 | 42 |
| channels vs columns, every movement names its part | 2109–2119 | 50 |
| LabanXML paper: DTD annex | ncd09047 173–230 | 52–53 |
| LabanXML paper: time from MusicXML | ncd09047 67–68, 93–94 | 48–49 |
| LabanXML paper: level values | ncd09047 142 | 51 |
| kaken: prototype, Labanotation XML redesign | 166–175 | 3 |
| LabanEditor: symbol anatomy | 16.txt 121–134 | 235 |
| LabanEditor: key-frame reading | 16.txt 200–206 | 237 |
| LabanEditor: motion modes | 16.txt 244–245 | 238 |
