"""Read local configuration and open a MySQL connection."""

from configparser import ConfigParser, Error as ConfigError
from pathlib import Path

import mysql.connector


CONFIG_FILE = Path(__file__).resolve().parent.parent / "config.ini"


def get_connection():
    """Return a connection that the caller must close when finished."""
    config = ConfigParser(interpolation=None)
    try:
        with CONFIG_FILE.open(encoding="utf-8") as config_file:
            config.read_file(config_file)
    except FileNotFoundError:
        raise ValueError(
            "Copy config.example.ini to config.ini and enter your local credentials."
        ) from None
    except ConfigError:
        raise ValueError(
            "Invalid config.ini format. Use config.example.ini as a template."
        ) from None

    if not config.has_section("mysql"):
        raise ValueError("config.ini must contain a [mysql] section.")

    settings = config["mysql"]
    for option in ("host", "port", "database", "user", "password"):
        if not settings.get(option, "").strip():
            raise ValueError(f"Set '{option}' in the [mysql] section of config.ini.")

    try:
        port = settings.getint("port")
    except ValueError:
        raise ValueError("The MySQL port must be an integer from 1 to 65535.") from None
    if not 1 <= port <= 65535:
        raise ValueError("The MySQL port must be an integer from 1 to 65535.")

    return mysql.connector.connect(
        host=settings["host"],
        port=port,
        database=settings["database"],
        user=settings["user"],
        password=settings["password"],
        connection_timeout=5,
    )
