---
title: "What MyCount collects"
lang: en
locale: en-US
language_name: English
translation_key: mycount-collected-data
permalink: /pages/collected-data/
---

The browser sends a page view, the collector checks the request and BMGeoIP supplies location details for public IP addresses. Browser support and location coverage vary. Older visits may lack newer fields.

The last three columns show where each value goes and how MyCount uses it. A dash means the field is not stored. Missing optional values are `NULL`. MyCount preserves reported values of zero and false.

## Browser data

| Source | Source Details | Table | Column | Details |
| --- | --- | --- | --- | --- |
| Browser | Date.getTimezoneOffset() | `page_views` | `timezone_offset` | UTC minus local time, in minutes. |
| Browser | devicePixelRatio | `page_views` | `pixel_ratio` | Device pixel ratio. |
| Browser | document.referrer | `page_views` | `referrer` | Full HTTP(S) referrer exposed by the browser, including any available path, query, and fragment. Browser referrer policy may limit it; empty becomes NULL. |
| Browser | innerHeight | `page_views` | `viewport_height` | Viewport height. |
| Browser | innerWidth | `page_views` | `viewport_width` | Viewport width. |
| Browser | Intl.DateTimeFormat().resolvedOptions().timeZone | `page_views` | `browser_timezone` | Browser timezone name; distinct from GeoIP timezone. |
| Browser | location.hash | — | — | Page fragment is available in the browser but excluded from the payload. |
| Browser | location.origin + location.pathname | `pages` | `url` | Required page origin and path; validated against the configured request origin. |
| Browser | location.search | `page_views` | `search` | Exact query string, including the leading ?. Empty string means no query; NULL means not supplied by an older client or historical visit. Stored separately from the page URL. |
| Browser | matchMedia(prefers-color-scheme) | `page_views` | `color_scheme` | Dark, light, or no-preference. |
| Browser | matchMedia(prefers-reduced-motion) | `page_views` | `reduced_motion` | Reduced-motion preference. |
| Browser | navigator.connection.downlink | `page_views` | `connection_downlink` | Estimated downlink in Mbps. |
| Browser | navigator.connection.effectiveType | `page_views` | `connection_effective_type` | Estimated connection class. |
| Browser | navigator.connection.rtt | `page_views` | `connection_rtt` | Estimated round-trip time in milliseconds. |
| Browser | navigator.connection.saveData | `page_views` | `save_data` | Reduced-data preference. |
| Browser | navigator.cookieEnabled | `page_views` | `cookie_enabled` | Whether cookies are enabled; no cookie contents collected. |
| Browser | navigator.deviceMemory | `page_views` | `device_memory` | Approximate reported device memory in GB. |
| Browser | navigator.doNotTrack | `page_views` | `do_not_track` | Recognized Do Not Track value; recorded without disabling collection. |
| Browser | navigator.globalPrivacyControl | `page_views` | `global_privacy_control` | Privacy preference flag; recorded without disabling collection. |
| Browser | navigator.hardwareConcurrency | `page_views` | `hardware_concurrency` | Reported logical processor count. |
| Browser | navigator.languages | `page_view_languages` | `language_tag`, `preference_order` | Preferred language tags in browser-supplied preference order; the list may be empty. |
| Browser | navigator.maxTouchPoints | `page_views` | `max_touch_points` | Maximum simultaneous touch points. |
| Browser | navigator.onLine | `page_views` | `online` | Reported online status. |
| Browser | navigator.pdfViewerEnabled | `page_views` | `pdf_viewer_enabled` | Built-in PDF viewer support. |
| Browser | navigator.platform | `page_views` | `platform` | Reported platform. |
| Browser | navigator.userAgent | `page_views` | `user_agent` | User-agent string supplied in the payload. Empty strings become NULL. |
| Browser | navigator.vendor | `page_views` | `vendor` | Reported browser vendor. |
| Browser | navigator.webdriver | `page_views` | `webdriver` | Reported automation flag. |
| Browser | performance navigation entry.type | `page_views` | `navigation_type` | Navigation type, such as navigate, reload, or back_forward. |
| Browser | screen.availHeight | `page_views` | `available_height` | Available screen height. |
| Browser | screen.availWidth | `page_views` | `available_width` | Available screen width. |
| Browser | screen.colorDepth | `page_views` | `color_depth` | Screen color depth. |
| Browser | screen.height | `page_views` | `screen_height` | Screen height. |
| Browser | screen.pixelDepth | `page_views` | `pixel_depth` | Screen pixel depth. |
| Browser | screen.width | `page_views` | `screen_width` | Screen width. |

## Request headers and address

| Source | Source Details | Table | Column | Details |
| --- | --- | --- | --- | --- |
| Request | Connection or trusted proxy header | `page_views` | `ip_address` | Full IPv4 or IPv6 address used for GeoIP lookup. Historical visits remain NULL; no hash is generated. |
| Request | Origin header | — | — | Checked against configured sites and the page URL; not stored as a separate field. |

## Location lookup

| Source | Source Details | Table | Column | Details |
| --- | --- | --- | --- | --- |
| BMGeoIP | accuracy | — | — | Provider accuracy text; not retained or interpreted by MyCount. |
| BMGeoIP | city | `page_views` | `city_name` | City name; empty values become NULL. Copied into new visits as a nullable location snapshot; later dataset refreshes do not change historical visits. |
| BMGeoIP | continent | — | — | Returned by BMGeoIP; not retained by MyCount. |
| BMGeoIP | country | `page_views` | `country_name` | Full provider country name; empty becomes NULL. Copied into new visits as a location snapshot. Existing records are backfilled from recognized ISO country codes without replacing stored names. |
| BMGeoIP | country_code | `page_views` | `country_code` | Two-character country code; empty values become NULL. Copied into new visits as a nullable location snapshot; later dataset refreshes do not change historical visits. |
| BMGeoIP | end_ip | — | — | Inclusive provider range end; used to select a match, not retained. |
| BMGeoIP | ip_version | — | — | Provider IP family text; validated, not retained. |
| BMGeoIP | latitude | `page_views` | `latitude` | Approximate GeoIP latitude in degrees (-90 to 90); missing values remain NULL. Copied into new visits when available; historical visits are unchanged. |
| BMGeoIP | longitude | `page_views` | `longitude` | Approximate GeoIP longitude in degrees (-180 to 180); missing values remain NULL. Copied into new visits when available; historical visits are unchanged. |
| BMGeoIP | source | — | — | Provider source text; not retained by MyCount. |
| BMGeoIP | start_ip | — | — | Inclusive provider range start; used to select a match, not retained. |
| BMGeoIP | state | `page_views` | `region_name` | State/region name; empty values become NULL. Copied into new visits as a nullable location snapshot; later dataset refreshes do not change historical visits. |
| BMGeoIP | timezone | `page_views` | `timezone` | GeoIP timezone, stored separately from the browser timezone in browser_timezone. Empty values become NULL. Copied into new visits; historical visits are unchanged. |
| BMGeoIP | zip | `page_views` | `zip` | GeoIP ZIP/postal code, stored as text to preserve leading zeros. Empty values become NULL. Copied into new visits; historical visits are unchanged. |

---

[Documentation index]({{ '/' | relative_url }})
