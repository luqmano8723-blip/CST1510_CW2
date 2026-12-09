import sqlite3
import unittest

from app.records import add_record, delete_record, update_record
from app.schema import create_user_table
from app.users import login_user, register_user

class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        create_user_table(self.conn)
        self.conn.execute(
            "CREATE TABLE records (name TEXT, score INTEGER)"
        )

    def tearDown(self):
        self.conn.close()

    def test_database_registration_and_login(self):
        ok, _ = register_user(self.conn, "Sam", "correct-horse")
        self.assertTrue(ok)
        self.assertTrue(login_user(self.conn, "SAM", "correct-horse")[0])
        self.assertFalse(register_user(self.conn, "sam", "another-pass")[0])

    def test_record_crud(self):
        add_record(self.conn, {"name": "alpha", "score": 5})
        row_id = self.conn.execute("SELECT rowid FROM records").fetchone()[0]
        self.assertTrue(update_record(self.conn, row_id, "score", 9))
        self.assertEqual(self.conn.execute("SELECT score FROM records").fetchone()[0], 9)
        self.assertTrue(delete_record(self.conn, row_id))
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM records").fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()

