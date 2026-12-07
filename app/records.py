import pandas as pd

TABLE = "records"

def load_csv(conn, csv_path):
    df = pd.read_csv(csv_path)
    df.to_sql(TABLE, conn, if_exists="replace", index=False)
    return len(df)


def get_columns(conn):
    cur = conn.cursor()
    cur.execute("SELECT * FROM " + TABLE + " LIMIT 0")  # no rows, just the headings
    names = []
    for column in cur.description:
        names.append(column[0])
    return names


def records_table_exists(conn):
    cur = conn.cursor()
    cur.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
        (TABLE,),
    )
    return cur.fetchone() is not None


def get_all_records(conn):
    return pd.read_sql("SELECT rowid AS row_id, * FROM " + TABLE, conn)


def count_records(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM " + TABLE)
    return cur.fetchone()[0]


def _check_column(conn, column):
    if column not in get_columns(conn):
        raise ValueError("Unknown column: " + str(column))


def search_records(conn, column, text):
    _check_column(conn, column)
    sql = "SELECT rowid AS row_id, * FROM " + TABLE + " WHERE " + column + " LIKE ?"
    return pd.read_sql(sql, conn, params=("%" + text + "%",))


def add_record(conn, values):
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
    _check_column(conn, column)
    sql = "UPDATE " + TABLE + " SET " + column + " = ? WHERE rowid = ?"
    cur = conn.cursor()
    cur.execute(sql, (value, row_id))
    conn.commit()
    return cur.rowcount


def delete_record(conn, row_id):
    cur = conn.cursor()
    cur.execute("DELETE FROM " + TABLE + " WHERE rowid = ?", (row_id,))
    conn.commit()
    return cur.rowcount

