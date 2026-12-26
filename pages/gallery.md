---
title: "Report gallery"
lang: en
locale: en-US
language_name: English
translation_key: mycount-gallery
permalink: /pages/gallery/
---

Start with a spike in daily visits. Use the map to locate it, check which site drew readers and compare the timing with your posts. Select any screenshot for a full-size view.

[Map](#map-page) · [Metrics](#metrics-page) · [Marketing](#marketing) · [Visitors](#visitor-log) · [Bot filtering](#bot-filtering)

## Map page

Choose a site or leave `*` selected for all sites. Set **From** and **Through**, then choose **Apply filters**. Map and Metrics default to the first recorded visit through today in the report’s time zone. The circles show approximate locations.

[![Visitor map with report filters above a world map and markers at recorded locations.]({{ '/pages/images/map-page.png' | relative_url }})]({{ '/pages/images/map-page.png' | relative_url }})

## Metrics page

Expand a chart or table to investigate a particular question. The same site, date and bot filters apply across the report.

[![Collapsed panels for traffic, languages, locations and referrers.]({{ '/pages/images/metrics-page-collapsed.png' | relative_url }})]({{ '/pages/images/metrics-page-collapsed.png' | relative_url }})

### All traffic

Look for days with unusually high counts, then narrow the date range to those days.

[![Daily visit counts shown as blue bars.]({{ '/pages/images/all-traffic.png' | relative_url }})]({{ '/pages/images/all-traffic.png' | relative_url }})

### Recent visits

[![Visit times, countries and page links in reverse chronological order.]({{ '/pages/images/recent-visits.png' | relative_url }})]({{ '/pages/images/recent-visits.png' | relative_url }})

### Visits by site table

[![Site totals with individual pages listed under each site.]({{ '/pages/images/visits-by-site-table.png' | relative_url }})]({{ '/pages/images/visits-by-site-table.png' | relative_url }})

### Pie chart data

[![Three charts compare the distribution of visits by location, language and site.]({{ '/pages/images/pie-chart-data.png' | relative_url }})]({{ '/pages/images/pie-chart-data.png' | relative_url }})

## Marketing

Record the date, platform and link for a post. Compare its marker with the traffic curve, then open the journal entry for context. Site filters change the traffic shown, but posts stay visible across sites. A peak after a post does not establish what caused it.

### Marketing form

[![Post form with fields for the date, link, platform, notes and optional screenshot.]({{ '/pages/images/marketing-form.png' | relative_url }})]({{ '/pages/images/marketing-form.png' | relative_url }})

### Marketing traffic

[![Post markers overlaid on the traffic curve for the selected period.]({{ '/pages/images/marketing-metrics-traffic.png' | relative_url }})]({{ '/pages/images/marketing-metrics-traffic.png' | relative_url }})

### Marketing log

[![Journal entries with links, notes and an attached screenshot.]({{ '/pages/images/marketing-metrics-log.png' | relative_url }})]({{ '/pages/images/marketing-metrics-log.png' | relative_url }})

## Visitor log

Inspect individual visits and compare them with the [collected fields]({{ '/pages/collected-data/' | relative_url }}).

[![Visitor records with detailed browser, request and location columns.]({{ '/pages/images/visitor-log.png' | relative_url }})]({{ '/pages/images/visitor-log.png' | relative_url }})

## Bot filtering

The screenshot below shows the earlier **Exclude bots** checkbox. Current reports offer **None**, **Basic Bots** and **IsoForest+**. [Compare the three filters]({{ '/pages/isoforest/' | relative_url }}).

[![Earlier date range controls and Exclude bots checkbox.]({{ '/pages/images/exclude-bots.png' | relative_url }})]({{ '/pages/images/exclude-bots.png' | relative_url }})

The **Basic Bots** filter recognizes combinations of browser,
platform, screen, memory, touch, and referrer signals associated with automation.
These include phone renderers, desktop/iPhone platform mismatches, oversized
renderer viewports, and Facebook preview profiles. Matching new visits are
flagged during collection; the report filter also checks historical visits whose
stored bot flag is false or missing. Recorded visits remain available with filtering set to **None**. These per-visit rules do not use IP addresses or countries.

Collection also checks each site's recent Windows/Chrome traffic for coordinated
page sweeps with rotating identities. Within 48 hours, detection requires at least
12 visitor IDs on different IP addresses, 12 distinct content pages without repeat
content visits, six homepage-to-content pairs lasting 2–8 seconds, and a run of
eight regularly spaced sessions covering at least 80% of the identities.
Intervals may span one to four cadence ticks, with 8% timing variation allowed.
Ticks range from one minute to four hours. Evidence is kept separate by site and origin. Browser
versions, memory sizes, countries, and particular IP addresses are not blocklists.

This is a conservative behavioral heuristic, not proof of an operator's identity.
It needs enough traffic before recognizing a campaign; unrelated short visits
with the same behavior can be indistinguishable. Visitors with more than two
recorded hits, slower navigation pairs, or external referrals are left alone.
Detected page views receive the stored bot flag and
remain available with filtering set to **None**. Collection logs the number of
new classifications. A later classification does not remove that flag.

To preview a historical scan, run the following from the application environment
with its database credentials supplied by BMOps.

```sh
python3 -m mycount.activity.DetectCrawlCampaigns --site kb
```

Add `--apply` to persist the reviewed classifications. The preview is read-only;
historical scans use rolling 48-hour windows and leave other sites alone.

---

[Documentation index]({{ '/' | relative_url }})
