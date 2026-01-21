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


class TestUserTableStructure:
    """Tests sur la structure de la table user"""

    def test_user_table_exists(self, db_connection):
        """Vérifie que la table 'user' existe"""
        cursor = db_connection.cursor()
        cursor.execute("SHOW TABLES LIKE 'user'")
        assert cursor.fetchone() is not None, "La table 'user' n'existe pas"

    def test_name_user_is_required(self, db_connection):
        """Vérifie que name_user est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO user (surname_user, email_user, password_user)
                VALUES ('Martin', 'test@example.com', 'pass123')
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_surname_user_is_required(self, db_connection):
        """Vérifie que surname_user est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO user (name_user, email_user, password_user)
                VALUES ('Jean', 'test@example.com', 'pass123')
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_email_user_is_required(self, db_connection):
        """Vérifie que email_user est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO user (name_user, surname_user, password_user)
                VALUES ('Jean', 'Martin', 'pass123')
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_password_user_is_required(self, db_connection):
        """Vérifie que password_user est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO user (name_user, surname_user, email_user, user_role)
                VALUES ('Jean', 'Martin', 'test@example.com', 'CLIENT')
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_user_role_default_is_client(self, db_connection):
        """Vérifie que user_role a comme valeur par défaut 'CLIENT'"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO user (name_user, surname_user, email_user, password_user)
            VALUES ('Test', 'Default', 'test.default@example.com', 'pass123')
        """)
        db_connection.commit()
        cursor.execute("""
            SELECT user_role FROM user
            WHERE email_user = 'test.default@example.com'
        """)
        result = cursor.fetchone()
        assert result[0] == 'CLIENT', "La valeur par défaut de user_role n'est pas 'CLIENT'"
        db_connection.rollback()


class TestUserData:
    """Tests sur les données de la table user"""

    def test_alice_dupont_exists(self, db_connection):
        """Vérifie que le client Alice Dupont existe"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT name_user, surname_user, email_user
            FROM user
            WHERE name_user = 'Alice' AND surname_user = 'Dupont'
        """)
        assert cursor.fetchone() is not None, "Le client Alice Dupont n'existe pas"

    def test_pierrick_dupont_exists_pas(self, db_connection):
        """Vérifie que le client Pierrick Dupont n'existe pas"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT name_user, surname_user, email_user
            FROM user
            WHERE name_user = 'Pierrick' AND surname_user = 'Dupont'
        """)
        assert cursor.fetchone() is None, "Le client Pierrick Dupont existe"


class TestUserCRUD:
    """Tests sur les opérations CRUD de la table user"""

    def test_create_new_user(self, db_connection):
        """Teste la création d'un nouvel utilisateur"""
        cursor = db_connection.cursor()
        new_user = ('Jean', 'Martin', 'jean.martin@example.com', 'password123')
        cursor.execute("""
            INSERT INTO user (name_user, surname_user, email_user, password_user)
            VALUES (%s, %s, %s, %s)
        """, new_user)
        db_connection.commit()
        cursor.execute("""
            SELECT name_user, surname_user, email_user
            FROM user
            WHERE name_user = %s AND surname_user = %s AND email_user = %s AND password_user = %s
        """, new_user)
        assert cursor.fetchone() is not None, "La création du nouvel utilisateur a échoué"
