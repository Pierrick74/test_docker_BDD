import pytest
import mysql.connector


#Pour clean la bdd apres le test
def cleanup_service_booking(db_connection, id_service_booking):
    cursor = db_connection.cursor()
    cursor.execute("DELETE FROM service_booking WHERE id_service_booking = %s", (id_service_booking,))
    db_connection.commit()

"""
Tests de la table service_booking:
- Existence de table:    1
- Contraintes NOT NULL:  3
- Données de test:       2
- CRUD complet:          4
- Jointure:              2
- Cardinalité:           4
- Contraintes FK:        2
"""

class TestServiceBookingTableStructure:
    """Tests sur la structure de la table service_booking"""

    def test_service_booking_table_exists(self, db_connection):
        """Vérifie que la table 'service_booking' existe"""
        cursor = db_connection.cursor()
        cursor.execute("SHOW TABLES LIKE 'service_booking'")
        assert cursor.fetchone() is not None, "La table 'service_booking' n'existe pas"

    def test_id_booking_is_required(self, db_connection):
        """Vérifie que id_booking est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO service_booking (id_service, service_quantity)
                VALUES (1, 2)
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_id_service_is_required(self, db_connection):
        """Vérifie que id_service est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO service_booking (id_booking, service_quantity)
                VALUES (1, 2)
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_service_quantity_is_required(self, db_connection):
        """Vérifie que service_quantity est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO service_booking (id_booking, id_service)
                VALUES (1, 1)
            """)
            db_connection.commit()
        db_connection.rollback()


class TestServiceBookingData:
    """Tests sur les données de la table service_booking"""

    def test_service_booking_exists(self, db_connection):
        """Vérifie qu'un service_booking existe"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT id_service_booking, id_booking, id_service, service_quantity
            FROM service_booking
            WHERE id_service_booking = 1
        """)
        assert cursor.fetchone() is not None, "Le service_booking n'existe pas"


class TestServiceBookingCRUD:
    """Tests sur les opérations CRUD de la table service_booking"""

    def test_create_new_service_booking(self, db_connection):
        """Teste la création d'un nouveau service_booking"""
        cursor = db_connection.cursor()
        new_service_booking = (1, 1, 3)
        cursor.execute("""
            INSERT INTO service_booking (id_booking, id_service, service_quantity)
            VALUES (%s, %s, %s)
        """, new_service_booking)
        db_connection.commit()
        id_inserted = cursor.lastrowid
        cursor.execute("""
            SELECT id_booking, id_service, service_quantity
            FROM service_booking
            WHERE id_service_booking = %s
        """, (id_inserted,))
        assert cursor.fetchone() is not None, "La création du service_booking a échoué"
        cleanup_service_booking(db_connection, id_inserted)

    def test_read_service_booking(self, db_connection):
        """Teste la lecture d'un service_booking"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT service_quantity
            FROM service_booking
            WHERE id_service_booking = 1
        """)
        result = cursor.fetchone()
        assert result is not None, "Impossible de lire le service_booking"

    def test_update_service_booking(self, db_connection):
        """Teste la modification d'un service_booking"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO service_booking (id_booking, id_service, service_quantity)
            VALUES (1, 1, 2)
        """)
        db_connection.commit()
        id_inserted = cursor.lastrowid

        cursor.execute("""
            SELECT service_quantity FROM service_booking
            WHERE id_service_booking = %s
        """, (id_inserted,))
        result = cursor.fetchone()
        assert result[0] == 2, "La quantité n'est pas 2"

        cursor.execute("""
            UPDATE service_booking SET service_quantity = 5
            WHERE id_service_booking = %s
        """, (id_inserted,))
        db_connection.commit()
        cursor.execute("""
            SELECT service_quantity FROM service_booking
            WHERE id_service_booking = %s
        """, (id_inserted,))
        result = cursor.fetchone()
        assert result[0] == 5, "La quantité n'est pas 5"
        cleanup_service_booking(db_connection, id_inserted)

    def test_delete_service_booking(self, db_connection):
        """Teste la suppression d'un service_booking"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO service_booking (id_booking, id_service, service_quantity)
            VALUES (1, 1, 1)
        """)
        db_connection.commit()
        id_inserted = cursor.lastrowid

        cursor.execute("DELETE FROM service_booking WHERE id_service_booking = %s", (id_inserted,))
        db_connection.commit()

        cursor.execute("""
            SELECT id_service_booking FROM service_booking
            WHERE id_service_booking = %s
        """, (id_inserted,))
        result = cursor.fetchone()
        assert result is None, "Le service_booking n'a pas été supprimé"


class TestServiceBookingJoins:
    """Tests sur les jointures entre service_booking et les tables liées"""

    def test_get_booking_from_service_booking(self, db_connection):
        """Récupère la réservation liée à un service_booking"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT b.id_booking, b.begin_date
            FROM service_booking sb
            JOIN booking b ON sb.id_booking = b.id_booking
            WHERE sb.id_service_booking = 1
        """)
        result = cursor.fetchone()
        assert result is not None, "Impossible de récupérer la réservation du service_booking"

    def test_get_service_from_service_booking(self, db_connection):
        """Récupère le service lié à un service_booking"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT s.id_service, s.name_service, s.price_service
            FROM service_booking sb
            JOIN `service` s ON sb.id_service = s.id_service
            WHERE sb.id_service_booking = 1
        """)
        result = cursor.fetchone()
        assert result is not None, "Impossible de récupérer le service du service_booking"


class TestServiceBookingCardinality:
    """Tests sur les cardinalités de la table service_booking"""

    def test_one_booking_can_have_multiple_services(self, db_connection):
        """Vérifie qu'une réservation peut avoir plusieurs services (1:N)"""
        cursor = db_connection.cursor()
        # Insérer 2 services différents pour la même réservation
        cursor.execute("""
            INSERT INTO service_booking (id_booking, id_service, service_quantity)
            VALUES (1, 1, 2)
        """)
        id1 = cursor.lastrowid
        cursor.execute("""
            INSERT INTO service_booking (id_booking, id_service, service_quantity)
            VALUES (1, 2, 1)
        """)
        id2 = cursor.lastrowid
        db_connection.commit()

        cursor.execute("""
            SELECT COUNT(*) FROM service_booking WHERE id_booking = 1
        """)
        count = cursor.fetchone()[0]
        assert count >= 2, "Une réservation doit pouvoir avoir plusieurs services"

        cleanup_service_booking(db_connection, id1)
        cleanup_service_booking(db_connection, id2)

    def test_one_service_can_be_in_multiple_bookings(self, db_connection):
        """Vérifie qu'un service peut être dans plusieurs réservations (N:1)"""
        cursor = db_connection.cursor()
        # Même service (id=1) sur 2 réservations différentes
        cursor.execute("""
            INSERT INTO service_booking (id_booking, id_service, service_quantity)
            VALUES (1, 1, 1)
        """)
        id1 = cursor.lastrowid
        cursor.execute("""
            INSERT INTO service_booking (id_booking, id_service, service_quantity)
            VALUES (2, 1, 3)
        """)
        id2 = cursor.lastrowid
        db_connection.commit()

        cursor.execute("""
            SELECT COUNT(DISTINCT id_booking) FROM service_booking WHERE id_service = 1
        """)
        count = cursor.fetchone()[0]
        assert count >= 2, "Un service doit pouvoir être sur plusieurs réservations"

        cleanup_service_booking(db_connection, id1)
        cleanup_service_booking(db_connection, id2)

    def test_same_service_twice_on_same_booking_allowed(self, db_connection):
        """Vérifie qu'on peut ajouter le même service 2 fois sur une réservation (pas de UNIQUE)"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO service_booking (id_booking, id_service, service_quantity)
            VALUES (1, 1, 2)
        """)
        id1 = cursor.lastrowid
        cursor.execute("""
            INSERT INTO service_booking (id_booking, id_service, service_quantity)
            VALUES (1, 1, 3)
        """)
        id2 = cursor.lastrowid
        db_connection.commit()

        assert id1 != id2, "Les 2 insertions doivent créer des lignes distinctes"

        cleanup_service_booking(db_connection, id1)
        cleanup_service_booking(db_connection, id2)

    def test_deleting_service_booking_does_not_delete_booking(self, db_connection):
        """Vérifie que supprimer service_booking ne supprime pas la réservation"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO service_booking (id_booking, id_service, service_quantity)
            VALUES (1, 1, 1)
        """)
        id_inserted = cursor.lastrowid
        db_connection.commit()

        cleanup_service_booking(db_connection, id_inserted)

        cursor.execute("SELECT id_booking FROM booking WHERE id_booking = 1")
        assert cursor.fetchone() is not None, "La réservation ne doit pas être supprimée"


class TestServiceBookingForeignKeys:
    """Tests sur les contraintes de clés étrangères"""

    def test_cannot_insert_with_invalid_booking_id(self, db_connection):
        """Vérifie qu'on ne peut pas insérer avec un id_booking invalide"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO service_booking (id_booking, id_service, service_quantity)
                VALUES (999999999, 1, 2)
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_cannot_insert_with_invalid_service_id(self, db_connection):
        """Vérifie qu'on ne peut pas insérer avec un id_service invalide"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO service_booking (id_booking, id_service, service_quantity)
                VALUES (1, 99999, 2)
            """)
            db_connection.commit()
        db_connection.rollback()
