"""Own report query selection, snapshot transactions, and connection lifetime."""

from dataclasses import replace
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from mycount.constants.DReports import DReports
from mycount.constants.DVisitors import DVisitors
from mycount.entity.Report import Report
from mycount.entity.ReportOptions import ReportOptions
from mycount.interface.Database import Database
from mycount.interface.DbMgr import DbMgr
from mycount.interface.MarketingDb import MarketingDb
from mycount.interface.VisitDb import VisitDb
from mycount.interface.CityLocations import CityLocations
from mycount.activity.ResolveVisitorLocations import ResolveVisitorLocations
from mycount.interface.IsoForestDb import IsoForestDb


class ReadReports:
    def metrics(self, options: ReportOptions, *, all_history: bool = False) -> Report:
        db = Database.open()
        try:
            with db.transaction(read_only=True):
                visits, isoforest_run = self._visits(db, options)
                first = visits.first_visit_at()
                if all_history:
                    options = self._history_options(options, first)
                days = options.day_ranges()
                filters = dict(site=options.site, exclude_bots=options.exclude_bots,
                               start=days[0][1], end=days[-1][2])
                sites = visits.totals_by_site(**filters)
                pages = visits.totals_by_page(**filters)
                locations = visits.totals_by_location(**filters)
                recent = visits.recent_visits(**filters, before=options.before, limit=DReports.PAGE_SIZE + 1)
                referrers = visits.totals_by_referrer(**filters)
                languages = visits.totals_by_language(**filters)
                daily = visits.daily_totals(days, exclude_bots=options.exclude_bots, site=options.site)
                available_sites = visits.available_sites()
            older = None
            if len(recent) > DReports.PAGE_SIZE:
                recent = recent[:DReports.PAGE_SIZE]
                older = (recent[-1]["received_at"], recent[-1]["page_view_id"])
            return Report(options, daily, first, sites=sites, pages=pages, locations=locations,
                          recent=recent, referrers=referrers, languages=languages, older=older,
                          available_sites=available_sites, isoforest_run=isoforest_run)
        finally:
            db.close()

    def visitors(self, options: ReportOptions, filters: dict[str, str]) -> Report:
        db = Database.open()
        try:
            with db.transaction(read_only=True):
                visits, isoforest_run = self._visits(db, options)
                rows = visits.visitor_records(filters, exclude_bots=options.exclude_bots,
                                              before=options.before, limit=DVisitors.PAGE_SIZE + 1)
                first = visits.first_visit_at()
            older = None
            if len(rows) > DVisitors.PAGE_SIZE:
                rows = rows[:DVisitors.PAGE_SIZE]
                older = (rows[-1]["received_at"], rows[-1]["page_view_id"])
            return Report(options, [], first, recent=rows, older=older, isoforest_run=isoforest_run)
        finally:
            db.close()

    def visitor_map(self, options: ReportOptions, *, all_history: bool = False) -> Report:
        db = Database.open()
        try:
            with db.transaction(read_only=True):
                visits, isoforest_run = self._visits(db, options)
                first = visits.first_visit_at()
                if all_history:
                    options = self._history_options(options, first)
                days = options.day_ranges()
                locations = visits.totals_by_coordinates(
                    exclude_bots=options.exclude_bots, start=days[0][1], end=days[-1][2],
                    site=options.site)
                available_sites = visits.available_sites()
        finally:
            db.close()
        mapped = ResolveVisitorLocations(CityLocations()).resolve(locations)
        return Report(options, [], first, locations=locations, map_locations=mapped,
                      available_sites=available_sites, isoforest_run=isoforest_run)

    @staticmethod
    def _history_options(options: ReportOptions, first: datetime | None) -> ReportOptions:
        start = (first.replace(tzinfo=timezone.utc).astimezone(ZoneInfo(options.timezone)).date()
                 if first is not None else options.end)
        return replace(options, start=min(start, options.end))

    def marketing(self, options: ReportOptions) -> Report:
        days = options.day_ranges()
        db = Database.open()
        try:
            with db.transaction(read_only=True):
                posts = MarketingDb(db).posts(start=days[0][1], end=days[-1][2])
                visits, isoforest_run = self._visits(db, options)
                daily = visits.daily_totals(days, exclude_bots=options.exclude_bots, site=options.site)
                first = visits.first_visit_at()
                available_sites = visits.available_sites()
            return Report(options, daily, first, posts=posts, available_sites=available_sites,
                          isoforest_run=isoforest_run)
        finally:
            db.close()

    def first_visit_at(self) -> datetime | None:
        db = Database.open()
        try:
            return VisitDb(db).first_visit_at()
        finally:
            db.close()

    @staticmethod
    def _visits(db: DbMgr, options: ReportOptions) -> tuple[VisitDb, dict[str, object] | None]:
        if not options.uses_isoforest:
            return VisitDb(db), None
        run = IsoForestDb(db).active_run()
        return VisitDb(db, isoforest_run_id=run["run_id"] if run is not None else None), run
