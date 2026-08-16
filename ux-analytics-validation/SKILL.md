---
name: ux-analytics-validation
description: Validate product-analytics outputs (SQL, metrics, funnels, dashboards) before they reach stakeholders. Use whenever an AI agent or a human produces a metric, a funnel, a conversion rate, or a dashboard figure from event-level data, and especially before publishing numbers or answering a stakeholder question with them. Covers grain checks, dual-method validation, revenue reconciliation, sample-size framing, and metric definition documentation.
---

# UX Analytics Validation

A checklist-driven skill for validating analytics outputs built on event-level product data (Snowflake, Contentsquare, or similar). Written from real project work where an event-level "conversion rate" of 69.11% turned out to be a session-level rate of 50.31% once the grain was corrected.

The core rule: **a generated number is a draft, not an answer.** Do not present any metric to a stakeholder until it has passed the steps below.

## When to use this skill

- An AI agent (or you) has written SQL that produces a metric.
- A dashboard figure needs to ship or has been questioned.
- Two reports disagree and someone asks why.
- A funnel, conversion rate, or adoption metric is being defined for the first time.

## Workflow

### 1. Grain check (the most common failure)

Before trusting any rate or ratio, state the grain out loud: is this computed per **event**, per **session**, per **user**, or per **account**?

- Event-level ratios double-count repeat actions and can exceed 100%.
- Conversion through a journey is almost always a **session-level or user-level** question: of sessions/users that did A, what share also did B?
- If the query has no `GROUP BY` on a session or user key, and the question is about journeys, the grain is probably wrong.

Reference implementation: `scripts/funnel_validation.sql` computes a session-level cart-to-purchase rate two independent ways (CTE with conditional aggregation, and a LEFT JOIN of step populations). **Both methods must return the same number.** If they disagree, stop and find out why before doing anything else.

### 2. Dual-method validation

For any metric that will be relied on, compute it a second, structurally different way:

- Conditional aggregation vs. join of step populations (funnels).
- SUM with a filter vs. SUM(IFF(...)) over the unfiltered table (revenue).
- A window function vs. a self-join (rankings, running totals).

Agreement between two independent methods is strong evidence; a single query is not.

### 3. Reconcile against a baseline

Every figure must tie to a number that is already trusted:

- Row counts before and after each transformation step.
- Revenue totals against the source-of-truth KPI (see `scripts/reconcile_revenue.sql`: compares all-event price sums against purchase-only sums, per brand and per category, to catch visuals built on the wrong event scope).
- If a dashboard and a query disagree, the cause is almost always a definitional difference: event scope, filters, date boundaries, time zone, or deduplication. Find it; do not average it away.

### 4. NULL, duplicate, and boundary checks

Run before analysis, not after a stakeholder finds the problem:

- NULL audit per column (`COUNT_IF(col IS NULL)`).
- Exact-duplicate rows vs. legitimate repeated events. Only remove byte-identical duplicates; repeated user actions are real behaviour.
- Price/value sanity: negatives, zeros, min/max.
- Timestamp parse validation with `TRY_TO_TIMESTAMP_NTZ` before conversion; count failures.

### 5. Sample-size framing

Report every percentage with its n. Small samples are labelled **directional** and never presented as conclusions. A 50% bounce rate on 2 sessions is one person's behaviour, not a trend. If the n cannot support the stakeholder's question, say so and propose what data collection would.

### 6. Write the definition down

A metric is not finished until its definition is documented so two people reading the same chart mean the same thing. Use `references/metric-definitions-template.md`. Every definition records: event scope, grain, filters, formula, source table, owner, and the date it last changed.

### 7. Reviewing AI-generated SQL specifically

When the SQL came from an AI agent, additionally check:

- **Join keys and fan-out:** does a join multiply rows before an aggregate?
- **Hallucinated columns/tables:** does every identifier exist? Run `DESCRIBE TABLE` if unsure.
- **Intent match:** does "revenue" in the query mean what the stakeholder means (gross vs net, purchase-only vs all events)?
- **Silent NULL handling:** are NULLs excluded where they should be counted, or counted where they should be excluded?
- **Date logic:** inclusive vs exclusive boundaries, time zone of the timestamp column.

The full pre-ship list is in `references/validation-checklist.md`.

## Scripts

| Script | Purpose |
|---|---|
| `scripts/funnel_validation.sql` | Session-level funnel computed two independent ways; run both, compare |
| `scripts/reconcile_revenue.sql` | Purchase-only vs all-event revenue, total and by brand/category |
| `scripts/export_qa.py` | QA a Contentsquare (or similar) Excel export. KPI mode: label-based extraction with uniqueness asserts, so layout changes fail loudly instead of silently reading the wrong cell. Funnel mode: reads the Step rows, asserts sessions never increase down the funnel, and recomputes every conversion and drop-off figure against the export's own columns. Tested against the real exports committed in the contentsquare-website-analytics repo |

## References

| File | Purpose |
|---|---|
| `references/metric-definitions-template.md` | The template every shipped metric gets an entry in |
| `references/validation-checklist.md` | Pre-ship checklist, printable |

## Useful MCP servers for this workflow

When running this skill inside an agent (Claude Code, Claude Desktop, or another MCP client), these connectors make the validation loop hands-free:

- **Snowflake MCP server** - run the validation queries directly against the warehouse and compare results in-session.
- **GitHub MCP server** - read the repo's committed SQL and metric definitions so the agent validates against the versioned definition, not a memory of it.
- **Filesystem MCP server** - let the agent open exported Excel/CSV files and run `export_qa.py` against them.

Example client config (Claude Desktop / Claude Code `mcp.json` shape):

```json
{
  "mcpServers": {
    "snowflake": {
      "command": "uvx",
      "args": ["mcp-snowflake-server"],
      "env": {
        "SNOWFLAKE_ACCOUNT": "<account>",
        "SNOWFLAKE_USER": "<user>",
        "SNOWFLAKE_WAREHOUSE": "<wh>",
        "SNOWFLAKE_DATABASE": "ECOMMERCE_USER_BEHAVIOUR"
      }
    },
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"]
    }
  }
}
```

Never put credentials in the skill or the repo; supply them through the client's environment.

## Definition of done

A metric ships only when: the grain is stated, two methods agree, it ties to a baseline, its n is reported, and its definition is written down. If any step fails, the number does not go in front of a stakeholder.
