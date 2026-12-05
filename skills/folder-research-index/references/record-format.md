# Record format v1.1 (strict, stdlib-parseable)

v1.1 is backward compatible: every v1 record stays valid. New: `trace` claim type; `figure`, `representation`, `output_spec`, `trace` record types; routing fields on edges; plurality fields on claims and concepts; path-qualified refs.

One record per file, named `<id>.md`. The record is the first fenced block tagged `record`; prose below it is for humans and is never parsed.

````
```record
id: laban.flow.bound
type: concept
schema_version: 1
name: Bound flow
claim_type: source_direct
refs: [etd2344:3.8 | workbook:p181]
```
Free prose for humans.
````

## Syntax

- One field per line: `key: value`. Keys are `lower_snake`. No nesting, no multi-line values.
- Lists: `[a | b | c]` (pipe-separated, so items may contain commas). Empty list: `[]`.
- `unknown` is an allowed value; a missing required field is an error; blank is an error.
- Ids: `<namespace>.<slug>` using `[a-z0-9._-]`; never reused; a rename adds the old id to `aliases`.

## Common fields (every type)

| field | required | values |
|---|---|---|
| `id`, `type`, `schema_version`, `name` | yes | |
| `claim_type` | yes | `source_direct · source_derived · project_decision · hypothesis · observation · trace` |
| `refs` | yes (may be `[]` only for `source`, `language`/`representation`, and user decisions) | passage ids, `file.txt:a[-b]`, `rel/path/file.txt:a[-b]` (required when two different files share a name), or record ids |
| `status_admission` | no (default `RAW`) | `RAW · DEVELOPING · TESTED · CANON` |
| `status_implementation` | no (default `none`) | `none · documented · generated · validated` |
| `status_efficacy` | no (default `unknown`) | `unknown · reported_good · reported_poor · not_tested` |
| `authority` | when `claim_type` is `project_decision`, `observation` or `trace` | who decided / observed / which session |
| `rank` | no | `preferred · normal · deprecated` (plurality: two sources may disagree) |
| `rank_reason` | when `rank` is set | one line |
| `disputed_by` | no | list of record ids that contradict this one |
| `supersedes` | no | list of record ids this replaces (they stay, ranked `deprecated`) |
| `summary` | no | one line |
| `adapts` | no | record id of the source concept/construct this record changes to make something work; when present, `change`, `reason`, `loss` are required and `claim_type` must not be `source_direct` |
| `change` | with `adapts` | what differs from the original, one line |
| `reason` | with `adapts` | why the change was needed, one line |
| `loss` | with `adapts` | what meaning is dropped or bent (`none` only if verified) |

## Types and their extra required fields

| type | extra required | notes |
|---|---|---|
| `source` | `author`, `year`, `path`, `sha256`, `usage` | an original file; `usage` = licence / restriction |
| `passage` | `source`, `textlayer`, `lines`, `printed_page` | usually generated from digests by `passages.py`, not hand-written |
| `language` / `representation` | `kind` (`published · repaired · profile · derived · house_format · extension · input`), `validator` | a notation, schema, file format, DSL or invented language; `validator` = command + schema version, or `none` |
| `construct` | `language`, `definition` | an element, symbol family, field or rule of a language |
| `concept` | `domain`, `definition`, `aliases`, `triggers`, `exclusions` | knowledge object; optional: `technical_terms`, `examples`, `applicability`, `required_inputs`, `depends_on`, `authoring`, `ir`, `pass`, `validation`, `export` (compatible with the concept-card template) |
| `configuration` | `members`, `arity` | n-ary meaning kept as a unit |
| `claim` | `subject`, `predicate`, `object` | one assertion; `refs` must be passages unless `claim_type` is `hypothesis` |
| `mapping` | `from`, `to`, `code`, `code_ref` | `code` ∈ `N · I · X · W · L · -` (native, interpretation, extension, weakened, lost, outside domain); `code_ref` = `file:line` of the implementation |
| `prompt_rule` | `prompt`, `rule` | one rule used to build a prompt |
| `output_spec` | `family`, `fixed_parts`, `variable_part`, `target`, `size_limit` | how a family of prompts/templates/outputs is built; `target` may be `unknown` |
| `figure` | `source`, `pdf_page`, `printed_page`, `image`, `caption` | a cropped figure/table/equation/schema listing; `image` = relative PNG path |
| `trace` | `session`, `date`, `quote` | a statement from a conversation or log; `quote` verbatim |
| `decision` | `question`, `choice`, `alternatives`, `rationale`, `consequences`, `authority`, `date` | |
| `experiment` | `artifact`, `artifact_sha256`, `changed_variable`, `bundled`, `observations`, `unknowns` | `bundled: yes` when several variables changed at once |
| `edge` | `from`, `rel`, `to`, `why` | `rel` from the closed list below; optional routing fields: `authority` (`hard · conditional_hard · coupled · supporting · enriching · exploratory`), `activation_if` (condition text), `scope`, `confidence` (`stated · inferred · unknown`; never a made-up number) |

## Closed edge relations

`adapts · requires · consists_of · member_of · part_of · exclusive_with · ordered_with · contrasts_with · maps_to · encodes · validated_by · supported_by · derived_from · decided_by · observed_in · supersedes · may_express · can_amplify · pairs_with`

Integrity relations (`requires · consists_of · member_of · exclusive_with · ordered_with`) are followed without hop limits by any router; the rest are optional. `records.py check` reports cycles among integrity edges as bundles (strongly connected components) so a router can resolve each once.

## Adapted concepts

A concept changed to make something work is never written over the original. It is a separate record with `adapts: <original id>`, `change`, `reason`, `loss`; the original stays untouched. The build adds an `adapts` edge from the adaptation to the original. Mapping cells that use an adaptation carry code `I` (disclosed interpretation) or `X` (extension), never `N`.

## Checks beyond syntax (`records.py check`; `--strict` turns warnings into errors)

- error: `adapts` without `change`/`reason`/`loss`, `adapts` target not a record, adaptation typed `source_direct`, missing field, bad vocabulary, unresolved ref, ambiguous bare filename, edge endpoint missing, `trace`/`observation`/`project_decision` without authority
- warning: orphan node (no edge and no list-field link), concept with no claim and no passage ref, claim cited by nothing, integrity cycle (reported as a bundle), `rank` without `rank_reason`

## Build

`records.py build` reads every record, checks it, and writes `graph.json` (nodes, edges, input hash; sorted keys; no timestamps) and `graph.html` (a self-contained viewer). Outputs are derived; delete and rebuild.
