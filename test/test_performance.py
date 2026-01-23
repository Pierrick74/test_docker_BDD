
def test_count_bookings_clients_france(db_connection):
    """Teste la recherche du nombre de bookings des clients en France 5 fois"""
    cursor = db_connection.cursor()

    for i in range(5):
        cursor.execute("""
            EXPLAIN FORMAT=TREE
            SELECT r.id_room, r.room_number, rt.type_name, rt.price_room FROM room r JOIN room_type rt ON r.id_type = rt.id_type WHERE r.is_available = TRUE AND r.id_room NOT IN ( SELECT b.id_room FROM booking b WHERE b.begin_date < '2026-02-10' AND b.end_date > '2026-02-05' );
            """)
        result = cursor.fetchone()
        print(f"\nItération {i+1}:")
        print(result[0])
