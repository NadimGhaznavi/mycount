"""Shared MyCount constants."""

from typing import Final


class DMyCount:
    VERSION: Final[str] = "3.7.1"
    CMDB_SUBTYPE: Final[str] = "Web Analytics"
    CMDB_SUPPLIER: Final[str] = "Nadim-Daniel"
    CMDB_CODENAME: Final[str] = "Vetch"
    CMDB_COMPONENTS = (("Marketing Screenshots", "pages/marketing"),)
    CMDB_DATABASES = (("MyCount", "mycount"),)
    CMDB_NETWORK: Final[tuple[tuple[str, str, int], ...]] = (
        ("http", "0.0.0.0", 80),
        ("https", "0.0.0.0", 443),
        ("report", "0.0.0.0", 61777),
        ("backend", "127.0.0.1", 36666),
    )
    BASE_DIR: Final[str] = "/opt/prod/mycount"
    CONFIG_FILE: Final[str] = "conf/mycount.json"
    DATABASE_ENV: Final[str] = "/etc/mycount/database.env"
    DATABASE_NAME: Final[str] = "mycount"
    DATABASE_USER: Final[str] = "mycount"
    SERVICE_USER: Final[str] = "mycount"
    SERVICE_UNIT: Final[str] = "mycount-server.service"
    ORIGINS: Final[tuple[str, ...]] = (
        "https://osoyalce.com",
        "https://ai.osoyalce.com",
        "https://aihydra.osoyalce.com",
        "https://ax3l.osoyalce.com",
        "https://blog.osoyalce.com",
        "https://bmca.osoyalce.com",
        "https://bmcyber.osoyalce.com",
        "https://bmdynip.osoyalce.com",
        "https://bmforge.osoyalce.com",
        "https://bmgeoip.osoyalce.com",
        "https://bmuml.osoyalce.com",
        "https://cmdb.osoyalce.com",
        "https://db4e.osoyalce.com",
        "https://devlog.osoyalce.com",
        "https://diskha.osoyalce.com",
        "https://kb.osoyalce.com",
        "https://llamasrv.osoyalce.com",
        "https://mycount.osoyalce.com",
        "https://mydynip.osoyalce.com",
        "https://nadim-daniel.ghaznavi.org",
        "https://nadim.ghaznavi.org",
        "https://nd3g.osoyalce.com",
        "https://now.osoyalce.com",
        "https://p2pool.osoyalce.com",
        "https://r3el.osoyalce.com",
        "https://simplesnake.osoyalce.com",
        "https://snakelab.osoyalce.com",
        "https://snakelabserver.osoyalce.com",
        "https://snakeweb.osoyalce.com",
        "https://systemctl.osoyalce.com",
        "https://www.osoyalce.com",
        "https://xmr.osoyalce.com",
    )
    MAX_SITE_LENGTH: Final[int] = 100
    WORKERS: Final[int] = 2
    REQUEST_TIMEOUT: Final[int] = 30
    MAX_BODY_BYTES: Final[int] = 16384
    MAX_LANGUAGES: Final[int] = 32
    MAX_LANGUAGE_LENGTH: Final[int] = 255
    MAX_USER_AGENT_LENGTH: Final[int] = 2048
    CITY_NAME_LENGTH: Final[int] = 255
    SCHEMA_VERSION: Final[int] = 1
    OPTIONAL_PAYLOAD_FIELDS: Final[frozenset[str]] = frozenset(
        {"referrer", "client_details", "visitor_id", "search"}
    )
    VISITOR_ID_PATTERN: Final[str] = (
        r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}"
    )
    EVENT: Final[str] = "page_view"
    COUNT_PATH: Final[str] = "/get_count"
    COLLECTION_PATH: Final[str] = "/count"
    HEALTH_PATH: Final[str] = "/health"
    PAYLOAD_FIELDS: Final[frozenset[str]] = frozenset(
        {
            "schema_version",
            "event",
            "site",
            "url",
            "languages",
            "user_agent",
        }
    )
    LANGUAGE_PATTERN: Final[str] = r"[A-Za-z]{1,8}(?:-[A-Za-z0-9]{1,8})*"
