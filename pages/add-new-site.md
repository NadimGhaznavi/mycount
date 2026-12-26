---
title: "Add a site"
lang: en
locale: en-US
language_name: English
translation_key: mycount-add-new-site
permalink: /pages/add-new-site/
---

Each site needs a label for reports and an approved origin for browser requests. For example, this documentation site uses the label `mycount` and the origin `https://mycount.osoyalce.com`.

## Allow the site origin

Add the exact origin (scheme, hostname and any nonstandard port) to `DMyCount.ORIGINS` in [DMyCount.py](https://github.com/NadimGhaznavi/mycount/blob/main/mycount/constants/DMyCount.py). Omit the path and trailing slash. Deploy the updated collector before testing the site.

For a native installation, restart the services after updating the installed file.

```sh
cd /opt/prod/mycount
sudo ./scripts/restart.sh
```

## Configure GitHub Pages

For a site using [Bear & Moose](https://github.com/NadimGhaznavi/bmtheme), copy the following block from [MyCount’s configuration](https://github.com/NadimGhaznavi/mycount/blob/main/_config.yml) into your own `_config.yml`. Use your own collector URL and a stable, distinct site label.

```yaml
mycount:
  endpoint: "https://count.osoyalce.com/count"
  site: "mycount"
```

The theme loads the tracker once. Remove any manually added copy before you publish.

## Check a page view

Open the published page with the browser’s Network panel open. Look for one `POST /count` with your site label and a `204` response. A `403` means the collector rejected the origin. Compare the browser’s Origin header with the deployed list.

In [MyCount Control]({{ '/pages/gallery/' | relative_url }}#map-page), select the site and a date range that includes today. If the visit is missing, check the [traffic filters]({{ '/pages/isoforest/' | relative_url }}).

---

[Documentation index]({{ '/' | relative_url }})
