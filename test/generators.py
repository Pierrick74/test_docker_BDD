from faker import Faker
from random import randint, choice
from datetime import timedelta

fake = Faker('fr_FR')

# =============================================================================
# CONFIGURATION - Modifier ces valeurs pour changer le nombre de donnees
# =============================================================================
NB_USERS = 1000           # Nombre total d'utilisateurs (1 admin, 2 employees, reste clients)
NB_ADRESSES = 1000        # Nombre d'adresses
NB_ROOM_TYPES = 50       # Nombre de types de chambre
NB_OPTIONS = 20          # Nombre d'options
NB_PROMOCODES = 100       # Nombre de codes promo
NB_NEWS = 2000            # Nombre d'actualites
NB_ROOMS = 50           # Nombre de chambres
NB_BOOKINGS = 4000        # Nombre de reservations
# =============================================================================


def generate_adress():
    return {
        'zipp_code': fake.postcode(),
        'street_name': fake.street_address(),
        'city_name': fake.city(),
        'country_name': fake.country()
    }


def generate_user(role='CLIENT'):
    return {
        'name_user': fake.first_name()[:40],
        'surname_user': fake.last_name()[:40],
        'email_user': fake.unique.email()[:50],
        'password_user': fake.password(length=20),
        'user_role': role
    }


def generate_room_type():
    types = ['Standard', 'Deluxe', 'Suite', 'Familiale', 'Prestige']
    return {
        'price_room': randint(50, 500),
        'capacity_room': randint(1, 6),
        'size_room': randint(15, 80),
        'type_name': choice(types)
    }


def generate_option():
    options = [
        ('Petit-dejeuner', 'PER_PERSON_PER_NIGHT'),
        ('Parking', 'PER_NIGHT'),
        ('Spa', 'ONE_TIME'),
        ('Wi-Fi Premium', 'PER_NIGHT'),
        ('Room Service', 'ONE_TIME'),
        ('Lit bebe', 'PER_NIGHT'),
        ('Navette aeroport', 'ONE_TIME'),
        ('Menage quotidien', 'PER_WEEK')
    ]
    name, mode = choice(options)
    return {
        'price_option': randint(5, 100),
        'name_option': name,
        'price_mode': mode
    }


def generate_promocode():
    start = fake.date_between(start_date='-30d', end_date='today')
    end = start + timedelta(days=randint(7, 60))
    return {
        'name_promocode': fake.bothify(text='PROMO-????-##')[:30],
        'reduction': round(randint(5, 50) / 100, 2),
        'start_date': start,
        'end_date': end
    }


def generate_news():
    return {
        'news_title': fake.sentence(nb_words=4)[:30],
        'news_text': fake.text(max_nb_chars=250),
        'publication_date': fake.date_between(start_date='-90d', end_date='today'),
        'is_published': choice([True, False])
    }


def generate_client(id_user, id_personal_adress, id_professional_adress=None):
    gdpr_date = fake.date_between(start_date='-2y', end_date='today')
    retention_date = gdpr_date + timedelta(days=365 * 3)
    has_review = choice([True, False])

    return {
        'id_user': id_user,
        'gender_client': choice(['M', 'F', 'OTHER']),
        'birthday_client': fake.date_of_birth(minimum_age=18, maximum_age=80),
        'id_personal_adress': id_personal_adress,
        'id_professional_adress': id_professional_adress,
        'phone_number': randint(100000000, 999999999),
        'review_title': fake.sentence(nb_words=3)[:30] if has_review else None,
        'review_text': fake.text(max_nb_chars=250) if has_review else None,
        'review_note': randint(1, 5) if has_review else None,
        'nb_booking': randint(0, 10),
        'gdpr_consent_date': gdpr_date,
        'data_retention_limit': retention_date,
        'is_anonymized': False,
        'review_created_at': fake.date_between(start_date=gdpr_date, end_date='today') if has_review else None,
        'revew_is_published': has_review
    }


def generate_room(id_type):
    return {
        'room_number': randint(100, 999),
        'id_type': id_type,
        'is_available': choice([True, False])
    }


def generate_booking(id_client, id_room, id_promocode=None):
    begin = fake.date_between(start_date='today', end_date='+90d')
    end = begin + timedelta(days=randint(1, 14))
    return {
        'id_client': id_client,
        'id_room': id_room,
        'begin_date': begin,
        'end_date': end,
        'person_count': randint(1, 4),
        'booking_price': randint(100, 2000),
        'is_payed': choice([True, False]),
        'is_pro': choice([True, False]),
        'id_promocode': id_promocode,
        'payment_status': choice(['PENDING', 'AUTHORIZED', 'CAPTURED', 'CANCELLED', 'REFUNDED']),
        'payment_token': fake.bothify(text='################')
    }


def generate_option_booking(id_booking, id_option):
    return {
        'id_booking': id_booking,
        'id_option': id_option,
        'option_quantity': randint(1, 5)
    }


def generate_option_room_type(id_type, id_option):
    return {
        'id_type': id_type,
        'id_option': id_option
    }


def seed_database(cursor):
    """
    Genere et insere toutes les donnees fake dans la base.
    Utilise les variables de configuration definies en haut du fichier.
    """
    # Listes temporaires pour les FK
    adress_ids = []
    user_ids = []
    room_type_ids = []
    option_ids = []
    promocode_ids = []
    client_ids = []
    room_ids = []
    booking_ids = []

    # 1. Adresses
    print(f"Insertion de {NB_ADRESSES} adresses...")
    for _ in range(NB_ADRESSES):
        data = generate_adress()
        cursor.execute("""
            INSERT INTO adress (zipp_code, street_name, city_name, country_name)
            VALUES (%(zipp_code)s, %(street_name)s, %(city_name)s, %(country_name)s)
        """, data)
        adress_ids.append(cursor.lastrowid)

    # 2. Users
    print(f"Insertion de {NB_USERS} utilisateurs...")
    for i in range(NB_USERS):
        role = 'ADMIN' if i == 0 else ('EMPLOYEE' if i < 3 else 'CLIENT')
        data = generate_user(role)
        cursor.execute("""
            INSERT INTO user (name_user, surname_user, email_user, password_user, user_role)
            VALUES (%(name_user)s, %(surname_user)s, %(email_user)s, %(password_user)s, %(user_role)s)
        """, data)
        user_ids.append(cursor.lastrowid)

    # 3. Room types
    print(f"Insertion de {NB_ROOM_TYPES} types de chambre...")
    for _ in range(NB_ROOM_TYPES):
        data = generate_room_type()
        cursor.execute("""
            INSERT INTO room_type (price_room, capacity_room, size_room, type_name)
            VALUES (%(price_room)s, %(capacity_room)s, %(size_room)s, %(type_name)s)
        """, data)
        room_type_ids.append(cursor.lastrowid)

    # 4. Options
    print(f"Insertion de {NB_OPTIONS} options...")
    for _ in range(NB_OPTIONS):
        data = generate_option()
        cursor.execute("""
            INSERT INTO `option` (price_option, name_option, price_mode)
            VALUES (%(price_option)s, %(name_option)s, %(price_mode)s)
        """, data)
        option_ids.append(cursor.lastrowid)

    # 5. Promocodes
    print(f"Insertion de {NB_PROMOCODES} codes promo...")
    for _ in range(NB_PROMOCODES):
        data = generate_promocode()
        cursor.execute("""
            INSERT INTO promocode (name_promocode, reduction, start_date, end_date)
            VALUES (%(name_promocode)s, %(reduction)s, %(start_date)s, %(end_date)s)
        """, data)
        promocode_ids.append(cursor.lastrowid)

    # 6. News
    print(f"Insertion de {NB_NEWS} actualites...")
    for _ in range(NB_NEWS):
        data = generate_news()
        cursor.execute("""
            INSERT INTO news (news_title, news_text, publication_date, is_published)
            VALUES (%(news_title)s, %(news_text)s, %(publication_date)s, %(is_published)s)
        """, data)

    # 7. Clients (seulement les users CLIENT, donc a partir de l'index 3)
    nb_clients = NB_USERS - 3  # On retire admin + 2 employees
    print(f"Insertion de {nb_clients} clients...")
    for i, user_id in enumerate(user_ids):
        if i >= 3:  # Skip ADMIN et EMPLOYEE
            personal_adress = choice(adress_ids)
            pro_adress = choice(adress_ids) if choice([True, False]) else None

            data = generate_client(user_id, personal_adress, pro_adress)
            cursor.execute("""
                INSERT INTO client (id_user, gender_client, birthday_client, id_personal_adress,
                    id_professional_adress, phone_number, review_title, review_text, review_note,
                    nb_booking, gdpr_consent_date, data_retention_limit, is_anonymized,
                    review_created_at, revew_is_published)
                VALUES (%(id_user)s, %(gender_client)s, %(birthday_client)s, %(id_personal_adress)s,
                    %(id_professional_adress)s, %(phone_number)s, %(review_title)s, %(review_text)s,
                    %(review_note)s, %(nb_booking)s, %(gdpr_consent_date)s, %(data_retention_limit)s,
                    %(is_anonymized)s, %(review_created_at)s, %(revew_is_published)s)
            """, data)
            client_ids.append(cursor.lastrowid)

    # 8. Rooms
    print(f"Insertion de {NB_ROOMS} chambres...")
    for i in range(NB_ROOMS):
        type_id = room_type_ids[i % len(room_type_ids)]
        data = generate_room(type_id)
        cursor.execute("""
            INSERT INTO room (room_number, id_type, is_available)
            VALUES (%(room_number)s, %(id_type)s, %(is_available)s)
        """, data)
        room_ids.append(cursor.lastrowid)

    # 9. Option-Room-Type associations
    print("Insertion des associations option-room-type...")
    for type_id in room_type_ids:
        for option_id in option_ids[:randint(2, 5)]:
            data = generate_option_room_type(type_id, option_id)
            cursor.execute("""
                INSERT INTO option_room_type (id_type, id_option)
                VALUES (%(id_type)s, %(id_option)s)
            """, data)

    # 10. Bookings
    print(f"Insertion de {NB_BOOKINGS} reservations...")
    for _ in range(NB_BOOKINGS):
        client_id = choice(client_ids)
        room_id = choice(room_ids)
        promo_id = choice(promocode_ids) if choice([True, False]) else None

        data = generate_booking(client_id, room_id, promo_id)
        cursor.execute("""
            INSERT INTO booking (id_client, id_room, begin_date, end_date, person_count,
                booking_price, is_payed, is_pro, id_promocode, payment_status, payment_token)
            VALUES (%(id_client)s, %(id_room)s, %(begin_date)s, %(end_date)s, %(person_count)s,
                %(booking_price)s, %(is_payed)s, %(is_pro)s, %(id_promocode)s, %(payment_status)s,
                %(payment_token)s)
        """, data)
        booking_ids.append(cursor.lastrowid)

    # 11. Option-Booking associations
    print("Insertion des associations option-booking...")
    for booking_id in booking_ids:
        for option_id in option_ids[:randint(0, 3)]:
            data = generate_option_booking(booking_id, option_id)
            cursor.execute("""
                INSERT INTO option_booking (id_booking, id_option, option_quantity)
                VALUES (%(id_booking)s, %(id_option)s, %(option_quantity)s)
            """, data)

    print("Generation terminee!")
