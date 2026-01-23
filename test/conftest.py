import pytest
import mysql.connector
import os

MYSQL_CONFIG = {
    'host': os.environ['MYSQL_HOST'],
    'port': int(os.environ['MYSQL_PORT']),
    'user': os.environ['MYSQL_USER'],
    'password': os.environ['MYSQL_PASSWORD'],
    'database': os.environ['MYSQL_DATABASE'],
    'charset': 'utf8mb4',
    'consume_results': True,
    'autocommit': False
}


@pytest.fixture(scope="session")
def db_connection():
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    yield conn
    conn.close()


@pytest.fixture(autouse=True)
def rollback_after_test(db_connection):
    """Rollback toutes les modifications apres chaque test."""
    yield
    db_connection.rollback()


