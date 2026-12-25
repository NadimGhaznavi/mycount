"""Open a worker-local connection from BMOps delivery for the enrolled MyCount environment."""

import logging
from pathlib import Path
import re

import pymysql

from mycount.constants.DDbMgr import DDbMgr
from mycount.interface.DbMgr import DbMgr


class Database:
    @staticmethod
    def open(*, analysis: bool = False) -> DbMgr:
        directory = Path(DDbMgr.DIRECTORY)
        catalog = (directory / "catalog").read_bytes().decode("ascii")
        if catalog not in (DDbMgr.DEVELOPMENT, DDbMgr.PRODUCTION):
            raise ValueError("Invalid MyCount catalog.")
        resource = (directory / "resource_id").read_bytes()
        password = (directory / "value").read_bytes()
        if not re.fullmatch(rb"[0-9a-f]{32}", resource) or not re.fullmatch(rb"[0-9a-f]{64}", password):
            raise ValueError("Invalid MyCount database delivery.")
        return DbMgr(host=DDbMgr.HOST, port=DDbMgr.PORT, database=catalog,
                     user="app" + resource.decode("ascii"), password=password.decode("ascii"),
                     ssl_ca=str(directory / "ca.pem"), connect_timeout=DDbMgr.CONNECT_TIMEOUT,
                     read_timeout=DDbMgr.ANALYSIS_READ_TIMEOUT if analysis else DDbMgr.READ_TIMEOUT,
                     write_timeout=DDbMgr.WRITE_TIMEOUT)

    @staticmethod
    def health() -> bool:
        try:
            with Database.open() as db:
                return db.health()
        except (pymysql.MySQLError, OSError, ValueError) as error:
            logging.getLogger(__name__).error("MyCount database probe failed (%s).", type(error).__name__)
            return False
