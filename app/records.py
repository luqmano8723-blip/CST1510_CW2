import pandas as pd

TABLE = "records"

def load_csv(conn, csv_path):
    """Copy a CSV file into the records table. Replaces anything already there."""
    df = pd.read_csv(csv_path)
    df.to_sql(TABLE, conn, if_exists="replace", index=False)
    return len(df)


def get_columns(conn):
    """Return the column names of the records table as a list."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM " + TABLE + " LIMIT 0")  # no rows, just the headings
    names = []
    for column in cur.description:
        names.append(column[0])
    return names


def records_table_exists(conn):
    """Return whether the records table has been created."""
    cur = conn.cursor()
    cur.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
        (TABLE,),
    )
    return cur.fetchone() is not None


def get_all_records(conn):
    """Return every row as a pandas table. row_id is the first column."""
    return pd.read_sql("SELECT rowid AS row_id, * FROM " + TABLE, conn)


def count_records(conn):
    """Return how many rows are in the table."""
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM " + TABLE)
    return cur.fetchone()[0]


def _check_column(conn, column):
    """Stop if the column name is not a real column.
    Placeholders (?) only work for values, not column names, so we
    check column names against the real list before using them."""
    if column not in get_columns(conn):
        raise ValueError("Unknown column: " + str(column))


def search_records(conn, column, text):
    """Return rows where the column contains the text."""
    _check_column(conn, column)
    sql = "SELECT rowid AS row_id, * FROM " + TABLE + " WHERE " + column + " LIKE ?"
    return pd.read_sql(sql, conn, params=("%" + text + "%",))


def add_record(conn, values):
    """INSERT one row. 'values' is a dictionary like {"name": "alpha", "score": 5}."""
    names = []
    marks = []
    numbers = []
    for column in values:
        _check_column(conn, column)
        names.append(column)
        marks.append("?")
        numbers.append(values[column])

    sql = "INSERT INTO " + TABLE + " (" + ", ".join(names) + ") VALUES (" + ", ".join(marks) + ")"
    cur = conn.cursor()
    cur.execute(sql, tuple(numbers))
    conn.commit()


def update_record(conn, row_id, column, value):
    """UPDATE one value in one row. Returns how many rows changed (0 or 1)."""
    _check_column(conn, column)
    sql = "UPDATE " + TABLE + " SET " + column + " = ? WHERE rowid = ?"
    cur = conn.cursor()
    cur.execute(sql, (value, row_id))
    conn.commit()
    return cur.rowcount


def delete_record(conn, row_id):
    """DELETE one row. Returns how many rows were deleted (0 or 1)."""
    cur = conn.cursor()
    cur.execute("DELETE FROM " + TABLE + " WHERE rowid = ?", (row_id,))
    conn.commit()
    return cur.rowcount

