import pytest
import mysql.connector


# Pour clean la bdd après les tests
def cleanup_room_type(db_connection, type_name):
    cursor = db_connection.cursor()
    cursor.execute("DELETE FROM room_type WHERE type_name = %s", (type_name,))
    db_connection.commit()


"""
Tests de la table room_type:
- Existence de table:    1
- Contraintes NOT NULL:  4
- Données de test:       2
- CRUD complet:          6
"""


class TestRoomTypeTableStructure:
    """Tests sur la structure de la table room_type"""

    def test_room_type_table_exists(self, db_connection):
        """Vérifie que la table 'room_type' existe"""
        cursor = db_connection.cursor()
        cursor.execute("SHOW TABLES LIKE 'room_type'")
        assert cursor.fetchone() is not None, "La table 'room_type' n'existe pas"

    def test_price_room_is_required(self, db_connection):
        """Vérifie que price_room est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO room_type (capacity_room, size_room, type_name)
                VALUES (2, 20, 'TestType')
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_capacity_room_is_required(self, db_connection):
        """Vérifie que capacity_room est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO room_type (price_room, size_room, type_name)
                VALUES (100, 20, 'TestType')
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_size_room_is_required(self, db_connection):
        """Vérifie que size_room est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO room_type (price_room, capacity_room, type_name)
                VALUES (100, 2, 'TestType')
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_type_name_is_required(self, db_connection):
        """Vérifie que type_name est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO room_type (price_room, capacity_room, size_room)
                VALUES (100, 2, 20)
            """)
            db_connection.commit()
        db_connection.rollback()


class TestRoomTypeData:
    """Tests sur les données existantes de la table room_type"""

    def test_standard_room_type_exists(self, db_connection):
        """Vérifie que le type de chambre 'Standard' existe"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT type_name FROM room_type WHERE type_name = 'Standard'
        """)
        assert cursor.fetchone() is not None, "Le type 'Standard' n'existe pas"

    def test_presidential_room_type_does_not_exist(self, db_connection):
        """Vérifie que le type 'Presidential' n'existe pas"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT type_name FROM room_type WHERE type_name = 'Presidential'
        """)
        assert cursor.fetchone() is None, "Le type 'Presidential' existe"


class TestRoomTypeCRUD:
    """Tests sur les opérations CRUD de la table room_type"""

    def test_create_room_type(self, db_connection):
        """Teste la création d'un type de chambre"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO room_type (price_room, capacity_room, size_room, type_name)
            VALUES (180, 3, 35, 'TestType')
        """)
        db_connection.commit()

        cursor.execute("""
            SELECT type_name FROM room_type WHERE type_name = 'TestType'
        """)
        assert cursor.fetchone() is not None, "La création du type de chambre a échoué"
        cleanup_room_type(db_connection, 'TestType')

    def test_read_room_type(self, db_connection):
        """Teste la lecture d'un type de chambre"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT price_room FROM room_type WHERE type_name = 'Standard'
        """)
        result = cursor.fetchone()
        assert result[0] == 100, "Impossible de lire price_room"

    def test_update_room_type(self, db_connection):
        """Teste la mise à jour d'un type de chambre"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO room_type (price_room, capacity_room, size_room, type_name)
            VALUES (90, 1, 15, 'TempType')
        """)
        db_connection.commit()

        cursor.execute("""
            UPDATE room_type SET price_room = 95 WHERE type_name = 'TempType'
        """)
        db_connection.commit()

        cursor.execute("""
            SELECT price_room FROM room_type WHERE type_name = 'TempType'
        """)
        result = cursor.fetchone()
        assert result[0] == 95, "La mise à jour du type de chambre a échoué"
        cleanup_room_type(db_connection, 'TempType')

    def test_delete_room_type(self, db_connection):
        """Teste la suppression d'un type de chambre"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO room_type (price_room, capacity_room, size_room, type_name)
            VALUES (70, 1, 12, 'DeleteType')
        """)
        db_connection.commit()

        cursor.execute("""
            DELETE FROM room_type WHERE type_name = 'DeleteType'
        """)
        db_connection.commit()

        cursor.execute("""
            SELECT type_name FROM room_type WHERE type_name = 'DeleteType'
        """)
        assert cursor.fetchone() is None, "Le type de chambre n'a pas été supprimé"

    def test_create_room_type_with_negative_price(self, db_connection):
        """Vérifie que la base accepte un prix négatif (aucune contrainte SQL)"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO room_type (price_room, capacity_room, size_room, type_name)
            VALUES (-50, 1, 10, 'NegativePrice')
        """)
        db_connection.commit()

        cursor.execute("""
            SELECT price_room FROM room_type WHERE type_name = 'NegativePrice'
        """)
        result = cursor.fetchone()
        assert result[0] == -50, "Le prix négatif n'a pas été inséré"
        cleanup_room_type(db_connection, 'NegativePrice')
