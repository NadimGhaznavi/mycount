"""Verify control HTTP responses and deployed presentation assets."""

from datetime import date, datetime
from unittest.mock import patch

import pymysql

from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from textwrap import dedent
from threading import Thread
import unittest

from mycount.server.ControlHandler import ControlHandler
from mycount.server.ControlPages import ControlPages
from mycount.activity.DeploymentImpact import DeploymentImpact
from mycount.constants.DDeployment import DDeployment
from mycount.constants.DMyCount import DMyCount
from mycount.interface.DeploymentFiles import DeploymentFiles
from mycount.interface.ReleaseFiles import ReleaseFiles
from mycount.entity.Report import Report
from mycount.entity.ReportOptions import ReportOptions


class ControlServerTests(unittest.TestCase):
    def test_all_traffic_uses_daily_aggregates_and_follows_the_tables(self):
        recent = [
            {"received_at": datetime(2026, 9, 27, 3, 30), "country_code": None,
             "city_name": None, "url": "https://one.example/"},
            {"received_at": datetime(2026, 9, 27, 4, 30), "country_code": None,
             "city_name": None, "url": "https://two.example/"},
        ]
        body = ControlPages().render(Report(ReportOptions(date(2026, 9, 27), date(2026, 9, 27), "UTC"), [{"day": "2026-09-27", "page_views": 2}], None, recent=recent)).decode()
        panels = body.split('<details class="metric-panel"')[1:]
        self.assertEqual(len(panels), 9)
        for panel in panels:
            summary = panel.split('</summary>', 1)[0]
            expanded = any(title in summary for title in (
                'Recent Visits', 'Referrers', 'Visits by Site Chart', 'All Traffic'))
            self.assertEqual(panel.startswith(' open>'), expanded, summary)
        self.assertGreater(body.index('<section class="traffic-chart"'), body.rindex('</table>'))
        self.assertIn('>All Traffic</h2>', body)
        self.assertIn('const daily = [{"day": "2026-09-27", "page_views": 2}]', body)
        self.assertIn("Plotly.newPlot('all-traffic'", body)
        empty = ControlPages().render(Report(ReportOptions(date(2026, 9, 27), date(2026, 9, 27), "UTC"), [], None)).decode()
        chart = empty.split('<section class="traffic-chart"', 1)[1].split('</section>', 1)[0]
        self.assertIn('No visits match the current filters.', chart)
        self.assertNotIn('cdn.plot.ly', empty)

    def test_counting_since_uses_first_visit_date_and_hides_when_unknown(self):
        pages = ControlPages()
        first = datetime(2025, 2, 3, 1, 30)
        for body in (pages.render(Report(ReportOptions(date(2026, 9, 27), date(2026, 9, 27), "UTC"), [], first)), pages.reference(first)):
            self.assertIn(b'Counting since <time datetime="2025-02-03T01:30:00+00:00" data-local-time="long-date">February 3, 2025</time>', body)
            self.assertNotIn(b'September XX', body)
        for body in (pages.render(Report(ReportOptions(date(2026, 9, 27), date(2026, 9, 27), "UTC"), [], None)), pages.reference()):
            self.assertNotIn(b'Counting since', body)

    def test_country_pie_combines_cities_and_preserves_unknown_visits(self):
        locations = [
            {"country_name": "Canada", "country_code": "CA", "region_name": "Ontario", "city_name": "Toronto", "page_views": 2},
            {"country_name": "Canada", "country_code": "CA", "region_name": "Quebec", "city_name": "Montreal", "page_views": 4},
            {"country_name": "<Country>", "country_code": "US", "region_name": None, "city_name": None, "page_views": 3},
            {"country_name": None, "country_code": None, "region_name": None, "city_name": None, "page_views": 1},
        ]
        body = ControlPages().render(Report(ReportOptions(date(2026, 9, 27), date(2026, 9, 27), "UTC"), [], None, locations=locations)).decode()
        chart = body.split('<section class="country-chart"', 1)[1].split('</section>', 1)[0]
        self.assertIn('>Visits by Country Chart</h2>', chart)
        self.assertIn('>Canada</span><span class="country-value">6 (60.0%)', chart)
        self.assertIn('>&lt;Country&gt;</span><span class="country-value">3 (30.0%)', chart)
        self.assertIn('>Unknown</span><span class="country-value">1 (10.0%)', chart)
        self.assertIn("drawPie('country-pie'", body)
        self.assertIn('[6, 3, 1]', body)
        self.assertNotIn('Toronto', chart)
        single = ControlPages().render(Report(ReportOptions(date(2026, 9, 27), date(2026, 9, 27), "UTC"), [], None, locations=locations[:1]))
        self.assertIn(b"drawPie('country-pie'", single)
        self.assertIn(b'2 (100.0%)', single)
        empty = ControlPages().render(Report(ReportOptions(date(2026, 9, 27), date(2026, 9, 27), "UTC"), [], None)).decode().split('<section class="country-chart"', 1)[1]
        self.assertIn('No visits match the current filters.', empty)
        self.assertNotIn('conic-gradient(', empty)

    def test_language_pie_preserves_tags_counts_and_unknown_preferences(self):
        options = ReportOptions(date(2026, 9, 27), date(2026, 9, 27), "UTC")
        languages = [dict(language_tag='en-CA', page_views=6),
                     dict(language_tag='fr', page_views=3),
                     dict(language_tag=None, page_views=1)]
        body = ControlPages().render(Report(options, [], None, languages=languages)).decode()
        chart = body.split('aria-labelledby="language-chart-title"', 1)[1].split('</section>', 1)[0]
        self.assertIn('>Visits by Language</h2>', chart)
        self.assertIn('>English (Canada)</span><span class="country-value">6 (60.0%)', chart)
        self.assertIn('>French</span><span class="country-value">3 (30.0%)', chart)
        self.assertIn('>Unknown</span><span class="country-value">1 (10.0%)', chart)
        self.assertIn("drawPie('language-pie', [\"English (Canada)\", \"French\", \"Unknown\"]", body)
        self.assertEqual(body.count('src="https://cdn.plot.ly/'), 1)
        empty = ControlPages().render(Report(options, [], None)).decode()
        chart = empty.split('aria-labelledby="language-chart-title"', 1)[1].split('</section>', 1)[0]
        self.assertIn('No visits match the current filters.', chart)
        self.assertNotIn("drawPie('language-pie'", empty)

    def test_language_labels_keep_regions_separate_and_escape_unrecognized_tags(self):
        options = ReportOptions(date(2026, 9, 27), date(2026, 9, 27), "UTC")
        languages = [dict(language_tag=tag, page_views=1)
                     for tag in ('en-US', 'fr-CA', 'EN-ca', 'eng', 'zh-Hant', 'zz', 'en-ZZ', 'en-x-private', '<tag>')]
        body = ControlPages().render(Report(options, [], None, languages=languages)).decode()
        for label in ('English (United States)', 'French (Canada)', 'English (Canada)',
                      'English', 'Chinese (Han (Traditional variant))', 'zz', 'en-ZZ', 'en-x-private', '&lt;tag&gt;'):
            self.assertIn(f'>{label}</span><span class="country-value">1 (11.1%)', body)
        self.assertIn('[1, 1, 1, 1, 1, 1, 1, 1, 1]', body)
        self.assertNotIn('><tag></span>', body)

    def test_site_pie_uses_site_totals_and_escapes_legend_names(self):
        sites = [
            {"site": "<one>", "page_views": 3, "last_visited": datetime(2026, 9, 27)},
            {"site": "two.example", "page_views": 1, "last_visited": datetime(2026, 9, 27)},
        ]
        pages = [{**site, "url": f'https://{site["site"]}/'} for site in sites]
        body = ControlPages().render(Report(ReportOptions(date(2026, 9, 27), date(2026, 9, 27), "UTC"), [], None, sites=sites, pages=pages)).decode()
        chart = body.split('<section class="site-chart"', 1)[1].split('</section>', 1)[0]
        self.assertIn('>Visits by Site Chart</h2>', chart)
        self.assertIn('&lt;one&gt; - 3 (75%)</span>', chart)
        self.assertIn('two.example - 1 (25%)</span>', chart)
        self.assertIn("drawPie('site-pie'", body)
        self.assertIn('[3, 1]', body)
        self.assertEqual(body.count('src="https://cdn.plot.ly/'), 1)

    @patch("mycount.activity.ReadReports.Database.open")
    def test_banner_health_and_missing_page(self, factory):
        factory.return_value.query.side_effect = [
            [],
            [{"first_visit_at": datetime(2026, 9, 23, 12)}],
            [{"site": "<example>", "page_views": 12, "last_visited": datetime(2026, 9, 27, 15, 5)}],
            [{"site": "<example>", "url": "https://example.com/<page>", "page_views": 12,
              "last_visited": datetime(2026, 9, 27, 15, 5)}],
            [{"country_name": "Canada", "country_code": "CA", "region_name": "Ontario", "city_name": "<city>", "page_views": 9},
             {"country_name": None, "country_code": "", "region_name": None, "city_name": None, "page_views": 3}],
            [{"received_at": datetime(2026, 9, 27, 15, 5), "country_code": "CA", "city_name": "Hamilton", "url": "https://example.com/<recent>"}],
            [{"referrer_host": "<referrer>", "page_views": 8},
             {"referrer_host": None, "page_views": 4}],
            [{"language_tag": "en-CA", "page_views": 12}],
            [{"day": "2026-09-27", "page_views": 12}],
            [{"site": "<example>"}],
        ]
        with ThreadingHTTPServer(("127.0.0.1", 0), ControlHandler) as server:
            thread = Thread(target=server.serve_forever)
            thread.start()
            try:
                connection = HTTPConnection("127.0.0.1", server.server_port, timeout=5)
                try:
                    connection.request("GET", "/metrics")
                    response = connection.getresponse()
                    self.assertEqual(response.status, 200)
                    self.assertEqual(response.getheader("Content-Type"), "text/html; charset=utf-8")
                    body = response.read()
                    self.assertIn(b"MyCount <span>Metrics</span>", body)
                    self.assertIn(b"&lt;example&gt;", body)
                    self.assertIn(b">12</td>", body)
                    self.assertIn(b'2026-09-27T15:05:00+00:00', body)
                    self.assertIn(b"Last refreshed:", body)
                    self.assertIn(b'data-local-time="long-date">September 23, 2026</time>', body)
                    self.assertIn(b'name="start" value="2026-09-23"', body)
                    self.assertIn(b'https://example.com/&lt;page&gt;', body)
                    self.assertIn(b'aria-expanded="false"', body)
                    self.assertIn(b'aria-controls="site-pages-1"', body)
                    self.assertIn(b'class="site-pages" hidden', body)
                    self.assertIn(b'<span>Recent Visits</span><nav aria-label="Recent visit pages">', body)
                    self.assertIn(b'https://example.com/&lt;recent&gt;', body)
                    self.assertIn(b'data-local-time="date-only"', body)
                    self.assertIn(b'data-local-time="time-12"', body)
                    self.assertIn(b'<summary>Visits by Site Table</summary>', body)
                    self.assertIn(b'<summary>Visits by City Table</summary>', body)
                    referrers = body.split(b'<table aria-label="Referrers">', 1)[1].split(b'</table>', 1)[0]
                    self.assertIn(b'<summary>Referrers</summary>', body)
                    self.assertIn(b'<td>&lt;referrer&gt;</td><td class="visits">8</td>', referrers)
                    self.assertIn(b'<td>Direct / Unknown</td><td class="visits">4</td>', referrers)
                    self.assertIn(b'<tfoot><tr><th scope="row">Total:</th><td class="visits">12</td>', referrers)
                    self.assertIn(b'&lt;city&gt;', body)
                    self.assertIn(b'>State/Province</th>', body)
                    self.assertIn(b'<td>Ontario</td>', body)
                    self.assertIn('aria-label="Country: CA">🇨🇦</span> Canada</td>'.encode(), body)
                    self.assertNotIn(b'>Continent</th>', body)
                    self.assertEqual(body.count(b'<td>---</td>'), 2)
                    self.assertIn(b'<td data-sort-value="---">---</td>', body)
                    self.assertIn(b'>9</td>', body)
                    self.assertIn(b'>3</td>', body)
                    factory.return_value.transaction.assert_called_once_with(read_only=True)
                    factory.return_value.close.assert_called_once()
                    self.assertIn(b'value="isoforest_plus" selected>IsoForest+</option>', body)
                    for call in factory.return_value.query.call_args_list[2:-1]:
                        self.assertIn('AND NOT (COALESCE(v.is_bot, 0) = 1', call.args[0])
                        self.assertIn('mycount_smoke_', call.args[1])
                    first_visit_call = factory.return_value.query.call_args_list[1]
                    self.assertIn('mycount_smoke_', first_visit_call.args[1])
                    self.assertNotIn('Bytespider', first_visit_call.args[1])
                    for query, excluded in [('exclude_bots=0', False), ('exclude_bots=0&exclude_bots=1', True)]:
                        factory.reset_mock()
                        factory.return_value.query.side_effect = [[{"first_visit_at": datetime(2026, 9, 23, 12)}], [], [], [], [], [], [], [], []]
                        connection.request("GET", "/metrics?" + query)
                        response = connection.getresponse()
                        self.assertEqual(response.status, 200)
                        filtered = response.read()
                        self.assertEqual(b'value="basic" selected' in filtered, excluded)
                        self.assertEqual(filtered.count(b'class="visits">0</td>'), 3)
                        self.assertIn(b'<summary>Referrers</summary>', filtered)
                        self.assertIn(b'data-local-time="long-date">September 23, 2026</time>', filtered)
                        for call in factory.return_value.query.call_args_list[1:-1]:
                            self.assertEqual('AND NOT (COALESCE(v.is_bot, 0) = 1' in call.args[0], excluded)
                            self.assertIn('mycount_smoke_', call.args[1])
                    factory.reset_mock()
                    factory.return_value.query.side_effect = [[{"first_visit_at": datetime(2026, 9, 23, 12)}]]
                    connection.request("GET", "/reference")
                    response = connection.getresponse()
                    self.assertEqual(response.status, 200)
                    reference = response.read()
                    self.assertIn(b'<h1>Data Sources</h1>', reference)
                    self.assertIn(b'Optional browser details', reference)
                    self.assertIn(b'<code>global_privacy_control</code>', reference)
                    self.assertEqual(reference.count(b'<table '), 1)
                    for heading in (b'Source', b'Source Details', b'Table', b'Column', b'Details'):
                        self.assertIn(b'<th scope="col">' + heading + b'</th>', reference)
                    self.assertIn(b'BMGeoIP</td><td>accuracy</td><td>---</td><td>---</td>', reference)
                    self.assertNotIn(b'href="/reference"', reference)
                    self.assertIn(b'<a href="/metrics">Metrics</a>', reference)
                    self.assertIn(b'<a href="/marketing">Marketing</a>', reference)
                    self.assertNotIn(b"document.querySelectorAll('table')", reference)
                    self.assertIn(b'data-local-time="long-date">September 23, 2026</time>', reference)
                    factory.return_value.close.assert_called_once()
                    factory.reset_mock()
                    factory.return_value.query.side_effect = [[], [], [], [{"first_visit_at": None}], []]
                    connection.request("GET", "/marketing")
                    response = connection.getresponse()
                    self.assertEqual(response.status, 200)
                    marketing = response.read()
                    self.assertIn(b'id="marketing-form"', marketing)
                    self.assertIn(b'<a href="/metrics">Metrics</a>', marketing)
                    self.assertIn(b'<a href="/reference">Reference</a>', marketing)
                    self.assertNotIn(b'href="/marketing"', marketing)
                    factory.return_value.close.assert_called_once()
                    factory.reset_mock()
                    connection.request("GET", "/health")
                    response = connection.getresponse()
                    self.assertEqual(response.status, 200)
                    self.assertEqual(json.loads(response.read()), {"status": "ok", "service": "mycount-control"})
                    factory.assert_not_called()
                    connection.request("GET", "/favicon.png")
                    response = connection.getresponse()
                    self.assertEqual(response.status, 200)
                    self.assertEqual(response.getheader("Content-Type"), "image/png")
                    self.assertEqual(response.read(), (Path(__file__).resolve().parents[1] / "mycount/server/assets/mycount.png").read_bytes())
                    factory.assert_not_called()
                    for path in ('/?start=bad', '/marketing?start=2026-01-01&end=2020-01-01', '/?timezone=Missing/Zone'):
                        connection.request("GET", path)
                        response = connection.getresponse()
                        self.assertEqual(response.status, 400)
                        response.read()
                    factory.assert_not_called()
                    factory.return_value.query.side_effect = pymysql.OperationalError("private details")
                    with self.assertLogs(level="ERROR"):
                        connection.request("GET", "/reference")
                        response = connection.getresponse()
                        self.assertEqual(response.status, 200)
                        reference = response.read()
                    self.assertIn(b'Optional browser details', reference)
                    self.assertNotIn(b'Counting since', reference)
                    self.assertNotIn(b'private details', reference)
                    factory.return_value.close.assert_called_once()
                    factory.reset_mock()
                    with self.assertLogs(level="ERROR"):
                        connection.request("GET", "/metrics")
                        response = connection.getresponse()
                        self.assertEqual(response.status, 503)
                        body = response.read()
                    self.assertIn(b"Site visits unavailable", body)
                    self.assertNotIn(b"private details", body)
                    factory.return_value.close.assert_called_once()
                    connection.request("GET", "/missing")
                    response = connection.getresponse()
                    self.assertEqual(response.status, 404)
                    response.read()
                finally:
                    connection.close()
            finally:
                server.shutdown()
                thread.join()

    def test_installed_entry_point_and_templates(self):
        root = Path(__file__).resolve().parents[1]
        with TemporaryDirectory() as directory:
            installed = Path(directory) / "installed"
            installed.mkdir()
            # Build current artifact metadata without invoking release scripts.
            source = Path(directory) / "source"
            source.mkdir()
            for folder in ("mycount", "deployment_tools"):
                (source / folder).symlink_to(root / folder, target_is_directory=True)
            impact = DeploymentImpact()
            ReleaseFiles(source).write({
                "releases": [{"version": DMyCount.VERSION, "targets": []}],
                "artifacts": {
                    name: {"digest": digest, "targets": sorted(impact.affected_targets(name))}
                    for name, digest in ReleaseFiles(root).snapshot().items()
                },
            })
            DeploymentFiles(source, installed).copy_application(frozenset({DDeployment.REPORT_SERVER}))
            self.assertFalse((installed / "pages").exists())
            result = subprocess.run(
                [sys.executable, "-B", "-m", "mycount.server.ControlServer", "--help"],
                cwd=installed, capture_output=True, text=True, check=True,
            )
            self.assertIn("--port", result.stdout)
            subprocess.run(
                [sys.executable, "-B", "-c",
                 dedent("""
                    from http.client import HTTPConnection
                    from http.server import ThreadingHTTPServer
                    from threading import Thread
                    from mycount.server.ControlHandler import ControlHandler
                    from mycount.server.ControlPages import ControlPages
                    from mycount.entity.Report import Report
                    from mycount.interface.ReportQuery import ReportQuery

                    report = Report(ReportQuery.resolve({}), [], None)
                    assert b'MyCount <span>Metrics</span>' in ControlPages().render(report)
                    assert b'Optional browser details' in ControlPages().reference()
                    assert b'L.map(' in ControlPages().visitor_map(report)
                    with ThreadingHTTPServer(('127.0.0.1', 0), ControlHandler) as server:
                        thread = Thread(target=server.handle_request, daemon=True)
                        thread.start()
                        connection = HTTPConnection('127.0.0.1', server.server_port, timeout=5)
                        try:
                            connection.request('GET', '/favicon.png')
                            response = connection.getresponse()
                            assert response.status == 200
                            assert response.getheader('Content-Type') == 'image/png'
                            image = response.read()
                            assert image.startswith(bytes([137, 80, 78, 71, 13, 10, 26, 10]))
                            assert image == ControlPages.favicon()
                        finally:
                            connection.close()
                            thread.join(timeout=5)
                    """)],
                cwd=installed, check=True,
            )
            DeploymentFiles(source, installed).copy_application(frozenset(DDeployment.TARGETS))
            result = subprocess.run(
                [sys.executable, "-B", "-m", "mycount.activity.RefreshCities", "--help"],
                cwd=installed, capture_output=True, text=True, check=True,
            )
            self.assertIn("--scheduled", result.stdout)
