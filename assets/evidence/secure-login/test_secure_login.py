"""Quick self-test. Run:  python test_secure_login.py  (uses a temp CSV, not your real one)"""
import os, tempfile, unittest
import secure_login as sl

sl.PBKDF2_ITERATIONS = 1000  # fast for tests only


class LoginTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        sl.CSV_FILE = os.path.join(self.tmp.name, "users.csv")

    def tearDown(self):
        self.tmp.cleanup()

    def test_register_and_login(self):
        self.assertTrue(sl.register("alice", "Secret123")[0])
        self.assertTrue(sl.login("alice", "Secret123")[0])
        self.assertFalse(sl.login("alice", "wrongpass1")[0])

    def test_password_not_stored_in_plaintext(self):
        sl.register("bob", "Secret123")
        with open(sl.CSV_FILE) as f:
            self.assertNotIn("Secret123", f.read())

    def test_duplicate_and_weak(self):
        sl.register("carol", "Secret123")
        self.assertFalse(sl.register("CAROL", "Secret123")[0])
        self.assertFalse(sl.register("dave", "short1")[0])
        self.assertFalse(sl.register("dave", "onlyletters")[0])
        self.assertFalse(sl.register("a b!", "Secret123")[0])

    def test_lockout(self):
        sl.register("erin", "Secret123")
        for _ in range(sl.MAX_FAILED_ATTEMPTS):
            sl.login("erin", "bad")
        ok, msg = sl.login("erin", "Secret123")  # correct pw, but locked
        self.assertFalse(ok)
        self.assertIn("locked", msg.lower())

    def test_change_password(self):
        sl.register("frank", "Secret123")
        self.assertTrue(sl.change_password("frank", "Secret123", "NewPass456")[0])
        self.assertFalse(sl.login("frank", "Secret123")[0])
        self.assertTrue(sl.login("frank", "NewPass456")[0])

    def test_unknown_user(self):
        self.assertEqual(sl.login("ghost", "x")[1], "Invalid username or password.")


if __name__ == "__main__":
    unittest.main()
