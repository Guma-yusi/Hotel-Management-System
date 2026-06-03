import os
from pathlib import Path
from urllib.parse import parse_qs, urlparse


ROOT_DIR = Path(__file__).resolve().parents[2]
LEGACY_DB_PROPERTIES = ROOT_DIR / "backend" / "src" / "main" / "resources" / "db.properties"


def load_legacy_properties():
    properties = {}
    if not LEGACY_DB_PROPERTIES.exists():
        return properties

    for raw_line in LEGACY_DB_PROPERTIES.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        properties[key.strip()] = value.strip()

    return properties


def parse_jdbc_url(jdbc_url):
    if not jdbc_url:
        return {}

    normalized_url = jdbc_url.replace("jdbc:mysql://", "mysql://", 1)
    parsed = urlparse(normalized_url)

    return {
        "host": parsed.hostname or "localhost",
        "port": parsed.port or 3306,
        "database": parsed.path.lstrip("/") or "hotel_db",
        "query": {key: values[0] for key, values in parse_qs(parsed.query).items()},
    }


class Config:
    def __init__(self):
        legacy = load_legacy_properties()
        jdbc = parse_jdbc_url(os.getenv("MYSQL_URL") or legacy.get("jdbc.url"))

        self.SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "hotel-flask-secret")
        self.JSON_AS_ASCII = False

        self.DB_HOST = os.getenv("MYSQL_HOST", jdbc.get("host", "localhost"))
        self.DB_PORT = int(os.getenv("MYSQL_PORT", jdbc.get("port", 3306)))
        self.DB_NAME = os.getenv("MYSQL_DATABASE", jdbc.get("database", "hotel_db"))
        self.DB_USER = os.getenv("MYSQL_USER", legacy.get("jdbc.username", "root"))
        self.DB_PASSWORD = os.getenv("MYSQL_PASSWORD", legacy.get("jdbc.password", ""))
