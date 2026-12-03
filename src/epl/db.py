"""Database connection settings, shared by every part of the project."""

import os

import psycopg
from dotenv import load_dotenv


def connect() -> psycopg.Connection:
    """Open a connection to Postgres using the settings in .env."""
    load_dotenv()
    return psycopg.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )
