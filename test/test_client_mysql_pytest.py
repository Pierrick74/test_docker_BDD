import pytest
import mysql.connector
import os
from datetime import date


MYSQL_CONFIG = {
    "host": os.environ["MYSQL_HOST"],
    "port": int(os.environ["MYSQL_PORT"]),
    "user": os.environ["MYSQL_USER"],
    "password": os.environ["MYSQL_PASSWORD"],
    "database": os.environ["MYSQL_DATABASE"],
}


@pytest.fixture
def db_connection():
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    yield conn
    conn.rollback()
    conn.close()



class TestClientTableStructure:
    """Tests sur la structure de la table client"""

    def test_client_table_exists(self, db_connection):
        cursor = db_connection.cursor()
        cursor.execute("SHOW TABLES LIKE 'client'")
        assert cursor.fetchone() is not None

    def test_id_user_is_required(self, db_connection):
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.Error):
            cursor.execute("""
                INSERT INTO client (
                    gender_client, birthday_client, id_personal_adress,
                    nb_booking, gdpr_consent_date, data_retention_limit,
                    is_anonymized, revew_is_published
                )
                VALUES ('F', '1990-01-01', 1, 0, CURDATE(), CURDATE(), 0, 1)
            """)
            db_connection.commit()

    def test_id_personal_adress_is_required(self, db_connection):
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.Error):
            cursor.execute("""
                INSERT INTO client (
                    id_user, gender_client, birthday_client,
                    nb_booking, gdpr_consent_date, data_retention_limit,
                    is_anonymized, revew_is_published
                )
                VALUES (1, 'F', '1990-01-01', 0, CURDATE(), CURDATE(), 0, 1)
            """)
            db_connection.commit()

    def test_gender_client_enum(self, db_connection):
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.Error):
            cursor.execute("""
                INSERT INTO client (
                    id_user, gender_client, birthday_client,
                    id_personal_adress, nb_booking,
                    gdpr_consent_date, data_retention_limit,
                    is_anonymized, revew_is_published
                )
                VALUES (1, 'X', '1990-01-01', 1, 0, CURDATE(), CURDATE(), 0, 1)
            """)
            db_connection.commit()

    def test_review_note_range(self, db_connection):
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.Error):
            cursor.execute("""
                INSERT INTO client (
                    id_user, gender_client, birthday_client,
                    id_personal_adress, review_note, nb_booking,
                    gdpr_consent_date, data_retention_limit,
                    is_anonymized, revew_is_published
                )
                VALUES (1, 'F', '1990-01-01', 1, 6, 0, CURDATE(), CURDATE(), 0, 1)
            """)
            db_connection.commit()



class TestClientData:
    """Tests sur les données et relations"""

    def test_client_user_fk(self, db_connection):
        cursor = db_connection.cursor()

        cursor.execute("""
            INSERT INTO user (name_user, surname_user, email_user, password_user, user_role)
            VALUES ('Test', 'Client', 'client_fk@test.com', 'password', 'CLIENT')
        """)
        user_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO client (
                id_user, gender_client, birthday_client,
                id_personal_adress, nb_booking,
                gdpr_consent_date, data_retention_limit,
                is_anonymized, revew_is_published
            )
            VALUES (%s, 'F', '1995-01-01', 1, 0, CURDATE(), CURDATE(), 0, 1)
        """, (user_id,))
        db_connection.commit()

        cursor.execute("""
            SELECT c.id_client
            FROM client c
            JOIN user u ON u.id_user = c.id_user
            WHERE u.id_user = %s
        """, (user_id,))

        assert cursor.fetchone() is not None




class TestClientCRUD:
    """Tests sur la création dynamique et logique métier"""

    def test_create_new_client(self, db_connection):
        cursor = db_connection.cursor()

        cursor.execute("""
            INSERT INTO user (name_user, surname_user, email_user, password_user, user_role)
            VALUES ('Alice', 'Test', 'alice@test.com', 'password', 'CLIENT')
        """)
        user_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO client (
                id_user, gender_client, birthday_client,
                id_personal_adress, phone_number,
                nb_booking, gdpr_consent_date,
                data_retention_limit, is_anonymized,
                revew_is_published
            )
            VALUES (%s, 'F', '2000-01-01', 1, 612345678,
                    0, CURDATE(), CURDATE(), 0, 1)
        """, (user_id,))
        db_connection.commit()

        cursor.execute("""
            SELECT id_client FROM client
            WHERE id_user = %s AND phone_number = 612345678
        """, (user_id,))

        assert cursor.fetchone() is not None


    def test_create_client_gender_other(self, db_connection):
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO user (name_user, surname_user, email_user, password_user, user_role)
            VALUES ('Bob', 'Test', 'bob@test.com', 'password', 'CLIENT')
        """)
        user_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO client (
                id_user, gender_client, birthday_client,
                id_personal_adress, nb_booking,
                gdpr_consent_date, data_retention_limit,
                is_anonymized, revew_is_published
            )
            VALUES (%s, 'OTHER', '1990-06-06', 1, 0, CURDATE(), CURDATE(), 0, 1)
        """, (user_id,))
        db_connection.commit()

        cursor.execute("""
            SELECT gender_client FROM client WHERE id_user = %s
        """, (user_id,))
        gender = cursor.fetchone()[0]
        assert gender == 'OTHER'


    def test_client_user_fk_fails(self, db_connection):
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.Error):
            cursor.execute("""
                INSERT INTO client (
                    id_user, id_personal_adress, nb_booking,
                    gdpr_consent_date, data_retention_limit,
                    is_anonymized, revew_is_published
                )
                VALUES (99999, 1, 0, CURDATE(), CURDATE(), 0, 1)
            """)
            db_connection.commit()



    def test_update_client(self, db_connection):
        cursor = db_connection.cursor()
        # Créer client temporaire
        cursor.execute("""
            INSERT INTO user (name_user, surname_user, email_user, password_user, user_role)
            VALUES ('Update', 'Client', 'update@test.com', 'password', 'CLIENT')
        """)
        user_id = cursor.lastrowid
        cursor.execute("""
            INSERT INTO client (id_user, gender_client, birthday_client, id_personal_adress,
                                nb_booking, gdpr_consent_date, data_retention_limit,
                                is_anonymized, revew_is_published)
            VALUES (%s, 'F', '1999-01-01', 1, 0, CURDATE(), CURDATE(), 0, 1)
        """, (user_id,))
        db_connection.commit()

        # Update nb_booking
        cursor.execute("""
            UPDATE client SET nb_booking = 5 WHERE id_user = %s
        """, (user_id,))
        db_connection.commit()

        cursor.execute("""
            SELECT nb_booking FROM client WHERE id_user = %s
        """, (user_id,))
        assert cursor.fetchone()[0] == 5


    def test_delete_client(self, db_connection):
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO user (name_user, surname_user, email_user, password_user, user_role)
            VALUES ('Delete', 'Client', 'delete@test.com', 'password', 'CLIENT')
        """)
        user_id = cursor.lastrowid
        cursor.execute("""
            INSERT INTO client (id_user, gender_client, birthday_client, id_personal_adress,
                                nb_booking, gdpr_consent_date, data_retention_limit,
                                is_anonymized, revew_is_published)
            VALUES (%s, 'F', '1998-01-01', 1, 0, CURDATE(), CURDATE(), 0, 1)
        """, (user_id,))
        db_connection.commit()

        cursor.execute("""
            DELETE FROM client WHERE id_user = %s
        """, (user_id,))
        db_connection.commit()

        cursor.execute("""
            SELECT id_client FROM client WHERE id_user = %s
        """, (user_id,))
        assert cursor.fetchone() is None



class TestUserCreationDefaults:
    """Tests sur les valeurs par défaut lors de la création"""

    def test_user_default_role_is_admin(self, db_connection):
        cursor = db_connection.cursor()

        cursor.execute("""
            INSERT INTO user (name_user, surname_user, email_user, password_user)
            VALUES ('Default', 'Role', 'default_role@test.com', 'password')
        """)
        db_connection.commit()

        cursor.execute("""
            SELECT user_role FROM user
            WHERE email_user = 'default_role@test.com'
        """)
        role = cursor.fetchone()[0]

        assert role == "ADMIN"
