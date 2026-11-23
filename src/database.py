"""Read local configuration and open a MySQL connection."""

from configparser import ConfigParser, Error as ConfigError
from pathlib import Path

import mysql.connector


CONFIG_FILE = Path(__file__).resolve().parent.parent / "config.ini"


def get_connection(config_file=CONFIG_FILE):
    """Open a connection, the caller controls transactions and closes it"""
    config = ConfigParser(interpolation=None)

    try:
        with Path(config_file).open(encoding="utf-8") as config_file_handle:
            config.read_file(config_file_handle)
    except FileNotFoundError:
        raise ValueError(
            "Create your local configuration from config.example.ini"
        ) from None
    except ConfigError:
        raise ValueError(
            "Invalid configuration format. Use config.example.ini as a template"
        ) from None

    if not config.has_section("mysql"):
        raise ValueError("The configuration must contain a [mysql] section")

    settings = config["mysql"]

    for option in ("host", "port", "database", "user", "password"):
        if not settings.get(option, "").strip():
            raise ValueError(
                f"Set '{option}' in the [mysql] configuration section"
            )

    try:
        port = settings.getint("port")
    except ValueError:
        raise ValueError(
            "The MySQL port must be an integer from 1 to 65535"
        ) from None

    if not 1 <= port <= 65535:
        raise ValueError(
            "The MySQL port must be an integer from 1 to 65535"
        )

    return mysql.connector.connect(
        host=settings["host"],
        port=port,
        database=settings["database"],
        user=settings["user"],
        password=settings["password"],
        connection_timeout=5,
        autocommit=False,
    )

        
    
