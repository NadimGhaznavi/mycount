"""Visitor table rendering, filters, pagination, and HTTP error handling."""

from datetime import datetime
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from threading import Thread
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
import unittest

import pymysql

from mycount.activity.ReadReports import ReadReports
from mycount.constants.DVisitors import DVisitors
from mycount.entity.Report import Report
from mycount.interface.ReportQuery import ReportQuery
from mycount.interface.VisitorsQuery import VisitorsQuery
from mycount.server.ControlHandler import ControlHandler
from mycount.server.ControlPages import ControlPages


class VisitorsTests(unittest.TestCase):
    def test_client_fields_render_and_filter_individually_with_numeric_sorting(self):
        row = dict.fromkeys(name for name, _ in DVisitors.COLUMNS)
        row.update(received_at=datetime(2026, 11, 12), page_view_id=10,
                   browser_timezone='Asia/Shanghai', timezone='Europe/London',
                   viewport_width=1214, timezone_offset=-480, webdriver=0,
                   connection_downlink=7.85, vendor='<vendor>')
        report = Report(ReportQuery.resolve({}), [], None, recent=[row],
                        older=(row['received_at'], row['page_view_id']))
        filters = {'browser_timezone': 'Asia/Shanghai', 'webdriver': '0'}
        body = ControlPages().visitors(report, filters).decode()
        self.assertIn('name="browser_timezone" value="Asia/Shanghai"', body)
        self.assertIn('name="webdriver" value="0"', body)
        self.assertNotIn('name="client_details"', body)
        self.assertIn('<td>Asia/Shanghai</td>', body)
        self.assertIn('<td>Europe/London</td>', body)
        self.assertIn('<td>&lt;vendor&gt;</td>', body)
        for value in ('1214', '-480', '0', '7.85'):
            self.assertIn(f'<td data-sort-number="{value}">{value}</td>', body)
        self.assertIn('<td data-sort-number="">—</td>', body)
        query = parse_qs(urlsplit(VisitorsQuery.link(filters, report.older)).query)
        self.assertEqual(VisitorsQuery.filters(query), filters)
        self.assertEqual(ReportQuery.resolve(query).before, report.older)
        reference = ControlPages().reference().decode()
        self.assertIn('<td><code>browser_timezone</code></td>', reference)
        self.assertNotIn('<td><code>client_details</code></td>', reference)

    def test_languages_follow_city_and_preserve_filter_in_pagination(self):
        row = dict.fromkeys(name for name, _ in DVisitors.COLUMNS)
        row.update(received_at=datetime(2026, 10, 9, 12), page_view_id=10,
                   city_name='Toronto', languages='fr, en-CA, en')
        report = Report(ReportQuery.resolve({}), [], None, recent=[row],
                        older=(row['received_at'], row['page_view_id']))
        filters = {'languages': 'en-CA'}
        body = ControlPages().visitors(report, filters).decode()
        self.assertIn('<th scope="col">City</th><th scope="col">Languages</th>', body)
        self.assertIn('<td>Toronto</td><td>fr, en-CA, en</td>', body)
        self.assertIn('name="languages" value="en-CA" aria-label="Filter Languages"', body)
        query = parse_qs(urlsplit(VisitorsQuery.link(filters, report.older)).query)
        self.assertEqual(VisitorsQuery.filters(query), filters)
        self.assertEqual(ReportQuery.resolve(query).before, report.older)

    def test_table_has_filter_row_and_escapes_records_and_filters(self):
        row = dict.fromkeys(name for name, _ in DVisitors.COLUMNS)
        row.update(received_at=datetime(2026, 10, 9, 12), site='<script>bad</script>',
                   url='https://example.com/', is_bot=0, visitor_id='AB' * 16)
        report = Report(ReportQuery.resolve({}), [], None, recent=[row],
                        older=(row['received_at'], 10))
        filters = {'site': '<script>bad</script>'}
        body = ControlPages().visitors(report, filters).decode()
        self.assertEqual(body.count('<table '), 1)
        self.assertEqual(body.count('<input type="text"'), len(DVisitors.COLUMNS))
        headings, filter_row = body.split('<thead>')[1].split('</thead>')[0].split('</tr>')[:2]
        self.assertIn('Received at (UTC)', headings)
        self.assertIn('aria-label="Filter Site"', filter_row)
        self.assertIn('&lt;script&gt;bad&lt;/script&gt;', body)
        self.assertNotIn('<script>bad</script>', body)
        self.assertIn('2026-10-09 12:00:00', body)
        self.assertIn('<td data-sort-number="0">0</td>', body)
        self.assertIn('<td>—</td>', body)
        navigation = ControlPages().reference().decode()
        self.assertIn('href="/visitors"', navigation)
        navigation = ControlPages().marketing(Report(report.options, [], None)).decode()
        self.assertLess(navigation.index('href="/visitors"'), navigation.index('href="/reference"'))
        query = parse_qs(urlsplit(VisitorsQuery.link(filters, report.older)).query)
        self.assertEqual(VisitorsQuery.filters(query), filters)
        report_query = {key: value for key, value in query.items() if key != 'site'}
        self.assertEqual(ReportQuery.resolve(report_query).before, report.older)
        self.assertTrue(ReportQuery.resolve(report_query).exclude_bots)
        query = parse_qs(urlsplit(VisitorsQuery.link(filters, report.older, filter_mode='none')).query)
        report_query = {key: value for key, value in query.items() if key != 'site'}
        self.assertFalse(ReportQuery.resolve(report_query).exclude_bots)
        self.assertEqual(VisitorsQuery.filters(query), filters)
        self.assertEqual(ReportQuery.resolve(report_query).before, report.older)
        with self.assertRaises(ValueError):
            VisitorsQuery.filters({'site': ['one', 'two']})

    @patch('mycount.activity.ReadReports.Database.open')
    def test_snapshot_bounds_rows_and_closes_connection_on_failure(self, factory):
        timestamp = datetime(2026, 10, 9)
        factory.return_value.query.side_effect = [
            [],
            [dict(received_at=timestamp, page_view_id=index)
             for index in range(DVisitors.PAGE_SIZE + 1, 0, -1)],
            [dict(first_visit_at=timestamp)],
        ]
        report = ReadReports().visitors(ReportQuery.resolve({}), {'site': 'example'})
        self.assertEqual(len(report.recent), DVisitors.PAGE_SIZE)
        self.assertEqual(report.older, (timestamp, 2))
        factory.return_value.transaction.assert_called_once_with(read_only=True)
        factory.return_value.close.assert_called_once()
        factory.reset_mock()
        factory.return_value.query.side_effect = pymysql.OperationalError('offline')
        with self.assertRaises(pymysql.OperationalError):
            ReadReports().visitors(ReportQuery.resolve({}), {})
        factory.return_value.close.assert_called_once()
        factory.return_value.transaction.return_value.__exit__.assert_called_once()

    @patch('mycount.activity.ReadReports.Database.open')
    def test_http_filters_validation_empty_and_database_error(self, factory):
        server = ThreadingHTTPServer(('127.0.0.1', 0), ControlHandler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        connection = HTTPConnection(*server.server_address, timeout=5)
        try:
            factory.return_value.query.side_effect = [[], [dict(first_visit_at=None)]]
            connection.request('GET', '/visitors?exclude_bots=0&site=50%25_%3D&is_bot=0')
            response = connection.getresponse()
            self.assertEqual(response.status, 200)
            self.assertIn(b'No visits match the current filters.', response.read())
            parameters = factory.return_value.query.call_args_list[0].args[1]
            self.assertEqual(parameters, ('%50=%=_==%', '%0%', DVisitors.PAGE_SIZE + 1))
            for mode, query in [('isoforest_plus', ''), ('none', '?exclude_bots=0'),
                                ('basic', '?exclude_bots=0&exclude_bots=1')]:
                factory.reset_mock()
                factory.return_value.query.side_effect = [[], [dict(first_visit_at=None)]]
                if mode == 'isoforest_plus':
                    factory.return_value.query.side_effect = [[], [], [dict(first_visit_at=None)]]
                connection.request('GET', '/visitors' + query)
                response = connection.getresponse()
                self.assertEqual(response.status, 200)
                body = response.read()
                self.assertIn(f'value="{mode}" selected'.encode(), body)
                self.assertIn(f'filter={mode}'.encode(), body)
                record_call = 1 if mode == 'isoforest_plus' else 0
                sql = factory.return_value.query.call_args_list[record_call].args[0]
                self.assertEqual('NOT (COALESCE(v.is_bot, 0) = 1' in sql, mode != 'none')
            for path in ('/visitors?before=bad', '/visitors?site=one&site=two',
                         '/visitors?exclude_bots=bad'):
                connection.request('GET', path)
                response = connection.getresponse()
                self.assertEqual(response.status, 400)
                response.read()
            factory.return_value.query.side_effect = pymysql.OperationalError('private details')
            with self.assertLogs(level='ERROR'):
                connection.request('GET', '/visitors?site=example')
                response = connection.getresponse()
                self.assertEqual(response.status, 503)
                body = response.read()
            self.assertIn(b'Visitor records unavailable.', body)
            self.assertIn(b'value="example"', body)
            self.assertNotIn(b'private details', body)
        finally:
            connection.close()
            server.shutdown()
            server.server_close()
            thread.join()
