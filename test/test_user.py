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

#Pour clean la bdd apres le test
def cleanup_user(db_connection, email):
    cursor = db_connection.cursor()
    cursor.execute("DELETE FROM user WHERE email_user = %s", (email,))
    db_connection.commit()

"""
Tests de la table user:
- Existence de table:    1
- Contraintes NOT NULL:  4
- Valeur DEFAULT:        1
- Contrainte UNIQUE:     1
- Données de test:       2
- CRUD complet:          7
- Jointure:              1
"""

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
        cleanup_user(db_connection, 'test.default@example.com')

    def test__user_is_unique(self, db_connection):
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
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO user (name_user, surname_user, email_user, password_user)
                VALUES ('Jean', 'Martin', 'jean.martin@example.com', 'password123')
            """)
            db_connection.commit()
        db_connection.rollback()
        cleanup_user(db_connection, 'jean.martin@example.com')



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
        cleanup_user(db_connection, 'jean.martin@example.com')

    def test_create_new_user_admin(self, db_connection):
        """Teste la création d'un nouvel utilisateur avec  'ADMIN'"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO user (name_user, surname_user, email_user, password_user, user_role)
            VALUES ('Test', 'Default', 'test.default@example.com', 'pass123', 'ADMIN')
        """)
        db_connection.commit()
        cursor.execute("""
            SELECT user_role FROM user
            WHERE email_user = 'test.default@example.com'
        """)
        result = cursor.fetchone()
        assert result[0] == 'ADMIN', "user_role n'est pas 'ADMIN'"
        cleanup_user(db_connection, 'test.default@example.com')

    def test_create_new_user_employee(self, db_connection):
        """Teste la création d'un nouvel utilisateur avec  'EMPLOYEE'"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO user (name_user, surname_user, email_user, password_user, user_role)
            VALUES ('Test', 'Default', 'test.default@example.com', 'pass123', 'EMPLOYEE')
        """)
        db_connection.commit()
        cursor.execute("""
            SELECT user_role FROM user
            WHERE email_user = 'test.default@example.com'
        """)
        result = cursor.fetchone()
        assert result[0] == 'EMPLOYEE', "user_role n'est pas 'EMPLOYEE'"
        cleanup_user(db_connection, 'test.default@example.com')

    def test_update_user(self, db_connection):
        """Teste la update name d'un utilisateur"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO user (name_user, surname_user, email_user, password_user, user_role)
            VALUES ('Test', 'Default', 'test.default@example.com', 'pass123', 'EMPLOYEE')
        """)
        db_connection.commit()
        cursor.execute("""
            SELECT name_user FROM user
            WHERE email_user = 'test.default@example.com'
        """)
        result = cursor.fetchone()
        assert result[0] == 'Test', "le nom est pas Test"

        cursor.execute("""
            UPDATE user SET name_user = 'Test2'
            WHERE email_user = 'test.default@example.com'
        """)
        db_connection.commit()
        cursor.execute("""
            SELECT name_user FROM user
            WHERE email_user = 'test.default@example.com'
        """)
        result = cursor.fetchone()
        assert result[0] == 'Test2', "le nom n'est pas Test2"
        cleanup_user(db_connection, 'test.default@example.com')

    def test_remove_user(self, db_connection):
        """Teste la suppression d'un utilisateur"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO user (name_user, surname_user, email_user, password_user, user_role)
            VALUES ('Test', 'Default', 'test.default@example.com', 'pass123', 'EMPLOYEE')
        """)
        db_connection.commit()
    
        cursor.execute("DELETE FROM user WHERE email_user = 'test.default@example.com'")
        db_connection.commit()
    
        cursor.execute("""
            SELECT name_user FROM user
            WHERE email_user = 'test.default@example.com'
        """)
        result = cursor.fetchone()
        assert result is None, "L'utilisateur n'a pas été supprimé"

    def test_create_user_fail_with_unknown_enum(self, db_connection):
        """Vérifie que l'on peut pas cree un user avec un role inconnu"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO user (name_user, surname_user, password_user, user_role )
                VALUES ('Jean', 'Martin', 'pass123', 'SUPERADMIN')
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_read_user(self, db_connection):
        """Teste la lecture d'un user utilisateur"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT name_user
            FROM user
            WHERE id_user = 1
        """)
        result = cursor.fetchone()
        assert result[0] == 'Alice', "impossible de lire"


class TestUserClientJoin:
    """Tests sur les jointures entre user et client"""

    def test_get_user_birthday(self, db_connection):
        """Récupère la date d'anniversaire d'un utilisateur via la table client"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT c.birthday_client
            FROM user u
            JOIN client c ON u.id_user = c.id_user
            WHERE u.id_user = 3
        """)
        result = cursor.fetchone()
        assert result is not None, "Impossible de récupérer la date d'anniversaire"