import pytest
import mysql.connector
from datetime import date

# Fonctions utilitaires pour nettoyer les données après les tests
def cleanup_booking(db_connection, booking_id):
    cursor = db_connection.cursor()
    cursor.execute("DELETE FROM service_booking WHERE id_booking = %s", (booking_id,))
    cursor.execute("DELETE FROM booking WHERE id_booking = %s", (booking_id,))
    db_connection.commit()

def cleanup_news(db_connection, news_id):
    cursor = db_connection.cursor()
    cursor.execute("DELETE FROM news WHERE id_news = %s", (news_id,))
    db_connection.commit()


class TestRoomAvailability:
    """Tests de la disponibilité des chambres"""

    def test_available_rooms_query(self, db_connection):
        """Vérifie que la requête pour les chambres disponibles retourne un résultat"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT r.id_room, r.room_number, rt.type_name, rt.price_room 
            FROM room r 
            JOIN room_type rt ON r.id_type = rt.id_type 
            WHERE r.is_available = TRUE 
            AND r.id_room NOT IN (
                SELECT b.id_room 
                FROM booking b 
                WHERE b.begin_date < %s AND b.end_date > %s
            )
        """, ('2026-02-10', '2026-02-05'))
        result = cursor.fetchall()
        assert result is not None, "La requête des chambres disponibles n'a rien retourné"


class TestBookingCRUD:
    """Tests CRUD et calculs pour la table booking"""

    def test_create_booking(self, db_connection):
        """Teste la création d'une réservation"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO booking (id_client, id_room, begin_date, end_date, person_count, booking_price, is_payed, is_pro, payment_status, payment_token)
            VALUES (1, 1, '2026-02-05', '2026-02-10', 2, 850, FALSE, FALSE, 'PENDING', 'PAY123456789')
        """)
        db_connection.commit()
        cursor.execute("""
            SELECT id_booking, booking_price, payment_status
            FROM booking 
            WHERE payment_token = 'PAY123456789'
        """)
        result = cursor.fetchone()
        assert result is not None, "Échec de la création de la réservation"
        booking_id = result[0]
        cleanup_booking(db_connection, booking_id)

    def test_service_booking_association(self, db_connection):
        """Teste l'association de services à une réservation"""
        cursor = db_connection.cursor()
        # Crée une réservation temporaire
        cursor.execute("""
            INSERT INTO booking (id_client, id_room, begin_date, end_date, person_count, booking_price, is_payed, is_pro, payment_status, payment_token)
            VALUES (1, 1, '2026-02-05', '2026-02-10', 2, 850, FALSE, FALSE, 'PENDING', 'TEMP123')
        """)
        db_connection.commit()
        cursor.execute("SELECT id_booking FROM booking WHERE payment_token = 'TEMP123'")
        booking_id = cursor.fetchone()[0]

        # Associe des services
        cursor.execute("""
            INSERT INTO service_booking (id_booking, id_service, service_quantity)
            VALUES (%s, 2, 1), (%s, 4, 2)
        """, (booking_id, booking_id))
        db_connection.commit()

        cursor.execute("SELECT COUNT(*) FROM service_booking WHERE id_booking = %s", (booking_id,))
        count = cursor.fetchone()[0]
        assert count == 2, "L'association des services a échoué"

        cleanup_booking(db_connection, booking_id)

    def test_update_payment_status(self, db_connection):
        """Teste la mise à jour du statut de paiement d'une réservation"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO booking (id_client, id_room, begin_date, end_date, person_count, booking_price, is_payed, is_pro, payment_status, payment_token)
            VALUES (1, 1, '2026-02-05', '2026-02-10', 2, 850, FALSE, FALSE, 'PENDING', 'PAYUPD123')
        """)
        db_connection.commit()
        cursor.execute("SELECT id_booking FROM booking WHERE payment_token = 'PAYUPD123'")
        booking_id = cursor.fetchone()[0]

        cursor.execute("""
            UPDATE booking SET payment_status = 'CAPTURED', is_payed = TRUE WHERE id_booking = %s
        """, (booking_id,))
        db_connection.commit()

        cursor.execute("SELECT is_payed, payment_status FROM booking WHERE id_booking = %s", (booking_id,))
        result = cursor.fetchone()
        assert result[0] == 1 and result[1] == 'CAPTURED', "Échec de la mise à jour du paiement"

        cleanup_booking(db_connection, booking_id)

    def test_update_booking_price(self, db_connection):
        """Teste la mise à jour du prix total d'une réservation"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO booking (id_client, id_room, begin_date, end_date, person_count, booking_price, is_payed, is_pro, payment_status, payment_token)
            VALUES (1, 1, '2026-02-05', '2026-02-10', 2, 850, FALSE, FALSE, 'PENDING', 'PRICE123')
        """)
        db_connection.commit()
        cursor.execute("SELECT id_booking FROM booking WHERE payment_token = 'PRICE123'")
        booking_id = cursor.fetchone()[0]

        cursor.execute("UPDATE booking SET booking_price = booking_price + 120 WHERE id_booking = %s", (booking_id,))
        db_connection.commit()

        cursor.execute("SELECT booking_price FROM booking WHERE id_booking = %s", (booking_id,))
        price = cursor.fetchone()[0]
        assert price == 970, "Prix mis à jour incorrectement"

        cleanup_booking(db_connection, booking_id)


class TestServiceQueries:
    """Tests pour les services et le calcul des prix"""

    def test_display_available_services(self, db_connection):
        """Teste l'affichage des services disponibles pour un type de chambre"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT s.id_service, s.name_service, s.price_service, s.price_mode
            FROM `service` s
            JOIN service_room_type srt ON s.id_service = srt.id_service
            WHERE srt.id_type = 2
        """)
        result = cursor.fetchall()
        assert len(result) > 0, "Aucun service disponible pour le type de chambre 2"

    def test_service_price_per_night(self, db_connection):
        """Teste le calcul du prix d'un service par nuit"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT s.name_service, s.price_service * DATEDIFF('2026-02-10', '2026-02-05') AS prix_service
            FROM `service` s
            WHERE s.id_service = 2
        """)
        result = cursor.fetchone()
        assert result is not None, "Échec du calcul du prix du service"


class TestNewsCRUD:
    """Tests pour les actualités"""

    def test_create_news(self, db_connection):
        """Teste la création d'une actualité"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO news (news_title, news_text, publication_date, is_published)
            VALUES ('Offre spéciale été', 'Bénéficiez de -20% sur toutes les réservations.', CURRENT_DATE, TRUE)
        """)
        db_connection.commit()
        cursor.execute("SELECT id_news FROM news WHERE news_title = 'Offre spéciale été'")
        news_id = cursor.fetchone()[0]
        assert news_id is not None, "Échec de la création de l'actualité"
        cleanup_news(db_connection, news_id)

    def test_update_news(self, db_connection):
        """Teste la mise à jour d'une actualité"""
        cursor = db_connection.cursor()
        cursor.execute("""
            INSERT INTO news (news_title, news_text, publication_date, is_published)
            VALUES ('Promo test', 'Test -20%', CURRENT_DATE, TRUE)
        """)
        db_connection.commit()
        cursor.execute("SELECT id_news FROM news WHERE news_title = 'Promo test'")
        news_id = cursor.fetchone()[0]

        cursor.execute("""
            UPDATE news SET news_text = 'Test -25%', publication_date = CURRENT_DATE WHERE id_news = %s
        """, (news_id,))
        db_connection.commit()

        cursor.execute("SELECT news_text FROM news WHERE id_news = %s", (news_id,))
        result = cursor.fetchone()[0]
        assert result == 'Test -25%', "Échec de la mise à jour de l'actualité"

        cleanup_news(db_connection, news_id)

    def test_display_published_news(self, db_connection):
        """Teste l'affichage des actualités publiées"""
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT news_title, news_text, publication_date 
            FROM news 
            WHERE is_published = TRUE 
            ORDER BY publication_date DESC
        """)
        result = cursor.fetchall()
        assert len(result) > 0, "Aucune actualité publiée trouvée"
