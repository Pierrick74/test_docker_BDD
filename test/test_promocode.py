import pytest
import mysql.connector


# Pour clean la bdd après les tests
def cleanup_promocode(db_connection, name_promocode):
    cursor = db_connection.cursor()
    cursor.execute("DELETE FROM promocode WHERE name_promocode = %s", (name_promocode,))
    db_connection.commit()


"""
Tests de la table promocode:
- Existence de table:    1
- Contraintes NOT NULL:  4
- Données de test:       2
- CRUD complet:          6
"""


class TestPromocodeTableStructure:
    """Tests sur la structure de la table promocode"""

    def test_promocode_table_exists(self, db_connection):
        """Vérifie que la table 'promocode' existe"""
        cursor = db_connection.cursor()
        cursor.execute("SHOW TABLES LIKE 'promocode'")
        assert cursor.fetchone() is not None, "La table 'promocode' n'existe pas"

    def test_name_promocode_is_required(self, db_connection):
        """Vérifie que name_promocode est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO promocode (reduction, start_date, end_date)
                VALUES (10.0, '2024-01-01', '2024-01-31')
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_reduction_is_required(self, db_connection):
        """Vérifie que reduction est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO promocode (name_promocode, start_date, end_date)
                VALUES ('TESTCODE', '2024-01-01', '2024-01-31')
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_start_date_is_required(self, db_connection):
        """Vérifie que start_date est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO promocode (name_promocode, reduction, end_date)
                VALUES ('TESTCODE', 10.0, '2024-01-31')
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_end_date_is_required(self, db_connection):
        """Vérifie que end_date est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO promocode (name_promocode, reduction, start_date)
                VALUES ('TESTCODE', 10.0, '2024-01-01')
            """)
            db_connection.commit()
        db_connection.rollback()


class TestPromocodeData:
    """Tests sur les données existantes de la table promocode"""

    def test_summer23_exists(self, db_connection):
        """Vérifie que le code promo SUMMER23 existe"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT name_promocode FROM promocode WHERE name_promocode = 'SUMMER23'
        """)
        assert cursor.fetchone() is not None, "Le code promo SUMMER23 n'existe pas"

    def test_blackfriday_does_not_exist(self, db_connection):
        """Vérifie que le code promo BLACKFRIDAY n'existe pas"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT name_promocode FROM promocode WHERE name_promocode = 'BLACKFRIDAY'
        """)
        assert cursor.fetchone() is None, "Le code promo BLACKFRIDAY existe"


class TestPromocodeCRUD:
    """Tests sur les opérations CRUD de la table promocode"""

    def test_create_promocode(self, db_connection):
        """Teste la création d'un code promo"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO promocode (name_promocode, reduction, start_date, end_date)
            VALUES ('TESTPROMO', 12.5, '2024-06-01', '2024-06-30')
        """)
        db_connection.commit()

        cursor.execute("""
            SELECT name_promocode FROM promocode WHERE name_promocode = 'TESTPROMO'
        """)
        assert cursor.fetchone() is not None, "La création du code promo a échoué"
        cleanup_promocode(db_connection, 'TESTPROMO')

    def test_read_promocode(self, db_connection):
        """Teste la lecture d'un code promo"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT reduction FROM promocode WHERE name_promocode = 'WINTER23'
        """)
        result = cursor.fetchone()
        assert result[0] == 15.0, "Impossible de lire la réduction"

    def test_update_promocode(self, db_connection):
        """Teste la mise à jour d'un code promo"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO promocode (name_promocode, reduction, start_date, end_date)
            VALUES ('UPDATEPROMO', 5.0, '2024-01-01', '2024-01-31')
        """)
        db_connection.commit()

        cursor.execute("""
            UPDATE promocode SET reduction = 20.0 WHERE name_promocode = 'UPDATEPROMO'
        """)
        db_connection.commit()

        cursor.execute("""
            SELECT reduction FROM promocode WHERE name_promocode = 'UPDATEPROMO'
        """)
        result = cursor.fetchone()
        assert result[0] == 20.0, "La mise à jour du code promo a échoué"
        cleanup_promocode(db_connection, 'UPDATEPROMO')

    def test_delete_promocode(self, db_connection):
        """Teste la suppression d'un code promo"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO promocode (name_promocode, reduction, start_date, end_date)
            VALUES ('DELETEPROMO', 10.0, '2024-01-01', '2024-01-31')
        """)
        db_connection.commit()

        cursor.execute("""
            DELETE FROM promocode WHERE name_promocode = 'DELETEPROMO'
        """)
        db_connection.commit()

        cursor.execute("""
            SELECT name_promocode FROM promocode WHERE name_promocode = 'DELETEPROMO'
        """)
        assert cursor.fetchone() is None, "Le code promo n'a pas été supprimé"

    def test_create_promocode_with_negative_reduction(self, db_connection):
        """Vérifie que la base accepte une réduction négative (aucune contrainte SQL)"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO promocode (name_promocode, reduction, start_date, end_date)
            VALUES ('NEGATIVEPROMO', -10.0, '2024-01-01', '2024-01-31')
        """)
        db_connection.commit()

        cursor.execute("""
            SELECT reduction FROM promocode WHERE name_promocode = 'NEGATIVEPROMO'
        """)
        result = cursor.fetchone()
        assert result[0] == -10.0, "La réduction négative n'a pas été insérée"
        cleanup_promocode(db_connection, 'NEGATIVEPROMO')
