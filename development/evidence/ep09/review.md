# EP-09 implementation review

The builder confirmed two provenance defects during the first review. Neither changes the frozen acceptance or original tests.
Local GPU output supplied leads; targeted public commands determined whether each lead was real.

| Finding | Observation | Disposition |
|---|---|---|
| Identical receipt bytes under different source names count twice. | Public observe accepted aliases; a two-step contract incorrectly matched one duplicated receipt. See review-identity-before.log. | Corrected: duplicate receipt hashes are rejected during ingestion and archive loading. |
| Explicitly imported, Git-ignored receipts appear stale in the graph. | Public drift matched, while explain marked the unchanged event stale. See review-identity-before.log. | Corrected: explicit current source bytes now enter graph freshness inputs. |
| Adding a previously missing implementation could bypass freshness. | flow compares every static identity before producing the run verdict. Adding the file changes None to a hash. | Rejected: the run becomes stale and check rejects it. |
| Capitalized Observed Runs headers bypass the gate. | check casefolds header cells. The documented column is explicit; no alternate spelling is promised. | Rejected: capitalization already works; guessing other headers expands the contract. |
| Symlink references bypass source validation. | source_hash calls source_bytes, which rejects file symlinks after project_path checks containment. | Rejected: the proposed bypass does not follow the actual call path. |
| Flow should exit nonzero for every mismatch. | flow is inspection; drift and check are the documented gates. | Rejected: changing inspection exit semantics does not prove another contract requirement. |
| Sign the manifest against hostile edits. | The archive rejects conflicting ingestion and verifies copied bytes. Repository writes remain governed by project authority. | Rejected: authenticated storage is outside the admitted local archive contract. The README discloses this limit. |

Per-step comparisons describe original observed outcomes. A stale run retains those results and reports changed source identities separately.
Observed graph edges retain stale reliability when their original supports change.

The archived replay is builder-controlled and uses actual historical receipts. It is not independent provider execution.
No later natural recurrence was observed. OS-20 retains that outcome; A9 remains partial under D-042.

review-identity-after.log records the regression result. No original test assertion or frozen contract changed.

The final change preserves the original CI workflow byte-for-byte. New checks run through separate recorded local gates.
Adding those checks to the existing workflow was removed to preserve the owner’s immutable evaluation contract.
The new observation path remains unobserved on Linux and Windows.
