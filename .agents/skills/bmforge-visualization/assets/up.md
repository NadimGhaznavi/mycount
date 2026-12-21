# UC-VISUALIZATION · Inspect a data view

[Project scenarios](../README.md) · [bmforge-visualization](../../../.agents/skills/bmforge-visualization/references/specification.md) `__SPEC_VERSION__` · [Pin](../../../.agents/bmforge/lock.json)

**Starter · unverified.** Confirm the project goal and record the decision before treating it as approved.

## Use case

A user opens a requested view and sees the values and relationships for the selected data. Empty data must remain distinguishable from a measured zero.

[Analysis](#analysis) · [Design](#design) · [Artifacts](#artifacts) · [Acceptance](#acceptance)

## Analysis

An activity selects records. The presentation maps them to labels and visual marks, preserving their units and meaning.

## Design

Use the requested chart, map or graph capability with its approved browser library and the application’s existing data boundary.

**Pinned references only** — [`chart_theme.html`](../../../.agents/skills/bmforge-visualization/references/source/mycount/mycount/server/templates/chart_theme.html) · [`visitor_map.html`](../../../.agents/skills/bmforge-visualization/references/source/mycount/mycount/server/templates/visitor_map.html) · [`machines.js`](../../../.agents/skills/bmforge-visualization/references/source/cmdb/cmdb/server/static/machines.js)

## Acceptance

Compare displayed values and labels to a known fixture. Check empty results and text containing markup.

**Evidence** — Not run. Link tests and record the revision and observed results.

## Artifacts

Link the data query, transformation, rendering code and view checks.
