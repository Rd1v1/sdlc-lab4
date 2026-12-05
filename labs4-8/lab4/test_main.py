import tempfile
import unittest
from pathlib import Path

from main import LOGIN_PATH, MAX_FAILURES, WINDOW_SECONDS, create_app


class AuthenticationTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.now = 1000
        self.password = "local regression password"
        self.client = create_app(
            Path(scratch.name) / "login.sqlite3", "student", self.password, lambda: self.now
        ).test_client()

    def token(self):
        return self.client.get(LOGIN_PATH).json["user_token"]

    def submit(self, password, token, username="student"):
        return self.client.get(
            LOGIN_PATH,
            query_string={"username": username, "password": password, "user_token": token, "Login": "Login"},
        )

    def test_success_and_token_replay(self):
        token = self.token()
        self.assertTrue(self.submit(self.password, token).json["authenticated"])
        self.assertEqual(self.submit(self.password, token).status_code, 403)

    def test_wrong_credentials_and_rate_limit(self):
        for _ in range(MAX_FAILURES):
            self.assertEqual(self.submit("incorrect", self.token(), "unknown").status_code, 401)
        limited = self.submit(self.password, self.token())
        self.assertEqual(limited.status_code, 429)
        self.assertEqual(limited.headers["Retry-After"], str(WINDOW_SECONDS))
        self.now += WINDOW_SECONDS
        self.assertEqual(self.submit(self.password, self.token()).status_code, 200)

    def test_expired_token_and_invalid_request(self):
        token = self.token()
        self.now += WINDOW_SECONDS
        self.assertEqual(self.submit(self.password, token).status_code, 403)
        self.assertEqual(self.client.get(LOGIN_PATH, query_string={"Login": "Login"}).status_code, 400)

    def test_invalid_token_and_uniform_error(self):
        self.assertEqual(self.submit(self.password, "invalid-token").status_code, 403)

        wrong_password = self.submit("incorrect", self.token(), "student")
        unknown_user = self.submit("incorrect", self.token(), "unknown")
        self.assertEqual(wrong_password.status_code, 401)
        self.assertEqual(unknown_user.status_code, 401)
        self.assertEqual(wrong_password.json, unknown_user.json)

    def test_login_php_alias(self):
        response = self.client.get("/login.php")
        self.assertEqual(response.status_code, 200)
        self.assertIn("user_token", response.json)
