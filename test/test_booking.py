import pytest
import mysql.connector
import datetime



class TestBookingTableStructure:
    """Tests sur la structure de la table booking"""

    def test_booking_table_exists(self, db_connection):
        """Vérifie que la table 'booking' existe"""
        cursor = db_connection.cursor()
        cursor.execute("SHOW TABLES LIKE 'booking'")
        assert cursor.fetchone() is not None, "La table 'booking' n'existe pas"

    def test_id_client_is_required(self, db_connection):
            """Vérifie que id_client est obligatoire"""
            cursor = db_connection.cursor()
            with pytest.raises(mysql.connector.errors.DatabaseError):
                cursor.execute("""
                    INSERT INTO booking (id_room, begin_date, end_date, person_count, booking_price, is_payed, is_pro, payment_status, payment_token, id_promocode)
                    VALUES (1, '2002-07-06', '2026-01-21', 1, 1, TRUE, TRUE, 'PENDING', 'hhh', 1)
                """)
                db_connection.commit()
            db_connection.rollback()

    def test_id_room_is_required(self, db_connection):
            """Vérifie que id_room est obligatoire"""
            cursor = db_connection.cursor()
            with pytest.raises(mysql.connector.errors.DatabaseError):
                cursor.execute("""
                    INSERT INTO booking (id_client, begin_date, end_date, person_count, booking_price, is_payed, is_pro, payment_status, payment_token, id_promocode)
                    VALUES (1, '2002-07-06', '2026-01-21', 1, 1, TRUE, TRUE, 'PENDING', 'hhh', 1)
                """)
                db_connection.commit()
            db_connection.rollback()

    def test_begin_date_is_required(self, db_connection):
                """Vérifie que begin_date est obligatoire"""
                cursor = db_connection.cursor()
                with pytest.raises(mysql.connector.errors.DatabaseError):
                    cursor.execute("""
                        INSERT INTO booking (id_room, id_client, end_date, person_count, booking_price, is_payed, is_pro, payment_status, payment_token, id_promocode)
                        VALUES (1, 1, '2026-01-21', 1, 1, TRUE, TRUE, 'PENDING', 'hhh', 1)
                    """)
                    db_connection.commit()
                db_connection.rollback()



    def test_end_date_is_required(self, db_connection):
                """Vérifie que end_date est obligatoire"""
                cursor = db_connection.cursor()
                with pytest.raises(mysql.connector.errors.DatabaseError):
                    cursor.execute("""
                        INSERT INTO booking (id_room, id_client, begin_date, person_count, booking_price, is_payed, is_pro, payment_status, payment_token, id_promocode)
                        VALUES (1, 1, '2026-01-21', 1, 1, TRUE, TRUE, 'PENDING', 'hhh', 1)
                    """)
                    db_connection.commit()
                db_connection.rollback()


    def test_person_count_is_required(self, db_connection):
                """Vérifie que person_count est obligatoire"""
                cursor = db_connection.cursor()
                with pytest.raises(mysql.connector.errors.DatabaseError):
                    cursor.execute("""
                        INSERT INTO booking (id_room, id_client, begin_date, end_date, booking_price, is_payed, is_pro, payment_status, payment_token, id_promocode)
                        VALUES (1, 1, '05-01-2026', '2026-01-21', 1, TRUE, TRUE, 'PENDING', 'hhh', 1)
                    """)
                    db_connection.commit()
                db_connection.rollback()


    def test_booking_price_is_required(self, db_connection):
                """Vérifie que booking_price est obligatoire"""
                cursor = db_connection.cursor()
                with pytest.raises(mysql.connector.errors.DatabaseError):
                    cursor.execute("""
                        INSERT INTO booking (id_room, id_client, begin_date, end_date, person_count, is_payed, is_pro, payment_status, payment_token, id_promocode)
                        VALUES (1, 1, '05-01-2026', '2026-01-21', 1, TRUE, TRUE, 'PENDING', 'hhh', 1)
                    """)
                    db_connection.commit()
                db_connection.rollback()

    def test_is_payed_is_required(self, db_connection):
                """Vérifie que is_payed est obligatoire"""
                cursor = db_connection.cursor()
                with pytest.raises(mysql.connector.errors.DatabaseError):
                    cursor.execute("""
                        INSERT INTO booking (id_room, id_client, begin_date, end_date, person_count, booking_price, is_pro, payment_status, payment_token, id_promocode)
                        VALUES (1, 1, '2026-01-05', '2026-01-21', 1, 1, TRUE, 'PENDING', 'hhh', 1)
                    """)
                    db_connection.commit()
                db_connection.rollback()

    def test_is_pro_is_required(self, db_connection):
                """Vérifie que is_pro est obligatoire"""
                cursor = db_connection.cursor()
                with pytest.raises(mysql.connector.errors.DatabaseError):
                    cursor.execute("""
                        INSERT INTO booking (id_room, id_client, begin_date, end_date, person_count, booking_price, is_payed, payment_status, payment_token, id_promocode)
                        VALUES (1, 1, '2026-01-05', '2026-01-21', 1, 1, TRUE, 'PENDING', 'hhh', 1)
                    """)
                    db_connection.commit()
                db_connection.rollback()


    def test_payment_status_is_required(self, db_connection):
                """Vérifie que payment_status est obligatoire"""
                cursor = db_connection.cursor()
                with pytest.raises(mysql.connector.errors.DatabaseError):
                    cursor.execute("""
                        INSERT INTO booking (id_room, id_client, begin_date, end_date, person_count, booking_price, is_payed, is_pro, payment_token, id_promocode, payment_status)
                        VALUES (1, 1, '2026-01-05', '2026-01-21', 1, 1, TRUE, FALSE, 'hhh', 1, NULL)
                    """)
                    db_connection.commit()
                db_connection.rollback()


    def test_payment_token_is_required(self, db_connection):
                """Vérifie que payment_token est obligatoire"""
                cursor = db_connection.cursor()
                with pytest.raises(mysql.connector.errors.DatabaseError):
                    cursor.execute("""
                        INSERT INTO booking (id_room, id_client, begin_date, end_date, person_count, booking_price, is_payed, is_pro, payment_status, id_promocode)
                        VALUES (1, 1, '2026-01-05', '2026-01-21', 1, 1, TRUE, FALSE, 'PENDING', 1)
                    """)
                    db_connection.commit()
                db_connection.rollback()


    def test_id_promocode_is_nullable(self, db_connection):
        """Vérifie que id_promocode peut être NULL"""
        cursor = db_connection.cursor()

        cursor.execute("""
            INSERT INTO booking (
                id_room, id_client, begin_date, end_date,
                person_count, booking_price, is_payed,
                is_pro, payment_status, payment_token
            )
            VALUES (
                1, 1, '2026-01-05', '2026-01-21',
                1, 1, TRUE, FALSE, 'PENDING', 1
            )
        """)
        db_connection.commit()

        db_connection.rollback()


    def test_payment_status_dont_work_outisde_enum(self, db_connection):
                """Vérifie que payment_status bloque si on entre des valeurs qui ne sont pas dans l'enum"""
                cursor = db_connection.cursor()
                with pytest.raises(mysql.connector.errors.DatabaseError):
                    cursor.execute("""
                        INSERT INTO booking (id_room, id_client, begin_date, end_date, person_count, booking_price, is_payed, is_pro, payment_token, id_promocode, payment_status)
                        VALUES (1, 1, '2026-01-05', '2026-01-21', 1, 1, TRUE, FALSE, 'hhh', 1, 'jgjgjgtj')
                    """)
                    db_connection.commit()
                db_connection.rollback()


    def test_payment_status_pending(self, db_connection):

        cursor = db_connection.cursor()

        cursor.execute("""
            INSERT INTO booking (
                id_room, id_client, begin_date, end_date,
                person_count, booking_price, is_payed,
                is_pro, payment_status, payment_token, id_promocode
            )
            VALUES (
                1, 1, '2026-01-05', '2026-01-21',
                1, 1, TRUE, FALSE, 'PENDING', 1, 1
            )
        """)
        db_connection.commit()

        db_connection.rollback()


    def test_payment_status_authorized(self, db_connection):

        cursor = db_connection.cursor()

        cursor.execute("""
            INSERT INTO booking (
                id_room, id_client, begin_date, end_date,
                person_count, booking_price, is_payed,
                is_pro, payment_status, payment_token, id_promocode
            )
            VALUES (
                1, 1, '2026-01-05', '2026-01-21',
                1, 1, TRUE, FALSE, 'AUTHORIZED', 1, 1
            )
        """)
        db_connection.commit()

        db_connection.rollback()


    def test_payment_status_captured(self, db_connection):

        cursor = db_connection.cursor()

        cursor.execute("""
            INSERT INTO booking (
                id_room, id_client, begin_date, end_date,
                person_count, booking_price, is_payed,
                is_pro, payment_status, payment_token, id_promocode
            )
            VALUES (
                1, 1, '2026-01-05', '2026-01-21',
                1, 1, TRUE, FALSE, 'CAPTURED', 1, 1
            )
        """)
        db_connection.commit()

        db_connection.rollback()


    def test_payment_status_cancelled(self, db_connection):

        cursor = db_connection.cursor()

        cursor.execute("""
            INSERT INTO booking (
                id_room, id_client, begin_date, end_date,
                person_count, booking_price, is_payed,
                is_pro, payment_status, payment_token, id_promocode
            )
            VALUES (
                1, 1, '2026-01-05', '2026-01-21',
                1, 1, TRUE, FALSE, 'CANCELLED', 1, 1
            )
        """)
        db_connection.commit()

        db_connection.rollback()


    def test_payment_status_refunded(self, db_connection):

        cursor = db_connection.cursor()

        cursor.execute("""
            INSERT INTO booking (
                id_room, id_client, begin_date, end_date,
                person_count, booking_price, is_payed,
                is_pro, payment_status, payment_token, id_promocode
            )
            VALUES (
                1, 1, '2026-01-05', '2026-01-21',
                1, 1, TRUE, FALSE, 'REFUNDED', 1, 1
            )
        """)
        db_connection.commit()

        db_connection.rollback()

    def test_relation_client(self, db_connection):
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT c.id_client
            FROM booking b
            JOIN client c ON b.id_client = c.id_client
            WHERE b.id_booking = 1
        """)
        result = cursor.fetchone()
        assert result is not None, "relation client fail"


    def test_relation_service_booking(self, db_connection):
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT s.id_booking
            FROM booking b
            JOIN service_booking s ON b.id_booking = s.id_booking
            WHERE b.id_booking = 1
        """)
        result = cursor.fetchone()
        assert result is not None, "relation service_booking fail"


    def test_relation_room(self, db_connection):
        cursor = db_connection.cursor()
        cursor.execute("""
            SELECT r.id_room
            FROM booking b
            JOIN room r ON b.id_room = r.id_room
            WHERE b.id_booking = 1
        """)
        result = cursor.fetchone()
        assert result is not None, "relation room fail"


    def test_create_new_booking(self, db_connection):
        cursor = db_connection.cursor()
        new_booking = (               1, 1, '2026-01-05', '2026-01-21',
                                    1, 1, True, False, 'REFUNDED', 1, 1)
        cursor.execute("""
            INSERT INTO booking (id_room, id_client, begin_date, end_date,
                                                 person_count, booking_price, is_payed,
                                                 is_pro, payment_status, payment_token, id_promocode)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, new_booking)
        db_connection.commit()
        last_id = cursor.lastrowid
        cursor.execute("""
            SELECT id_room, id_client, begin_date, end_date,
                                                                    person_count, booking_price, is_payed,
                                                                    is_pro, payment_status, payment_token, id_promocode
            FROM booking
            WHERE id_room =%s AND id_client =%s AND begin_date =%s AND end_date =%s AND
                                                                   person_count =%s AND booking_price =%s AND is_payed =%s AND
                                                                   is_pro =%s AND payment_status =%s AND payment_token =%s AND id_promocode =%s
        """, new_booking)
        assert cursor.fetchone() is not None, "La création du nouveau booking a échoué"
        cursor.execute("DELETE FROM booking WHERE id_booking = %s", (last_id,))




    def test_update_booking(self, db_connection):
            cursor = db_connection.cursor()
            cursor.execute("""
                INSERT INTO booking (id_room, id_client, begin_date, end_date,
                                                                                     person_count, booking_price, is_payed,
                                                                                     is_pro, payment_status, payment_token, id_promocode)
                VALUES (               1, 1, '2026-01-05', '2026-01-21',
                                                           1, 1, True, False, 'REFUNDED', 1, 1)
            """)
            db_connection.commit()
            last_id = cursor.lastrowid
            cursor.execute("""
                SELECT begin_date FROM booking
                WHERE id_booking = %s
            """, (last_id,))
            result = cursor.fetchone()
            assert result[0] == datetime.date(2026, 1, 5), "la date est mauvaise"

            cursor.execute("""
                UPDATE booking SET begin_date = '2001-09-11'
                WHERE id_booking = %s
            """, (last_id,))
            db_connection.commit()
            cursor.execute("""
                SELECT begin_date FROM booking
                WHERE id_booking = %s
            """, (last_id,))
            result = cursor.fetchone()
            assert result[0] == datetime.date(2001, 9, 11), "mauvaise date updatée"
            cursor.execute("DELETE FROM booking WHERE id_booking = %s", (last_id,))


    def test_delete_booking(self, db_connection):
            cursor = db_connection.cursor()
            cursor.execute("""
                INSERT INTO booking (id_room, id_client, begin_date, end_date,
                                                                                                                         person_count, booking_price, is_payed,
                                                                                                                         is_pro, payment_status, payment_token, id_promocode)
                VALUES (1, 1, '2026-01-05', '2026-01-21',
                                                                           1, 1, True, False, 'REFUNDED', 1, 1)
            """)
            db_connection.commit()

            cursor.execute("DELETE FROM booking WHERE begin_date = '2026-01-05'")
            db_connection.commit()

            cursor.execute("""
                SELECT id_booking FROM booking
                WHERE begin_date = '2026-01-05'
            """)
            result = cursor.fetchone()
            assert result is None, "Le booking n'a pas été supprimé"



    def test_read_booking(self, db_connection):
        cursor = db_connection.cursor()
        cursor.execute("""
                SELECT begin_date
                FROM booking
                WHERE id_booking = 1
        """)
        result = cursor.fetchone()
        assert result[0] == datetime.date(2024,1,10), "impossible de lire"
