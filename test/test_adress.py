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
def cleanup_adress(db_connection, street_name):
    cursor = db_connection.cursor()
    cursor.execute("DELETE FROM adress WHERE street_name = %s", (street_name,))
    db_connection.commit()

"""
Tests de la table adress:
- Existence de table:    1
- Contraintes NOT NULL:  4
- Données de test:       2
- CRUD complet:          5
- Jointure:              2
- Longueur max:          3
"""

class TestAdressTableStructure:
    """Tests sur la structure de la table adress"""

    def test_adress_table_exists(self, db_connection):
        """Vérifie que la table 'adress' existe"""
        cursor = db_connection.cursor()
        cursor.execute("SHOW TABLES LIKE 'adress'")
        assert cursor.fetchone() is not None, "La table 'adress' n'existe pas"

    def test_zipp_code_is_required(self, db_connection):
        """Vérifie que zipp_code est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO adress (street_name, city_name, country_name)
                VALUES ('Rue de Test', 'TestVille', 'France')
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_street_name_is_required(self, db_connection):
        """Vérifie que street_name est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO adress (zipp_code, city_name, country_name)
                VALUES ('75000', 'TestVille', 'France')
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_city_name_is_required(self, db_connection):
        """Vérifie que city_name est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO adress (zipp_code, street_name, country_name)
                VALUES ('75000', 'Rue de Test', 'France')
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_country_name_is_required(self, db_connection):
        """Vérifie que country_name est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO adress (zipp_code, street_name, city_name)
                VALUES ('75000', 'Rue de Test', 'TestVille')
            """)
            db_connection.commit()
        db_connection.rollback()


class TestAdressData:
    """Tests sur les données de la table adress"""

    def test_paris_adress_exists(self, db_connection):
        """Vérifie que l'adresse de Paris existe"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT zipp_code, street_name, city_name
            FROM adress
            WHERE city_name = 'Paris' AND zipp_code = '75001'
        """)
        assert cursor.fetchone() is not None, "L'adresse de Paris n'existe pas"

    def test_fake_adress_not_exists(self, db_connection):
        """Vérifie qu'une adresse fictive n'existe pas"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT zipp_code, street_name, city_name
            FROM adress
            WHERE city_name = 'VilleInexistante'
        """)
        assert cursor.fetchone() is None, "L'adresse fictive existe"


class TestAdressCRUD:
    """Tests sur les opérations CRUD de la table adress"""

    def test_create_new_adress(self, db_connection):
        """Teste la création d'une nouvelle adresse"""
        cursor = db_connection.cursor()
        new_adress = ('74000', 'Rue du Test', 'Annecy', 'France')
        cursor.execute("""
            INSERT INTO adress (zipp_code, street_name, city_name, country_name)
            VALUES (%s, %s, %s, %s)
        """, new_adress)
        db_connection.commit()
        cursor.execute("""
            SELECT zipp_code, street_name, city_name, country_name
            FROM adress
            WHERE street_name = 'Rue du Test'
        """)
        assert cursor.fetchone() is not None, "La création de l'adresse a échoué"
        cleanup_adress(db_connection, 'Rue du Test')

    def test_read_adress(self, db_connection):
        """Teste la lecture d'une adresse"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT city_name
            FROM adress
            WHERE id_adress = 1
        """)
        result = cursor.fetchone()
        assert result[0] == 'Paris', "Impossible de lire l'adresse"

    def test_update_adress(self, db_connection):
        """Teste la modification d'une adresse"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO adress (zipp_code, street_name, city_name, country_name)
            VALUES ('74000', 'Rue du Test', 'Annecy', 'France')
        """)
        db_connection.commit()
        cursor.execute("""
            SELECT city_name FROM adress
            WHERE street_name = 'Rue du Test'
        """)
        result = cursor.fetchone()
        assert result[0] == 'Annecy', "La ville n'est pas Annecy"

        cursor.execute("""
            UPDATE adress SET city_name = 'Chambery'
            WHERE street_name = 'Rue du Test'
        """)
        db_connection.commit()
        cursor.execute("""
            SELECT city_name FROM adress
            WHERE street_name = 'Rue du Test'
        """)
        result = cursor.fetchone()
        assert result[0] == 'Chambery', "La ville n'est pas Chambery"
        cleanup_adress(db_connection, 'Rue du Test')

    def test_delete_adress(self, db_connection):
        """Teste la suppression d'une adresse"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO adress (zipp_code, street_name, city_name, country_name)
            VALUES ('74000', 'Rue a Supprimer', 'Annecy', 'France')
        """)
        db_connection.commit()

        cursor.execute("DELETE FROM adress WHERE street_name = 'Rue a Supprimer'")
        db_connection.commit()

        cursor.execute("""
            SELECT city_name FROM adress
            WHERE street_name = 'Rue a Supprimer'
        """)
        result = cursor.fetchone()
        assert result is None, "L'adresse n'a pas été supprimée"


class TestAdressClientJoin:
    """Tests sur les jointures entre adress et client"""

    def test_get_client_personal_adress(self, db_connection):
        """Récupère l'adresse personnelle d'un client"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT a.city_name
            FROM client c
            JOIN adress a ON c.id_personal_adress = a.id_adress
            WHERE c.id_client = 1
        """)
        result = cursor.fetchone()
        assert result is not None, "Impossible de récupérer l'adresse du client"
        assert result[0] == 'Paris', "La ville n'est pas Paris"

    def test_get_client_pro_adress(self, db_connection):
        """Récupère l'adresse personnelle d'un client"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT a.city_name
            FROM client c
            JOIN adress a ON c.id_professional_adress = a.id_adress
            WHERE c.id_client = 1
        """)
        result = cursor.fetchone()
        assert result is not None, "Impossible de récupérer l'adresse du client"
        assert result[0] == 'Lyon', "La ville n'est pas Lyon"


class TestLimitationOfInput:
    """Tests sur les limites des champs de la table adress avec des valeurs extrêmes"""

    def test_create_adress_with_longest_street_name(self, db_connection):
        """Teste la création d'une adresse avec le nom de rue le plus long au monde (Pays de Galles)"""
        cursor = db_connection.cursor()
        longest_street = 'Llanfairpwllgwyngyllgogerychwyrndrobwllllantysiliogogogoch'
        new_adress = ('LL61', longest_street, 'Anglesey', 'Royaume-Uni')
        cursor.execute("""
            INSERT INTO adress (zipp_code, street_name, city_name, country_name)
            VALUES (%s, %s, %s, %s)
        """, new_adress)
        db_connection.commit()
        cursor.execute("""
            SELECT street_name FROM adress
            WHERE street_name = %s
        """, (longest_street,))
        result = cursor.fetchone()
        assert result is not None, "La création de l'adresse avec le nom de rue le plus long a échoué"
        assert result[0] == longest_street, "Le nom de rue n'a pas été enregistré correctement"
        cleanup_adress(db_connection, longest_street)

    def test_create_adress_with_longest_city_name(self, db_connection):
        """Teste la création d'une adresse avec le nom de ville le plus long au monde (Nouvelle-Zélande)"""
        cursor = db_connection.cursor()
        longest_city = 'Taumatawhakatangihangakoauauotamateaturipukakapikimaungahoronukupokaiwhenuakitanatahu'
        street_name = 'Test Street NZ'
        new_adress = ('4377', street_name, longest_city, 'Nouvelle-Zélande')
        cursor.execute("""
            INSERT INTO adress (zipp_code, street_name, city_name, country_name)
            VALUES (%s, %s, %s, %s)
        """, new_adress)
        db_connection.commit()
        cursor.execute("""
            SELECT city_name FROM adress
            WHERE street_name = %s
        """, (street_name,))
        result = cursor.fetchone()
        assert result is not None, "La création de l'adresse avec le nom de ville le plus long a échoué"
        assert result[0] == longest_city, "Le nom de ville n'a pas été enregistré correctement"
        cleanup_adress(db_connection, street_name)

    def test_create_adress_with_longest_country_name(self, db_connection):
        """Teste la création d'une adresse avec le nom de pays le plus long au monde"""
        cursor = db_connection.cursor()
        longest_country = "Royaume-Uni de Grande-Bretagne et d'Irlande du Nord"
        street_name = 'Test Street UK'
        new_adress = ('SW1A 1AA', street_name, 'London', longest_country)
        cursor.execute("""
            INSERT INTO adress (zipp_code, street_name, city_name, country_name)
            VALUES (%s, %s, %s, %s)
        """, new_adress)
        db_connection.commit()
        cursor.execute("""
            SELECT country_name FROM adress
            WHERE street_name = %s
        """, (street_name,))
        result = cursor.fetchone()
        assert result is not None, "La création de l'adresse avec le nom de pays le plus long a échoué"
        assert result[0] == longest_country, "Le nom de pays n'a pas été enregistré correctement"
        cleanup_adress(db_connection, street_name)
