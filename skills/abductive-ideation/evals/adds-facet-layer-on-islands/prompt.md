---
tags: [abductive-ideation]
max_turns: 40
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

attached is customer_touchpoints.json, a map of every message and screen our SaaS shows a customer, grouped by team (onboarding, billing, support). the three teams never talk so the map has no links between them. use abductive reasoning to find touchpoints or failure modes we have not thought of, especially ones that only show up when you look across teams.

Input files: customer_touchpoints.json
