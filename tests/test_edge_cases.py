
import os
import gc
import tempfile
import unittest

import app as todo_app
import init_db
from werkzeug.security import generate_password_hash


class EdgeCaseTests(unittest.TestCase):

    def setUp(self):
        self.temp_db = tempfile.NamedTemporaryFile(delete=False)
        self.temp_db.close()

        todo_app.DB_PATH = self.temp_db.name
        init_db.DB_PATH = self.temp_db.name

        init_db.init_db()

        todo_app.app.config["TESTING"] = True
        self.client = todo_app.app.test_client()

    def tearDown(self):
        gc.collect()

        try:
            if os.path.exists(self.temp_db.name):
                os.remove(self.temp_db.name)
        except PermissionError:
            pass

    def login(self, email="reviewer@atf-demo.local",
              password="ChangeMe123!"):
        return self.client.post("/login", data={
            "email": email,
            "password": password
        })

    def test_dashboard_requires_login(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.location)

    def test_wrong_password_is_rejected(self):
        response = self.client.post("/login", data={
            "email": "reviewer@atf-demo.local",
            "password": "wrongpassword"
        })

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Invalid email or password", response.data)

    def test_short_password_is_currently_accepted(self):
        response = self.client.post("/register", data={
            "email": "shortpass@example.com",
            "password": "123"
        })

        self.assertEqual(response.status_code, 302)

    def test_duplicate_registration_is_rejected(self):
        response = self.client.post("/register", data={
            "email": "reviewer@atf-demo.local",
            "password": "AnotherPassword123"
        })

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"already exists", response.data.lower())

    def test_whitespace_only_list_name_is_rejected(self):
        self.login()

        response = self.client.post("/lists", data={
            "title": "   "
        })

        self.assertEqual(response.status_code, 302)

    def test_user_cannot_access_another_users_list(self):
        self.login()

        conn = todo_app.get_connection()

        try:
            demo_user = conn.execute(
                "SELECT id FROM users WHERE email = ?",
                ("reviewer@atf-demo.local",)
            ).fetchone()

            demo_user_id = demo_user["id"]

            cursor = conn.execute(
                "INSERT INTO users (email, password_hash) VALUES (?, ?)",
                ("other@example.com",
                 generate_password_hash("anything"))
            )

            other_user_id = cursor.lastrowid

            cursor = conn.execute(
                "INSERT INTO lists (user_id, title) VALUES (?, ?)",
                (demo_user_id, "Demo Private List")
            )

            private_list_id = cursor.lastrowid
            conn.commit()

        finally:
            conn.close()

        self.client.post("/logout")

        self.client.post("/login", data={
            "email": "other@example.com",
            "password": "anything"
        })

        response = self.client.get(f"/?list_id={private_list_id}")

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(b"Demo Private List", response.data)
        self.assertNotIn(b"Warmup Checklist", response.data)


if __name__ == "__main__":
    unittest.main()
