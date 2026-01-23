import pytest
import mysql.connector


# Pour clean la bdd après les tests
def cleanup_room(db_connection, room_number):
    cursor = db_connection.cursor()
    # D'abord supprimer les bookings associés à la chambre
    cursor.execute("""
        DELETE FROM booking WHERE id_room IN (
            SELECT id_room FROM room WHERE room_number = %s
        )
    """, (room_number,))
    cursor.execute("DELETE FROM room WHERE room_number = %s", (room_number,))
    db_connection.commit()


"""
Tests de la table room:
- Existence de table:    1
- Contraintes NOT NULL:  3
- Contrainte FK:         1
- Données de test:       2
- CRUD complet:          6
- Jointure:              1
"""


class TestRoomTableStructure:
    """Tests sur la structure de la table room"""

    def test_room_table_exists(self, db_connection):
        """Vérifie que la table 'room' existe"""
        cursor = db_connection.cursor()
        cursor.execute("SHOW TABLES LIKE 'room'")
        assert cursor.fetchone() is not None, "La table 'room' n'existe pas"

    def test_room_number_is_required(self, db_connection):
        """Vérifie que room_number est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO room (id_type, is_available)
                VALUES (1, 1)
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_room_type_is_required(self, db_connection):
        """Vérifie que id_type est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO room (room_number, is_available)
                VALUES (999, 1)
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_is_available_is_required(self, db_connection):
        """Vérifie que is_available est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO room (room_number, id_type)
                VALUES (999, 1)
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_room_type_foreign_key(self, db_connection):
        """Vérifie que la FK id_type doit exister dans room_type"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO room (room_number, id_type, is_available)
                VALUES (999, 9999, 1)
            """)
            db_connection.commit()
        db_connection.rollback()


class TestRoomData:
    """Tests sur les données existantes de la table room"""

    def test_room_101_exists(self, db_connection):
        """Vérifie que la chambre 101 existe"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT room_number FROM room WHERE room_number = 101
        """)
        assert cursor.fetchone() is not None, "La chambre 101 n'existe pas"

    def test_room_999_does_not_exist(self, db_connection):
        """Vérifie que la chambre 999 n'existe pas"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT room_number FROM room WHERE room_number = 999
        """)
        assert cursor.fetchone() is None, "La chambre 999 existe"


class TestRoomCRUD:
    """Tests sur les opérations CRUD de la table room"""

    def test_create_room(self, db_connection):
        """Teste la création d'une chambre"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO room (room_number, id_type, is_available)
            VALUES (999, 1, 1)
        """)
        db_connection.commit()

        cursor.execute("""
            SELECT room_number FROM room WHERE room_number = 999
        """)
        assert cursor.fetchone() is not None, "La création de la chambre a échoué"
        cleanup_room(db_connection, 999)

    def test_read_room(self, db_connection):
        """Teste la lecture d'une chambre"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT is_available FROM room WHERE room_number = 101
        """)
        result = cursor.fetchone()
        assert result[0] == 1, "Impossible de lire is_available"

    def test_update_room_availability(self, db_connection):
        """Teste la mise à jour de la disponibilité d'une chambre"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO room (room_number, id_type, is_available)
            VALUES (998, 1, 1)
        """)
        db_connection.commit()

        cursor.execute("""
            UPDATE room SET is_available = 0 WHERE room_number = 998
        """)
        db_connection.commit()

        cursor.execute("""
            SELECT is_available FROM room WHERE room_number = 998
        """)
        result = cursor.fetchone()
        assert result[0] == 0, "La mise à jour n'a pas fonctionné"
        cleanup_room(db_connection, 998)

    def test_delete_room(self, db_connection):
        """Teste la suppression d'une chambre"""
        cursor = db_connection.cursor()
        # Nettoyer d'abord toute chambre 997 existante (avec ses bookings)
        cleanup_room(db_connection, 997)

        cursor.execute("""
            INSERT INTO room (room_number, id_type, is_available)
            VALUES (997, 1, 1)
        """)
        db_connection.commit()

        cursor.execute("""
            DELETE FROM room WHERE room_number = 997
        """)
        db_connection.commit()

        cursor.execute("""
            SELECT room_number FROM room WHERE room_number = 997
        """)
        assert cursor.fetchone() is None, "La chambre n'a pas été supprimée"

    def test_create_room_fail_with_duplicate_number(self, db_connection):
        """Vérifie qu'on peut créer deux chambres avec le même numéro (pas UNIQUE)"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO room (room_number, id_type, is_available)
            VALUES (996, 1, 1)
        """)
        db_connection.commit()

        cursor.execute("""
            INSERT INTO room (room_number, id_type, is_available)
            VALUES (996, 2, 0)
        """)
        db_connection.commit()

        cursor.execute("""
            SELECT COUNT(*) FROM room WHERE room_number = 996
        """)
        result = cursor.fetchone()
        assert result[0] == 2, "Le comportement attendu n'est pas respecté"
        cleanup_room(db_connection, 996)
        cleanup_room(db_connection, 996)


class TestRoomRoomTypeJoin:
    """Tests sur les jointures entre room et room_type"""

    def test_get_room_type_name(self, db_connection):
        """Récupère le type de la chambre via une jointure"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT rt.type_name
            FROM room r
            JOIN room_type rt ON r.id_type = rt.id_type
            WHERE r.room_number = 101
        """)
        result = cursor.fetchone()
        assert result is not None, "Impossible de récupérer le type de la chambre"


class TestRoomAdditional:
    """Tests complémentaires"""

    def test_read_room_by_id(self, db_connection):
        cursor = db_connection.cursor()
        cursor.execute("SELECT room_number FROM room WHERE id_room = 1")
        result = cursor.fetchone()
        assert result[0] == 101

    def test_is_available_boolean(self, db_connection):
        cursor = db_connection.cursor()
        cursor.execute("SELECT DISTINCT is_available FROM room")
        values = cursor.fetchall()
        for v in values:
            assert v[0] in (0, 1)

    def test_multiple_rooms_same_type(self, db_connection):
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO room (room_number, id_type, is_available)
            VALUES (910, 1, 1), (911, 1, 0)
        """)
        db_connection.commit()

        cursor.execute("""
            SELECT COUNT(*) FROM room WHERE id_type = 1
        """)
        result = cursor.fetchone()
        assert result[0] >= 2

        cleanup_room(db_connection, 910)
        cleanup_room(db_connection, 911)

    def test_room_booking_join(self, db_connection):
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT b.id_booking
            FROM room r
            JOIN booking b ON r.id_room = b.id_room
            WHERE r.room_number = 101
        """)
        assert cursor.fetchone() is not None

    def test_room_room_type_join(self, db_connection):
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT rt.type_name
            FROM room r
            JOIN room_type rt ON r.id_type = rt.id_type
            WHERE r.room_number = 102
        """)
        result = cursor.fetchone()
        assert result[0] == 'Deluxe'

    def test_delete_room_used_in_booking_fails(self, db_connection):
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("DELETE FROM room WHERE id_room = 1")
            db_connection.commit()
        db_connection.rollback()
