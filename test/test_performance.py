
def test_count_bookings_clients_france(db_connection):
    """Teste la recherche du nombre de bookings des clients en France 5 fois"""
    cursor = db_connection.cursor()

    cursor.execute("SET profiling = 1")

    for i in range(5):
        cursor.execute("""
            SELECT COUNT(b.id_booking)
            FROM booking b
            JOIN client c ON b.id_client = c.id_client
            JOIN adress a ON c.id_personal_adress = a.id_adress
            WHERE a.country_name = 'France'
        """)
        result = cursor.fetchone()

        cursor.execute("SHOW PROFILES")
        profiles = cursor.fetchall()
        last_query_time = profiles[-1][1] if profiles else 0

        print(f"Itération {i + 1}: {result[0]} bookings trouvés - Temps: {last_query_time:.6f}s")

    cursor.execute("SHOW PROFILES")
    for row in cursor.fetchall():
        print(f"Query {row[0]}: {row[1]:.6f}s - {row[2]}")