"""Check the tables needed by the complete application without reading visitor rows."""

from mycount.interface.DbMgr import DbMgr


class SchemaDb:
    def __init__(self, db: DbMgr) -> None:
        self._db = db

    def verify(self) -> None:
        for table in ("pages", "page_views", "page_view_languages", "marketing_posts",
                      "isoforest_runs", "isoforest_observations", "isoforest_observation_visits"):
            self._db.query(f"SELECT 1 FROM {table} LIMIT 0")
