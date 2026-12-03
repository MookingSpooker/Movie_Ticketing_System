"""Ask for credentials and look up the account's role in MySQL"""

MAX_ATTEMPTS = 3


def find_user(connection, email, password):
    """Return the user when the email and password match, otherwise None"""
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT user_id, name, role, password "
            "FROM users WHERE email = %s",
            (email,),
        )
        row = cursor.fetchone()

    # End the read so later queries see fresh data
    connection.rollback()

    if row is None:
        return None

    user_id, name, role, stored_password = row

    # Compared in Python, so the check is case-sensitive
    if password != stored_password:
        return None

    return {"user_id": user_id, "name": name, "role": role}


def login(connection):
    """Ask for credentials until they match or the attempts run out"""
    for attempt in range(MAX_ATTEMPTS):
        email = input("Email: ").strip()
        password = input("Password: ")

        user = find_user(connection, email, password)

        if user is not None:
            print(f"Welcome {user['name']}! Your role: {user['role']}")
            return user

        print("Incorrect email or password")

    print("Too many failed attempts")
    return None
    