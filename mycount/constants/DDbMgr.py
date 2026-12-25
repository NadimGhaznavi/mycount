"""Shared database connection defaults."""

from typing import Final


class DDbMgr:
    DIRECTORY: Final[str] = "/run/private/db"
    HOST: Final[str] = "db.lab.osoyalce.com"
    PRODUCTION: Final[str] = "bmprodmycount"
    DEVELOPMENT: Final[str] = "bmdevmycount"
    PORT: Final[int] = 3306
    CONNECT_TIMEOUT: Final[int] = 3
    READ_TIMEOUT: Final[int] = 5
    ANALYSIS_READ_TIMEOUT: Final[int] = 120
    WRITE_TIMEOUT: Final[int] = 5
