---
tags: [skill-creator]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

heads up from Studio today: IfError(ClearCollect(colTplLog, Filter(ApprovalComments_New, RequestID_Auto = "TEMPLATES")), Clear(colTplLog)) sits in my admin screen's sync button and it compiles and runs fine, no error, and App checker is clean on it. update the powerapps-audit skill so it stops treating that IfError pattern like a sure bug. keep whatever evidence we had before, dont just delete stuff
