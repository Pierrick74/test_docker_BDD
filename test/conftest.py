import pytest
import mysql.connector
import os
from generators import seed_database

MYSQL_CONFIG = {
    'host': os.environ['MYSQL_HOST'],
    'port': int(os.environ['MYSQL_PORT']),
    'user': os.environ['MYSQL_USER'],
    'password': os.environ['MYSQL_PASSWORD'],
    'database': os.environ['MYSQL_DATABASE'],
    'charset': 'utf8mb4',
    'consume_results': True
}


@pytest.fixture(scope="session")
def db_connection():
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    yield conn
    conn.close()

@pytest.fixture(scope="session", autouse=True)
def seeded_db(db_connection):
    """
    Genere les donnees fake UNE SEULE FOIS avant tous les tests.
    """
    cursor = db_connection.cursor()
    seed_database(cursor)
    db_connection.commit()
    cursor.close()


