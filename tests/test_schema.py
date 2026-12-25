"""Operator-only schema failures stay visible."""
import unittest
from unittest.mock import MagicMock

import pymysql

from mycount.activity.VisitorSchema import VisitorSchema
from mycount.interface.DbMgr import DbMgr


class SchemaTests(unittest.TestCase):
    def test_schema_failure_is_not_suppressed(self):
        db = MagicMock(spec=DbMgr)
        error = pymysql.OperationalError(1142, "permission denied")
        db.execute.side_effect = error
        with self.assertRaises(pymysql.OperationalError) as raised:
            VisitorSchema(db).apply()
        self.assertIs(raised.exception, error)
        db.transaction.assert_not_called()
