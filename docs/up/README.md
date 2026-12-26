# MyCount scenarios

[UC-01 · Record a page view](UC-01.md) follows the browser request through
the collector to the shared database. The architect approved a synthetic
dev deployment and the corresponding BMOps service request. Keep UP
evidence with the application. [The BMOps initiative](https://github.com/NadimGhaznavi/bmops/blob/v0.2.5/docs/up/infrastructure.md)
records operator responsibilities and cross-project checks.

[UC-02 · Move the complete service](UC-02.md) covers the production transfer and operator gates.

## Yellowfin documentation review

The [architecture guide](../../pages/architecture.md) illustrates UC-01
and the public and private boundaries from UC-02. The diagrams describe
the application at `99e6705`. The site uses the existing MyCount mark and
the Bear & Moose artwork pinned in BMForge 0.39.3.

- [Collection and reporting](../../diagrams/architecture.en.svg) shows who
  initiates each operation. Trace the browser POST in `client/mycount.js`,
  IP lookup and storage in `CollectVisit`, private queries in `ControlHandler`
  and model reads and writes in `RunIsoForest`.
- [Recording a page view](../../diagrams/page-view.en.svg) follows the
  successful gateway exchange in UC-01. Check origin handling and HTTP
  status in `CollectorHttp` and the transaction in `VisitDb.record`.
  The return arrows show confirmation after the write.

Rebuild each foreground with the pinned
[composer](../../.agents/skills/bmforge-graphics/scripts/compose.py),
`--project MyCount`, `--logo pages/images/mycount.png` and a fresh
`--output` path. Compare the result with the matching SVG in `pages/images`.

The preview with BMTheme 0.2.0 retained all 11 page URLs and one tracker
per page. Keyboard navigation and profile placement passed at 1366, 390
and 320 pixels. Both diagrams rendered at native size and half width.
The existing collector, database, reporting and deployment tests still
cover distinct application risks. The Pages workflow builds the site
separately from the application image.
