def test_create_new_user_for_test(db_connection):
    """Teste la création d'un nouvel utilisateur"""
    cursor = db_connection.cursor()
    new_user = ('test_performance', 'test_performance', 'test_performance@example.com', 'password123')
    
    cursor.execute("""
        INSERT INTO user (name_user, surname_user, email_user, password_user)
        VALUES (%s, %s, %s, %s)
    """, new_user)
    db_connection.commit()
    
    cursor.execute("SET profiling = 1")
    cursor.execute("""
        SELECT name_user, surname_user, email_user, password_user
        FROM user
        WHERE name_user = %s AND surname_user = %s AND email_user = %s AND password_user = %s
    """, new_user)
    result = cursor.fetchone()

    cursor.execute("SHOW PROFILES")
    for row in cursor.fetchall():
        print(f"Query {row[0]}: {row[1]:.6f}s - {row[2]}")

    assert result is not None, "La création du nouvel utilisateur a échoué"
    cleanup_user(db_connection, 'test_performance@example.com')

def cleanup_user(db_connection, email):
    cursor = db_connection.cursor()
    cursor.execute("DELETE FROM user WHERE email_user = %s", (email,))
    db_connection.commit()