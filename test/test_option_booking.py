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
def cleanup_option_booking(db_connection, id_option_booking):
    cursor = db_connection.cursor()
    cursor.execute("DELETE FROM option_booking WHERE id_option_booking = %s", (id_option_booking,))
    db_connection.commit()

"""
Tests de la table option_booking:
- Existence de table:    1
- Contraintes NOT NULL:  3
- Données de test:       2
- CRUD complet:          4
- Jointure:              2
- Cardinalité:           4
- Contraintes FK:        2
"""

class TestOptionBookingTableStructure:
    """Tests sur la structure de la table option_booking"""

    def test_option_booking_table_exists(self, db_connection):
        """Vérifie que la table 'option_booking' existe"""
        cursor = db_connection.cursor()
        cursor.execute("SHOW TABLES LIKE 'option_booking'")
        assert cursor.fetchone() is not None, "La table 'option_booking' n'existe pas"

    def test_id_booking_is_required(self, db_connection):
        """Vérifie que id_booking est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO option_booking (id_option, option_quantity)
                VALUES (1, 2)
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_id_option_is_required(self, db_connection):
        """Vérifie que id_option est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO option_booking (id_booking, option_quantity)
                VALUES (1, 2)
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_option_quantity_is_required(self, db_connection):
        """Vérifie que option_quantity est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO option_booking (id_booking, id_option)
                VALUES (1, 1)
            """)
            db_connection.commit()
        db_connection.rollback()


class TestOptionBookingData:
    """Tests sur les données de la table option_booking"""

    def test_option_booking_exists(self, db_connection):
        """Vérifie qu'une option_booking existe"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT id_option_booking, id_booking, id_option, option_quantity
            FROM option_booking
            WHERE id_option_booking = 1
        """)
        assert cursor.fetchone() is not None, "L'option_booking n'existe pas"

    def test_fake_option_booking_not_exists(self, db_connection):
        """Vérifie qu'une option_booking fictive n'existe pas"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT id_option_booking
            FROM option_booking
            WHERE id_option_booking = 99999
        """)
        assert cursor.fetchone() is None, "L'option_booking fictive existe"


class TestOptionBookingCRUD:
    """Tests sur les opérations CRUD de la table option_booking"""

    def test_create_new_option_booking(self, db_connection):
        """Teste la création d'une nouvelle option_booking"""
        cursor = db_connection.cursor()
        new_option_booking = (1, 1, 3)
        cursor.execute("""
            INSERT INTO option_booking (id_booking, id_option, option_quantity)
            VALUES (%s, %s, %s)
        """, new_option_booking)
        db_connection.commit()
        id_inserted = cursor.lastrowid
        cursor.execute("""
            SELECT id_booking, id_option, option_quantity
            FROM option_booking
            WHERE id_option_booking = %s
        """, (id_inserted,))
        assert cursor.fetchone() is not None, "La création de l'option_booking a échoué"
        cleanup_option_booking(db_connection, id_inserted)

    def test_read_option_booking(self, db_connection):
        """Teste la lecture d'une option_booking"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT option_quantity
            FROM option_booking
            WHERE id_option_booking = 1
        """)
        result = cursor.fetchone()
        assert result is not None, "Impossible de lire l'option_booking"

    def test_update_option_booking(self, db_connection):
        """Teste la modification d'une option_booking"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO option_booking (id_booking, id_option, option_quantity)
            VALUES (1, 1, 2)
        """)
        db_connection.commit()
        id_inserted = cursor.lastrowid

        cursor.execute("""
            SELECT option_quantity FROM option_booking
            WHERE id_option_booking = %s
        """, (id_inserted,))
        result = cursor.fetchone()
        assert result[0] == 2, "La quantité n'est pas 2"

        cursor.execute("""
            UPDATE option_booking SET option_quantity = 5
            WHERE id_option_booking = %s
        """, (id_inserted,))
        db_connection.commit()
        cursor.execute("""
            SELECT option_quantity FROM option_booking
            WHERE id_option_booking = %s
        """, (id_inserted,))
        result = cursor.fetchone()
        assert result[0] == 5, "La quantité n'est pas 5"
        cleanup_option_booking(db_connection, id_inserted)

    def test_delete_option_booking(self, db_connection):
        """Teste la suppression d'une option_booking"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO option_booking (id_booking, id_option, option_quantity)
            VALUES (1, 1, 1)
        """)
        db_connection.commit()
        id_inserted = cursor.lastrowid

        cursor.execute("DELETE FROM option_booking WHERE id_option_booking = %s", (id_inserted,))
        db_connection.commit()

        cursor.execute("""
            SELECT id_option_booking FROM option_booking
            WHERE id_option_booking = %s
        """, (id_inserted,))
        result = cursor.fetchone()
        assert result is None, "L'option_booking n'a pas été supprimée"


class TestOptionBookingJoins:
    """Tests sur les jointures entre option_booking et les tables liées"""

    def test_get_booking_from_option_booking(self, db_connection):
        """Récupère la réservation liée à une option_booking"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT b.id_booking, b.begin_date
            FROM option_booking ob
            JOIN booking b ON ob.id_booking = b.id_booking
            WHERE ob.id_option_booking = 1
        """)
        result = cursor.fetchone()
        assert result is not None, "Impossible de récupérer la réservation de l'option_booking"

    def test_get_option_from_option_booking(self, db_connection):
        """Récupère l'option liée à une option_booking"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT o.id_option, o.name_option, o.price_option
            FROM option_booking ob
            JOIN `option` o ON ob.id_option = o.id_option
            WHERE ob.id_option_booking = 1
        """)
        result = cursor.fetchone()
        assert result is not None, "Impossible de récupérer l'option de l'option_booking"


class TestOptionBookingCardinality:
    """Tests sur les cardinalités de la table option_booking"""

    def test_one_booking_can_have_multiple_options(self, db_connection):
        """Vérifie qu'une réservation peut avoir plusieurs options (1:N)"""
        cursor = db_connection.cursor()
        # Insérer 2 options différentes pour la même réservation
        cursor.execute("""
            INSERT INTO option_booking (id_booking, id_option, option_quantity)
            VALUES (1, 1, 2)
        """)
        id1 = cursor.lastrowid
        cursor.execute("""
            INSERT INTO option_booking (id_booking, id_option, option_quantity)
            VALUES (1, 2, 1)
        """)
        id2 = cursor.lastrowid
        db_connection.commit()

        cursor.execute("""
            SELECT COUNT(*) FROM option_booking WHERE id_booking = 1
        """)
        count = cursor.fetchone()[0]
        assert count >= 2, "Une réservation doit pouvoir avoir plusieurs options"

        cleanup_option_booking(db_connection, id1)
        cleanup_option_booking(db_connection, id2)

    def test_one_option_can_be_in_multiple_bookings(self, db_connection):
        """Vérifie qu'une option peut être dans plusieurs réservations (N:1)"""
        cursor = db_connection.cursor()
        # Même option (id=1) sur 2 réservations différentes
        cursor.execute("""
            INSERT INTO option_booking (id_booking, id_option, option_quantity)
            VALUES (1, 1, 1)
        """)
        id1 = cursor.lastrowid
        cursor.execute("""
            INSERT INTO option_booking (id_booking, id_option, option_quantity)
            VALUES (2, 1, 3)
        """)
        id2 = cursor.lastrowid
        db_connection.commit()

        cursor.execute("""
            SELECT COUNT(DISTINCT id_booking) FROM option_booking WHERE id_option = 1
        """)
        count = cursor.fetchone()[0]
        assert count >= 2, "Une option doit pouvoir être sur plusieurs réservations"

        cleanup_option_booking(db_connection, id1)
        cleanup_option_booking(db_connection, id2)

    def test_same_option_twice_on_same_booking_allowed(self, db_connection):
        """Vérifie qu'on peut ajouter la même option 2 fois sur une réservation (pas de UNIQUE)"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO option_booking (id_booking, id_option, option_quantity)
            VALUES (1, 1, 2)
        """)
        id1 = cursor.lastrowid
        cursor.execute("""
            INSERT INTO option_booking (id_booking, id_option, option_quantity)
            VALUES (1, 1, 3)
        """)
        id2 = cursor.lastrowid
        db_connection.commit()

        assert id1 != id2, "Les 2 insertions doivent créer des lignes distinctes"

        cleanup_option_booking(db_connection, id1)
        cleanup_option_booking(db_connection, id2)

    def test_deleting_option_booking_does_not_delete_booking(self, db_connection):
        """Vérifie que supprimer option_booking ne supprime pas la réservation"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO option_booking (id_booking, id_option, option_quantity)
            VALUES (1, 1, 1)
        """)
        id_inserted = cursor.lastrowid
        db_connection.commit()

        cleanup_option_booking(db_connection, id_inserted)

        cursor.execute("SELECT id_booking FROM booking WHERE id_booking = 1")
        assert cursor.fetchone() is not None, "La réservation ne doit pas être supprimée"


class TestOptionBookingForeignKeys:
    """Tests sur les contraintes de clés étrangères"""

    def test_cannot_insert_with_invalid_booking_id(self, db_connection):
        """Vérifie qu'on ne peut pas insérer avec un id_booking invalide"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO option_booking (id_booking, id_option, option_quantity)
                VALUES (99999, 1, 2)
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_cannot_insert_with_invalid_option_id(self, db_connection):
        """Vérifie qu'on ne peut pas insérer avec un id_option invalide"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO option_booking (id_booking, id_option, option_quantity)
                VALUES (1, 99999, 2)
            """)
            db_connection.commit()
        db_connection.rollback()
