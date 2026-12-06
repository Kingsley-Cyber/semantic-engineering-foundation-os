---
type: Concept
title: "Reviewed baseline upgrades"
description: "Explicit proposal: a template alone cannot propagate improvements to existing projects. Upgrades must preserve project-specific decisions and customizations.[^S4]"
tags: [sef, knowledge]
status: draft
generated: false
verified: false
x-claim-status: inferred
x-design-status: proposed
x-documents: [REQ-baseline-versioning-upgrades]
x-applies-when: "Preparing a baseline change for an existing project"
x-applies-where: "Adopted repositories and authorized migration workspaces"
x-representations: [Markdown, source links, graph documents edges]
sources:
  - id: S4
    title: "Agent-ready baseline proposal"
    url: ../../sources/2026-12-04_S4_agent-ready-baseline-proposal.md
  - id: SKILL
    title: "Baseline upgrade procedure"
    url: ../../skills/baseline-upgrade/SKILL.md
  - id: PLAN
    title: "Accepted baseline direction"
    url: ../../PLAN.md
---

# Purpose and source contract

Explicit proposal: a template alone cannot propagate improvements to existing projects. Upgrades must preserve project-specific decisions and customizations.[^S4]
The source lists baseline version, adopted modules, overrides and reviewed migration policy.[^S4]
PLAN assigns the installed version to Copier answers. foundation.toml owns roles, modules and overrides, without a second version authority.[^PLAN]

# Preparing a migration

Read foundation.toml, .copier-answers.yml, target baseline and current project changes.[^SKILL]
Compare generated changes against mapped roles, modules and overrides.
Classify each affected path as safe, needs review or conflicting; record the reason.[^SKILL]
Prepare the migration diff, verification commands and exact undo procedure in an authorized workspace.
Take a snapshot before an authorized application. Run sef check afterward and preserve existing tests and owner data.[^SKILL]

# Current capability and dependencies

The v1 skill prepares migrations. It explicitly states that sef upgrade has no implementation.[^SKILL]
P8 must implement and exercise audit and upgrade, bump the baseline to 1.1.0, and preserve local overrides.[^PLAN]
Preparation alone does not prove a migration reached an adopted repository.
External writes remain subject to owner authorization. D-026 queues owner application without claiming that application succeeded.[^PLAN]
Inferred guidance: combine compatibility review with observed checks of the migrated paths and unchanged overrides.

# Maintenance

Inferred guidance: review this card when the upgrade implementation, version authority or migration policy changes.
Keep failed applications and rollback evidence. A schema check cannot establish behavioral compatibility.

[^S4]: [S4, section 8: Baseline upgrades](../../sources/2026-12-04_S4_agent-ready-baseline-proposal.md).
[^SKILL]: [Baseline upgrade skill](../../skills/baseline-upgrade/SKILL.md).
[^PLAN]: [PLAN sections 5.4 and 9, P8 and D-026](../../PLAN.md).
