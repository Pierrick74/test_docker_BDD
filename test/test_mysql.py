import pytest
import mysql.connector

def test_mysql_connection(db_connection):
    """Test de connexion à MySQL"""
    assert db_connection.is_connected(), "La connexion à MySQL a échoué"