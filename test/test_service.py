import pytest
import mysql.connector


#Pour clean la bdd apres le test
def cleanup_service(db_connection, name_service):
    cursor = db_connection.cursor()
    cursor.execute("DELETE FROM `service` WHERE name_service = %s", (name_service,))
    db_connection.commit()

"""
Tests de la table service:
- Existence de table:    1
- Contraintes NOT NULL:  3
- Données de test:       2
- CRUD complet:          5
- Jointure:              2
- Longueur max:          1
- ENUM:                  2
"""

class TestServiceTableStructure:
    """Tests sur la structure de la table service"""

    def test_service_table_exists(self, db_connection):
        """Vérifie que la table 'service' existe"""
        cursor = db_connection.cursor()
        cursor.execute("SHOW TABLES LIKE 'service'")
        assert cursor.fetchone() is not None, "La table 'service' n'existe pas"

    def test_price_service_is_required(self, db_connection):
        """Vérifie que price_service est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO `service` (name_service, price_mode)
                VALUES ('Test Service', 'PER_NIGHT')
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_name_service_is_required(self, db_connection):
        """Vérifie que name_service est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO `service` (price_service, price_mode)
                VALUES (100, 'PER_NIGHT')
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_default_price_mode(self, db_connection):
        """Vérifie le default mode de price_mode"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO `service` (price_service, name_service)
            VALUES (100, 'test')
            """)
        db_connection.commit()
        last_id = cursor.lastrowid

        cursor.execute("""
            SELECT price_mode
            FROM `service`
            WHERE id_service = %s
        """, (last_id,))
        result = cursor.fetchone()
        print(result[0])
        assert result[0] == 'ONE_TIME'



class TestServiceData:
    """Tests sur les données de la table service"""

    def test_breakfast_service_exists(self, db_connection):
        """Vérifie que le service petit-déjeuner existe"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT name_service, price_service
            FROM `service`
            WHERE id_service = '1'
        """)
        result = cursor.fetchone()
        print(result[0])
        assert result is not None, "Le service petit-déjeuner n'existe pas"
        assert result[0] == 'Petit déjeuner'


    def test_fake_service_not_exists(self, db_connection):
        """Vérifie qu'un service fictif n'existe pas"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT name_service
            FROM `service`
            WHERE name_service = 'ServiceInexistant'
        """)
        assert cursor.fetchone() is None, "Le service fictif existe"


class TestServiceCRUD:
    """Tests sur les opérations CRUD de la table service"""

    def test_create_new_service(self, db_connection):
        """Teste la création d'un nouveau service"""
        cursor = db_connection.cursor()
        new_service = (50, 'Spa Access', 'ONE_TIME')
        cursor.execute("""
            INSERT INTO `service` (price_service, name_service, price_mode)
            VALUES (%s, %s, %s)
        """, new_service)
        db_connection.commit()
        cursor.execute("""
            SELECT price_service, name_service, price_mode
            FROM `service`
            WHERE name_service = 'Spa Access'
        """)
        assert cursor.fetchone() is not None, "La création du service a échoué"
        cleanup_service(db_connection, 'Spa Access')

    def test_read_service(self, db_connection):
        """Teste la lecture d'un service"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT name_service
            FROM `service`
            WHERE id_service = 2
        """)
        result = cursor.fetchone()
        assert result[0] == 'Spa', "Impossible de lire le service"

    def test_update_service(self, db_connection):
        """Teste la modification d'un service"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO `service` (price_service, name_service, price_mode)
            VALUES (30, 'Test Update Service', 'PER_NIGHT')
        """)
        db_connection.commit()
        cursor.execute("""
            SELECT price_service FROM `service`
            WHERE name_service = 'Test Update Service'
        """)
        result = cursor.fetchone()
        assert result[0] == 30, "Le prix n'est pas 30"

        cursor.execute("""
            UPDATE `service` SET price_service = 45
            WHERE name_service = 'Test Update Service'
        """)
        db_connection.commit()
        cursor.execute("""
            SELECT price_service FROM `service`
            WHERE name_service = 'Test Update Service'
        """)
        result = cursor.fetchone()
        assert result[0] == 45, "Le prix n'est pas 45"
        cleanup_service(db_connection, 'Test Update Service')

    def test_delete_service(self, db_connection):
        """Teste la suppression d'un service"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO `service` (price_service, name_service, price_mode)
            VALUES (20, 'Service a Supprimer', 'ONE_TIME')
        """)
        db_connection.commit()

        cursor.execute("DELETE FROM `service` WHERE name_service = 'Service a Supprimer'")
        db_connection.commit()

        cursor.execute("""
            SELECT name_service FROM `service`
            WHERE name_service = 'Service a Supprimer'
        """)
        result = cursor.fetchone()
        assert result is None, "Le service n'a pas été supprimé"


class TestServiceBookingJoin:
    """Tests sur les jointures entre service et service_booking"""

    def test_get_service_from_booking(self, db_connection):
        """Récupère le service d'une réservation"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT s.name_service
            FROM service_booking sb
            JOIN `service` s ON sb.id_service = s.id_service
            WHERE sb.id_service_booking = 1
        """)
        result = cursor.fetchone()
        assert result is not None, "Impossible de récupérer le service de la réservation"

    def test_get_service_from_room_type(self, db_connection):
        """Récupère les services disponibles pour un type de chambre"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT s.name_service
            FROM service_room_type srt
            JOIN `service` s ON srt.id_service = s.id_service
            WHERE srt.id_type = 1
        """)
        result = cursor.fetchone()
        assert result is not None, "Impossible de récupérer les services du type de chambre"


class TestLimitationOfInput:
    """Tests sur les limites des champs de la table service"""

    def test_create_service_with_max_name_length(self, db_connection):
        """Teste la création d'un service avec le nom maximum (30 caractères)"""
        cursor = db_connection.cursor()
        max_name = 'A' * 30  # 30 caractères
        new_service = (100, max_name, 'PER_NIGHT')
        cursor.execute("""
            INSERT INTO `service` (price_service, name_service, price_mode)
            VALUES (%s, %s, %s)
        """, new_service)
        db_connection.commit()
        cursor.execute("""
            SELECT name_service FROM `service`
            WHERE name_service = %s
        """, (max_name,))
        result = cursor.fetchone()
        assert result is not None, "La création du service avec le nom maximum a échoué"
        assert result[0] == max_name, "Le nom du service n'a pas été enregistré correctement"
        cleanup_service(db_connection, max_name)


class TestPriceModeEnum:
    """Tests sur les valeurs ENUM de price_mode"""

    def test_all_price_modes_are_valid(self, db_connection):
        """Teste que toutes les valeurs ENUM sont acceptées"""
        cursor = db_connection.cursor()
        price_modes = ['PER_NIGHT', 'PER_PERSON_PER_NIGHT', 'ONE_TIME', 'PER_WEEK']

        for i, mode in enumerate(price_modes):
            name = f'Test Mode {mode}'
            cursor.execute("""
                INSERT INTO `service` (price_service, name_service, price_mode)
                VALUES (%s, %s, %s)
            """, (10 * (i + 1), name, mode))
            db_connection.commit()

            cursor.execute("""
                SELECT price_mode FROM `service`
                WHERE name_service = %s
            """, (name,))
            result = cursor.fetchone()
            assert result[0] == mode, f"Le mode {mode} n'a pas été enregistré correctement"
            cleanup_service(db_connection, name)

    def test_invalid_price_mode_rejected(self, db_connection):
        """Teste qu'une valeur ENUM invalide est rejetée"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO `service` (price_service, name_service, price_mode)
                VALUES (100, 'Invalid Mode Test', 'INVALID_MODE')
            """)
            db_connection.commit()
        db_connection.rollback()
