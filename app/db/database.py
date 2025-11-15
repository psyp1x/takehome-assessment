import psycopg
from psycopg.rows import dict_row
from app.config.settings import settings

def get_db_connection():
    """Create and return a database connection."""
    return psycopg.connect(
        host=settings.db_host,
        dbname=settings.db_name,
        user=settings.db_user,
        password=settings.db_password,
        row_factory=dict_row
    )

def get_db_cursor(connection):
    """Get a cursor from the connection."""
    return connection.cursor()
