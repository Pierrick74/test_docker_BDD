import pytest
import mysql.connector


#Pour clean la bdd apres le test
def cleanup_option(db_connection, name_option):
    cursor = db_connection.cursor()
    cursor.execute("DELETE FROM `option` WHERE name_option = %s", (name_option,))
    db_connection.commit()

"""
Tests de la table option:
- Existence de table:    1
- Contraintes NOT NULL:  3
- Données de test:       2
- CRUD complet:          5
- Jointure:              2
- Longueur max:          1
- ENUM:                  2
"""

class TestOptionTableStructure:
    """Tests sur la structure de la table option"""

    def test_option_table_exists(self, db_connection):
        """Vérifie que la table 'option' existe"""
        cursor = db_connection.cursor()
        cursor.execute("SHOW TABLES LIKE 'option'")
        assert cursor.fetchone() is not None, "La table 'option' n'existe pas"

    def test_price_option_is_required(self, db_connection):
        """Vérifie que price_option est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO `option` (name_option, price_mode)
                VALUES ('Test Option', 'PER_NIGHT')
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_name_option_is_required(self, db_connection):
        """Vérifie que name_option est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO `option` (price_option, price_mode)
                VALUES (100, 'PER_NIGHT')
            """)
            db_connection.commit()
        db_connection.rollback()
    
    def test_default_price_mode(self, db_connection):
        """Vérifie le default mode de price_mode"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO `option` (price_option, name_option)
            VALUES (100, 'test')
            """)
        db_connection.commit()
        last_id = cursor.lastrowid

        cursor.execute("""
            SELECT price_mode
            FROM `option`
            WHERE id_option = %s
        """, (last_id,))
        result = cursor.fetchone()
        print(result[0])
        assert result[0] == 'ONE_TIME'

        

class TestOptionData:
    """Tests sur les données de la table option"""

    def test_breakfast_option_exists(self, db_connection):
        """Vérifie que l'option petit-déjeuner existe"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT name_option, price_option
            FROM `option`
            WHERE id_option = '1'
        """)
        result = cursor.fetchone()
        print(result[0])
        assert result is not None, "L'option petit-déjeuner n'existe pas"
        assert result[0] == 'Petit déjeuner'


    def test_fake_option_not_exists(self, db_connection):
        """Vérifie qu'une option fictive n'existe pas"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT name_option
            FROM `option`
            WHERE name_option = 'OptionInexistante'
        """)
        assert cursor.fetchone() is None, "L'option fictive existe"


class TestOptionCRUD:
    """Tests sur les opérations CRUD de la table option"""

    def test_create_new_option(self, db_connection):
        """Teste la création d'une nouvelle option"""
        cursor = db_connection.cursor()
        new_option = (50, 'Spa Access', 'ONE_TIME')
        cursor.execute("""
            INSERT INTO `option` (price_option, name_option, price_mode)
            VALUES (%s, %s, %s)
        """, new_option)
        db_connection.commit()
        cursor.execute("""
            SELECT price_option, name_option, price_mode
            FROM `option`
            WHERE name_option = 'Spa Access'
        """)
        assert cursor.fetchone() is not None, "La création de l'option a échoué"
        cleanup_option(db_connection, 'Spa Access')

    def test_read_option(self, db_connection):
        """Teste la lecture d'une option"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT name_option
            FROM `option`
            WHERE id_option = 2
        """)
        result = cursor.fetchone()
        assert result[0] == 'Spa', "Impossible de lire l'option"

    def test_update_option(self, db_connection):
        """Teste la modification d'une option"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO `option` (price_option, name_option, price_mode)
            VALUES (30, 'Test Update Option', 'PER_NIGHT')
        """)
        db_connection.commit()
        cursor.execute("""
            SELECT price_option FROM `option`
            WHERE name_option = 'Test Update Option'
        """)
        result = cursor.fetchone()
        assert result[0] == 30, "Le prix n'est pas 30"

        cursor.execute("""
            UPDATE `option` SET price_option = 45
            WHERE name_option = 'Test Update Option'
        """)
        db_connection.commit()
        cursor.execute("""
            SELECT price_option FROM `option`
            WHERE name_option = 'Test Update Option'
        """)
        result = cursor.fetchone()
        assert result[0] == 45, "Le prix n'est pas 45"
        cleanup_option(db_connection, 'Test Update Option')

    def test_delete_option(self, db_connection):
        """Teste la suppression d'une option"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO `option` (price_option, name_option, price_mode)
            VALUES (20, 'Option a Supprimer', 'ONE_TIME')
        """)
        db_connection.commit()

        cursor.execute("DELETE FROM `option` WHERE name_option = 'Option a Supprimer'")
        db_connection.commit()

        cursor.execute("""
            SELECT name_option FROM `option`
            WHERE name_option = 'Option a Supprimer'
        """)
        result = cursor.fetchone()
        assert result is None, "L'option n'a pas été supprimée"


class TestOptionBookingJoin:
    """Tests sur les jointures entre option et option_booking"""

    def test_get_option_from_booking(self, db_connection):
        """Récupère l'option d'une réservation"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT o.name_option
            FROM option_booking ob
            JOIN `option` o ON ob.id_option = o.id_option
            WHERE ob.id_option_booking = 1
        """)
        result = cursor.fetchone()
        assert result is not None, "Impossible de récupérer l'option de la réservation"

    def test_get_option_from_room_type(self, db_connection):
        """Récupère les options disponibles pour un type de chambre"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT o.name_option
            FROM option_room_type ort
            JOIN `option` o ON ort.id_option = o.id_option
            WHERE ort.id_type = 1
        """)
        result = cursor.fetchone()
        assert result is not None, "Impossible de récupérer les options du type de chambre"


class TestLimitationOfInput:
    """Tests sur les limites des champs de la table option"""

    def test_create_option_with_max_name_length(self, db_connection):
        """Teste la création d'une option avec le nom maximum (30 caractères)"""
        cursor = db_connection.cursor()
        max_name = 'A' * 30  # 30 caractères
        new_option = (100, max_name, 'PER_NIGHT')
        cursor.execute("""
            INSERT INTO `option` (price_option, name_option, price_mode)
            VALUES (%s, %s, %s)
        """, new_option)
        db_connection.commit()
        cursor.execute("""
            SELECT name_option FROM `option`
            WHERE name_option = %s
        """, (max_name,))
        result = cursor.fetchone()
        assert result is not None, "La création de l'option avec le nom maximum a échoué"
        assert result[0] == max_name, "Le nom de l'option n'a pas été enregistré correctement"
        cleanup_option(db_connection, max_name)


class TestPriceModeEnum:
    """Tests sur les valeurs ENUM de price_mode"""

    def test_all_price_modes_are_valid(self, db_connection):
        """Teste que toutes les valeurs ENUM sont acceptées"""
        cursor = db_connection.cursor()
        price_modes = ['PER_NIGHT', 'PER_PERSON_PER_NIGHT', 'ONE_TIME', 'PER_WEEK']

        for i, mode in enumerate(price_modes):
            name = f'Test Mode {mode}'
            cursor.execute("""
                INSERT INTO `option` (price_option, name_option, price_mode)
                VALUES (%s, %s, %s)
            """, (10 * (i + 1), name, mode))
            db_connection.commit()

            cursor.execute("""
                SELECT price_mode FROM `option`
                WHERE name_option = %s
            """, (name,))
            result = cursor.fetchone()
            assert result[0] == mode, f"Le mode {mode} n'a pas été enregistré correctement"
            cleanup_option(db_connection, name)

    def test_invalid_price_mode_rejected(self, db_connection):
        """Teste qu'une valeur ENUM invalide est rejetée"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO `option` (price_option, name_option, price_mode)
                VALUES (100, 'Invalid Mode Test', 'INVALID_MODE')
            """)
            db_connection.commit()
        db_connection.rollback()
