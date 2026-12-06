---
x-documents: [OP-drift, OP-check]
---
# Failure record

F-001: Two real EP-06 launches failed before app-server initialization. Existing implementation files did not establish execution success.

| ID | Actual occurrences | Mechanical cause | Lesson | Check | Limit |
|---|---|---|---|---|---|
| F-001 | [First receipt](evidence/ep06/recovery/receipt.json), [second receipt](evidence/ep06/recovery-retry/receipt.json) | Both exits are 1, with answer_present false. Both stderr files report an app-server initialization permission error. | [Draft lesson](../knowledge/_drafts/observed-launch-failures.md) | Public sef check rejects VERIFIED rows whose Observed runs mismatch their mechanical contract. | Historical replay proves detection. No natural post-deployment recurrence has been observed. |

[First stderr](evidence/ep06/recovery/stderr.txt) and [second stderr](evidence/ep06/recovery-retry/stderr.txt) retain the actual failures.
The [permitted launch](evidence/ep06/recovery-permitted/receipt.json) exits zero and contains an answer.
Its semantic recovery still failed review. A9 remains partial under D-042.
