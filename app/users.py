import sqlite3
import bcrypt

def generate_hash(password):
    password_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed_bytes = bcrypt.hashpw(password_bytes, salt)
    return hashed_bytes.decode("utf-8")

def is_valid_hash(password, hashed):
    password_bytes = password.encode("utf-8")
    hashed_bytes = hashed.encode("utf-8")
    return bcrypt.checkpw(password_bytes, hashed_bytes)

class User:
    def __init__(self, user_id, username, password_hash, role):
        self.id = user_id
        self.username = username
        self.password_hash = password_hash
        self.role = role

    def check_password(self, password):
        return is_valid_hash(password, self.password_hash)

def add_user(conn, username, password_hash, role="user"):
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, password_hash, role),
    )
    conn.commit()

def get_user(conn, username):
    cur = conn.cursor()
    cur.execute(
        "SELECT id, username, password_hash, role FROM users WHERE username = ?",
        (username,),
    )
    row = cur.fetchone()
    if row is None:
        return None
    return User(*row)

def get_all_users(conn):
    cur = conn.cursor()
    cur.execute("SELECT * FROM users")
    return cur.fetchall()

def update_role(conn, username, new_role):
    cur = conn.cursor()
    cur.execute("UPDATE users SET role = ? WHERE username = ?", (new_role, username))
    conn.commit()

def delete_user(conn, username):
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE username = ?", (username,))
    conn.commit()

def register_user(conn, username, password):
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
        return False, "This username is already taken."

    return True, "Registered. You can log in now."

def login_user(conn, username, password):
    """Check a username and password. Returns (True or False, a message)."""
    if len(password.encode("utf-8")) > 72:
        return False, "Wrong username or password please try again."

    user = get_user(conn, username.strip())

    if user is not None:
        if user.check_password(password):
            return True, "Welcome back user!"

    return False, "Wrong username or password please try again."

def migrate_users_file(conn, path):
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

