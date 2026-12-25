"""Database mechanics without a running MariaDB server."""

from pathlib import Path
import ssl
import tempfile
import unittest
from unittest.mock import patch

import pymysql

from mycount.interface.DbMgr import DbMgr
from mycount.interface.Database import Database
from mycount.constants.DDbMgr import DDbMgr


class DbMgrTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(DDbMgr, "DIRECTORY", str(self.root)))
        (self.root / "catalog").write_bytes(b"bmdevmycount")
        (self.root / "resource_id").write_bytes(b"b" * 32)
        (self.root / "value").write_bytes(b"a" * 64)
        self.context = ssl.create_default_context()
        self.create = self.enterContext(patch("ssl.create_default_context", return_value=self.context))
        connector = patch("mycount.interface.DbMgr.pymysql.connect")
        self.connect = connector.start()
        self.addCleanup(connector.stop)
        self.connection = self.connect.return_value
        self.cursor = self.connection.cursor.return_value.__enter__.return_value
        self.db = Database.open()
        self.addCleanup(self.db.close)

    def test_connection_has_no_schema_side_effects(self):
        options = self.connect.call_args.kwargs
        self.assertEqual((options["host"], options["port"]), ("db.lab.osoyalce.com", 3306))
        self.assertEqual(options["database"], "bmdevmycount")
        self.assertEqual(options["user"], "app" + "b" * 32)
        self.assertEqual(options["collation"], "utf8mb4_unicode_ci")
        self.create.assert_called_once_with(cafile=str(self.root / "ca.pem"))
        self.assertIs(options["ssl"], self.context)
        self.assertTrue(self.context.check_hostname)
        self.assertEqual(self.context.verify_mode, ssl.CERT_REQUIRED)
        self.assertEqual(self.context.minimum_version, ssl.TLSVersion.TLSv1_3)
        self.assertFalse(options["ssl_disabled"])
        self.assertEqual(options["init_command"], "SET time_zone = '+00:00'")
        self.assertTrue(options["autocommit"])
        self.assertEqual(options["charset"], "utf8mb4")
        self.connection.cursor.assert_not_called()

    def test_only_analysis_waits_for_bulk_statement_responses(self):
        self.assertEqual(self.connect.call_args.kwargs["read_timeout"], 5)
        with Database.open(analysis=True):
            options = self.connect.call_args.kwargs
            self.assertEqual(options["read_timeout"], 120)
            self.assertEqual((options["connect_timeout"], options["write_timeout"]), (3, 5))
        with Database.open():
            self.assertEqual(self.connect.call_args.kwargs["read_timeout"], 5)

    def test_parameters_remain_bound_and_results_are_materialized(self):
        value = "quote'; DROP TABLE pages; --"
        self.cursor.execute.return_value = 1
        self.cursor.lastrowid = 42
        self.assertEqual(self.db.insert("INSERT INTO example(value) VALUES (%s)", (value,)), 42)
        self.cursor.execute.assert_called_once_with("INSERT INTO example(value) VALUES (%s)", (value,))
        self.cursor.fetchall.return_value = ({"value": value},)
        self.assertEqual(self.db.query("SELECT value FROM example"), [{"value": value}])
        self.assertEqual(self.connection.cursor.return_value.__exit__.call_count, 2)

    def test_success_commits_and_failure_rolls_back(self):
        with self.db.transaction():
            self.db.execute("SELECT 1")
        self.connection.commit.assert_called_once()
        self.connection.rollback.assert_not_called()
        error = pymysql.IntegrityError(1062, "duplicate")
        with self.assertRaises(pymysql.IntegrityError) as raised:
            with self.db.transaction():
                raise error
        self.assertIs(raised.exception, error)
        self.connection.rollback.assert_called_once()
        self.assertEqual(self.connection.commit.call_count, 1)

    def test_cancellation_rolls_back_and_cursor_errors_propagate(self):
        with self.assertRaises(KeyboardInterrupt):
            with self.db.transaction():
                raise KeyboardInterrupt()
        self.connection.rollback.assert_called_once()
        error = pymysql.ProgrammingError(1064, "invalid query")
        self.cursor.execute.side_effect = error
        with self.assertRaises(pymysql.ProgrammingError) as raised:
            self.db.query("invalid query")
        self.assertIs(raised.exception, error)
        self.connection.cursor.return_value.__exit__.assert_called_once()

    def test_read_only_transaction(self):
        with self.db.transaction(read_only=True):
            pass
        self.cursor.execute.assert_called_once_with("START TRANSACTION READ ONLY", ())
        self.connection.begin.assert_not_called()
        self.connection.commit.assert_called_once()

    def test_failed_rollback_preserves_original_error(self):
        error = pymysql.OperationalError(2013, "connection lost")
        self.connection.rollback.side_effect = pymysql.InterfaceError(0, "closed connection")
        with self.assertRaises(pymysql.OperationalError) as raised:
            with self.db.transaction():
                raise error
        self.assertIs(raised.exception, error)
        self.assertIn("rollback also failed", error.__notes__[0].lower())

    def test_production_and_foreign_catalogs(self):
        path = self.root / "catalog"
        path.write_bytes(b"bmprodmycount")
        with Database.open():
            self.assertEqual(self.connect.call_args.kwargs["database"], "bmprodmycount")
        self.connect.reset_mock()
        for other in (b"bmprodother", b"mycount", b"bmprodmycount ", b""):
            path.write_bytes(other)
            with self.assertRaises(ValueError):
                Database.open()
        self.connect.assert_not_called()

    def test_close_releases_connection(self):
        self.db.close()
        self.connection.close.assert_called_once()

    def test_missing_malformed_or_untrusted_delivery_cannot_fall_back(self):
        self.connect.reset_mock()
        for name in ("resource_id", "value", "catalog"):
            path = self.root / name
            original = path.read_bytes()
            path.write_bytes(original + b"\n")
            with self.assertRaises(ValueError):
                Database.open()
            path.unlink()
            with self.assertRaises(FileNotFoundError):
                Database.open()
            path.write_bytes(original)
        self.create.side_effect = ssl.SSLError("untrusted")
        with self.assertRaises(ssl.SSLError):
            Database.open()
        self.connect.assert_not_called()

    def test_canonical_manager_rejects_older_driver_and_matches_pin(self):
        base = Path(__file__).resolve().parents[1]
        self.assertEqual((base / "mycount/interface/DbMgr.py").read_bytes(),
                         (base / ".agents/skills/bmforge-db-server/assets/DbMgr.py").read_bytes())
        self.connect.reset_mock()
        with patch.object(pymysql, "VERSION", (1, 1, 2)), self.assertRaises(ValueError):
            Database.open()
        self.connect.assert_not_called()
