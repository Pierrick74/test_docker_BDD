import pytest
import mysql.connector
import os
from datetime import datetime


MYSQL_CONFIG = {
    'host': os.environ['MYSQL_HOST'],
    'port': int(os.environ['MYSQL_PORT']),
    'user': os.environ['MYSQL_USER'],
    'password': os.environ['MYSQL_PASSWORD'],
    'database': os.environ['MYSQL_DATABASE']
}

@pytest.fixture
def db_connection():
    """Création et fermeture de la connexion à la base de données"""
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    yield conn
    conn.close()


def test_mysql_connection(db_connection):
    """Test de connexion à MySQL"""
    assert db_connection.is_connected()


def test_client_table_exists(db_connection):
    """Vérifie que la table 'client' existe"""
    cursor = db_connection.cursor()
    cursor.execute("SHOW TABLES LIKE 'client'")
    assert cursor.fetchone() is not None, "La table 'client' n'existe pas"


def test_client_mandatory_fields_not_null(db_connection):
    """Vérifie que les champs obligatoires ne sont pas nuls"""
    cursor = db_connection.cursor()
    cursor.execute("""
        SELECT id_client, id_user, id_personal_adress, nb_booking, gdpr_consent_date, data_retention_limit, is_anonymized, revew_is_published
        FROM client
    """)
    rows = cursor.fetchall()
    for row in rows:
        id_client, id_user, id_personal_adress, nb_booking, gdpr_consent_date, data_retention_limit, is_anonymized, revew_is_published = row
        assert id_user is not None, f"id_user est nul pour le client {id_client}"
        assert id_personal_adress is not None, f"id_personal_adress est nul pour le client {id_client}"
        assert nb_booking is not None, f"nb_booking est nul pour le client {id_client}"
        assert gdpr_consent_date is not None, f"gdpr_consent_date est nul pour le client {id_client}"
        assert data_retention_limit is not None, f"data_retention_limit est nul pour le client {id_client}"
        assert is_anonymized in (0,1), f"is_anonymized invalide pour le client {id_client}"
        assert revew_is_published in (0,1), f"revew_is_published invalide pour le client {id_client}"


def test_client_enum_and_gender(db_connection):
    """Vérifie que le champ gender_client contient une valeur valide"""
    valid_genders = ('M', 'F', 'OTHER', None)  # None si le champ peut être NULL
    cursor = db_connection.cursor()
    cursor.execute("SELECT id_client, gender_client FROM client")
    rows = cursor.fetchall()
    for id_client, gender in rows:
        assert gender in valid_genders, f"gender_client invalide pour le client {id_client}: {gender}"


def test_client_review_note(db_connection):
    """Vérifie que review_note est compris entre 1 et 5 ou est NULL"""
    cursor = db_connection.cursor()
    cursor.execute("SELECT id_client, review_note FROM client")
    rows = cursor.fetchall()
    for id_client, note in rows:
        if note is not None:
            assert 1 <= note <= 5, f"review_note invalide pour le client {id_client}: {note}"


def test_client_date_formats(db_connection):
    """Vérifie que toutes les dates sont au format YYYY-MM-DD"""
    cursor = db_connection.cursor()
    cursor.execute("""
        SELECT id_client, birthday_client, gdpr_consent_date, data_retention_limit, review_created_at
        FROM client
    """)
    rows = cursor.fetchall()
    for id_client, birthday, gdpr, retention, review_created in rows:
        for date_val, name in [(birthday,'birthday_client'), (gdpr,'gdpr_consent_date'), 
                               (retention,'data_retention_limit'), (review_created,'review_created_at')]:
            if date_val is not None:
                try:
                    datetime.strptime(str(date_val), "%Y-%m-%d")
                except ValueError:
                    assert False, f"Format de date invalide pour le client {id_client} dans {name}: {date_val}"


def test_specific_client_exists(db_connection):
    """Vérifie qu'un client est associé à l'utilisateur Clara Lefevre"""
    cursor = db_connection.cursor()
    cursor.execute("""
        SELECT c.id_client
        FROM client c
        JOIN user u ON c.id_user = u.id_user
        WHERE u.name_user = 'Clara' AND u.surname_user = 'Lefevre'
    """)
    result = cursor.fetchone()
    assert result is not None, "Le client associé à Clara Lefevre n'existe pas"
