import pytest
import mysql.connector
import os

MYSQL_CONFIG = {
    'host': os.environ['MYSQL_HOST'],
    'port': int(os.environ['MYSQL_PORT']),
    'user': os.environ['MYSQL_USER'],
    'password': os.environ['MYSQL_PASSWORD'],
    'database': os.environ['MYSQL_DATABASE']
}


@pytest.fixture
def db_connection():
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    yield conn
    conn.close()


def test_mysql_connection(db_connection):
    """Test de connexion à MySQL"""
    assert db_connection.is_connected(), "La connexion à MySQL a échoué"