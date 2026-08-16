# analytics-skills

Reusable skills for AI-assisted data analytics and UX research work.

A "skill" is a folder with a `SKILL.md` (instructions an AI agent or a human can follow),
plus the scripts and reference documents the instructions point to. Skills make the
working method repeatable and reviewable: the process itself is version-controlled.

## Skills

| Skill | What it does |
|---|---|
| [`ux-analytics-validation`](ux-analytics-validation/SKILL.md) | Validate product-analytics outputs (SQL, metrics, funnels, dashboards) before they reach stakeholders: grain checks, dual-method validation, reconciliation, sample-size framing, metric definition documentation. Includes runnable SQL and a Python export-QA module, plus MCP server suggestions for running the loop inside an agent. |

The validation skill is distilled from real project work in
[E-commerce-user-behavior-snowflake](https://github.com/lomboto05-commits/E-commerce-user-behavior-snowflake)
and [contentsquare-website-analytics](https://github.com/lomboto05-commits/contentsquare-website-analytics).
