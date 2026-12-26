---
title: "How MyCount works"
lang: en
locale: en-US
language_name: English
translation_key: mycount-architecture
permalink: /pages/architecture/
---

A visitor can send a page view without gaining access to the reports. The public collector writes visits to MariaDB. Site owners use **Control** on the private network to read those visits and compare them with marketing activity.

## Collection and reporting

[![The collector looks up public addresses with BMGeoIP and stores visits in MariaDB. Control reads reports privately and IsoForest analyzes stored visits.]({{ '/pages/images/architecture.en.svg' | relative_url }})]({{ '/pages/images/architecture.en.svg' | relative_url }})

The arrows show which component initiates each operation. The collector and Control share the database, but the public gateway only routes collection traffic to the collector. The scheduled [IsoForest job]({{ '/pages/isoforest/' | relative_url }}) reads visits and writes separate model results. Changing a report filter leaves the original page views intact.

## Data flow

[![A browser posts a page view through the gateway. The collector commits the visit and its languages together before returning HTTP 204.]({{ '/pages/images/page-view.en.svg' | relative_url }})]({{ '/pages/images/page-view.en.svg' | relative_url }})

1. The tracker on an [approved site]({{ '/pages/add-new-site/' | relative_url }}) sends the site label, page URL and browser details to `POST /count`. The gateway forwards the visitor address.
2. The collector checks the origin and payload. For a public address, it asks [BMGeoIP](https://bmgeoip.osoyalce.com) for an approximate location.
3. A single transaction saves the page, the view and the language preferences. A failed language insert rolls back the whole transaction.
4. The browser receives `204 No Content` on success. A disallowed origin gets `403`. If the database connection is unavailable, the collector returns `503`.

A separate `GET /get_count` request reads the filtered count without recording a new visit.

[See the collected fields]({{ '/pages/collected-data/' | relative_url }}){: .btn}
[Explore reports]({{ '/pages/gallery/' | relative_url }}){: .btn}

---

[Documentation index]({{ '/' | relative_url }})
