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
def cleanup_news(db_connection, news_title):
    cursor = db_connection.cursor()
    cursor.execute("DELETE FROM news WHERE news_title = %s", (news_title,))
    db_connection.commit()


"""
Tests de la table news:
- Existence de table:    1
- Contraintes NOT NULL:  4
- Données de test:       2
- CRUD complet:          5
"""

class TestNewsTableStructure:
    """Tests sur la structure de la table news"""

    def test_news_table_exists(self, db_connection):
        """Vérifie que la table 'news' existe"""
        cursor = db_connection.cursor()
        cursor.execute("SHOW TABLES LIKE 'news'")
        assert cursor.fetchone() is not None, "La table 'news' n'existe pas"

    def test_news_title_is_required(self, db_connection):
        """Vérifie que news_title est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO news (news_text, publication_date, is_published)
                VALUES ('Texte de test', '2024-01-01', 1)
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_news_text_is_required(self, db_connection):
        """Vérifie que news_text est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO news (news_title, publication_date, is_published)
                VALUES ('Titre Test', '2024-01-01', 1)
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_publication_date_is_required(self, db_connection):
        """Vérifie que publication_date est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO news (news_title, news_text, is_published)
                VALUES ('Titre Test', 'Texte de test', 1)
            """)
            db_connection.commit()
        db_connection.rollback()

    def test_is_published_is_required(self, db_connection):
        """Vérifie que is_published est obligatoire"""
        cursor = db_connection.cursor()
        with pytest.raises(mysql.connector.errors.DatabaseError):
            cursor.execute("""
                INSERT INTO news (news_title, news_text, publication_date)
                VALUES ('Titre Test', 'Texte de test', '2024-01-01')
            """)
            db_connection.commit()
        db_connection.rollback()


class TestNewsData:
    """Tests sur les données de la table news"""

    def test_ouverture_saison_news_exists(self, db_connection):
        """Vérifie que la news 'Ouverture saison 2024' existe"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT news_title, news_text, is_published
            FROM news
            WHERE news_title = 'Ouverture saison 2024'
        """)
        assert cursor.fetchone() is not None, "La news 'Ouverture saison 2024' n'existe pas"

    def test_fake_news_not_exists(self, db_connection):
        """Vérifie qu'une news fictive n'existe pas"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT news_title, news_text
            FROM news
            WHERE news_title = 'NewsInexistante'
        """)
        assert cursor.fetchone() is None, "La news fictive existe"


class TestNewsCRUD:
    """Tests sur les opérations CRUD de la table news"""

    def test_create_new_news(self, db_connection):
        """Teste la création d'une nouvelle news"""
        cursor = db_connection.cursor()
        new_news = ('News de Test', 'Ceci est un texte de test.', '2024-05-01', 1)
        cursor.execute("""
            INSERT INTO news (news_title, news_text, publication_date, is_published)
            VALUES (%s, %s, %s, %s)
        """, new_news)
        db_connection.commit()
        cursor.execute("""
            SELECT news_title, news_text, publication_date, is_published
            FROM news
            WHERE news_title = 'News de Test'
        """)
        assert cursor.fetchone() is not None, "La création de la news a échoué"
        cleanup_news(db_connection, 'News de Test')

    def test_read_news(self, db_connection):
        """Teste la lecture d'une news"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT news_title
            FROM news
            WHERE id_news = 1
        """)
        result = cursor.fetchone()
        assert result[0] == 'Ouverture saison 2024', "Impossible de lire la news"

    def test_update_news(self, db_connection):
        """Teste la modification d'une news"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO news (news_title, news_text, publication_date, is_published)
            VALUES ('News a Modifier', 'Texte initial.', '2024-05-01', 0)
        """)
        db_connection.commit()
        cursor.execute("""
            SELECT is_published FROM news
            WHERE news_title = 'News a Modifier'
        """)
        result = cursor.fetchone()
        assert result[0] == 0, "La news n'est pas non publiée"

        cursor.execute("""
            UPDATE news SET is_published = 1
            WHERE news_title = 'News a Modifier'
        """)
        db_connection.commit()
        cursor.execute("""
            SELECT is_published FROM news
            WHERE news_title = 'News a Modifier'
        """)
        result = cursor.fetchone()
        assert result[0] == 1, "La news n'est pas publiée"
        cleanup_news(db_connection, 'News a Modifier')

    def test_delete_news(self, db_connection):
        """Teste la suppression d'une news"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO news (news_title, news_text, publication_date, is_published)
            VALUES ('News a Supprimer', 'Texte temporaire.', '2024-05-01', 1)
        """)
        db_connection.commit()

        cursor.execute("DELETE FROM news WHERE news_title = 'News a Supprimer'")
        db_connection.commit()

        cursor.execute("""
            SELECT news_title FROM news
            WHERE news_title = 'News a Supprimer'
        """)
        result = cursor.fetchone()
        assert result is None, "La news n'a pas été supprimée"
