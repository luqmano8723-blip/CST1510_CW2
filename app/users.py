import sqlite3
import bcrypt


def generate_hash(password):
    """Turn a plain password into a bcrypt hash (as text)."""
    password_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed_bytes = bcrypt.hashpw(password_bytes, salt)
    return hashed_bytes.decode("utf-8")

def is_valid_hash(password, hashed):
    """True if the password matches the stored hash."""
    password_bytes = password.encode("utf-8")
    hashed_bytes = hashed.encode("utf-8")
    return bcrypt.checkpw(password_bytes, hashed_bytes)

def add_user(conn, username, password_hash, role="user"):
    """INSERT one user. Raises sqlite3.IntegrityError if the username is taken."""
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, password_hash, role),
    )
    conn.commit()

def get_user(conn, username):
    """SELECT one user as (id, username, password_hash, role), or None if not found."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    return cur.fetchone()

def get_all_users(conn):
    """SELECT every user."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users")
    return cur.fetchall()

def update_role(conn, username, new_role):
    """UPDATE one user's role. WHERE makes sure only that user changes."""
    cur = conn.cursor()
    cur.execute("UPDATE users SET role = ? WHERE username = ?", (new_role, username))
    conn.commit()

def delete_user(conn, username):
    """DELETE one user. WHERE makes sure only that user is removed."""
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE username = ?", (username,))
    conn.commit()

def register_user(conn, username, password):
    """Add a new user. Returns (True or False, a message)."""
    username = username.strip()

    if username == "":
        return False, "Username cannot be empty."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    if len(password.encode("utf-8")) > 72:
        return False, "Password must be 72 bytes or fewer."

    hashed = generate_hash(password)
    try:
        add_user(conn, username, hashed)
    except sqlite3.IntegrityError:
        return False, "That username is already taken."

    return True, "Registered. You can log in now."

def login_user(conn, username, password):
    """Check a username and password. Returns (True or False, a message)."""
    if len(password.encode("utf-8")) > 72:
        return False, "Wrong username or password."

    user = get_user(conn, username.strip())

    if user is not None:
        if is_valid_hash(password, user[2]):
            return True, "Welcome back!"

    return False, "Wrong username or password."

def migrate_users_file(conn, path):
    """Copy users from the old users.txt file into the database."""
    if not path.exists():
        return 0

    added = 0
    with open(path, "r") as file:
        for line in file:
            line = line.strip()
            if line == "":
                continue
            parts = line.split(",", 1)
            name = parts[0]
            password_hash = parts[1]
            if get_user(conn, name) is None:
                add_user(conn, name, password_hash)
                added = added + 1
    return added

