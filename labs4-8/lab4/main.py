import argparse
import getpass
import logging
import re
import secrets
import sqlite3
import time
from contextlib import closing
from pathlib import Path

from flask import Flask, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

LOGIN_PATH = "/vulnerabilities/brute/"
MAX_FAILURES = 5
WINDOW_SECONDS = 60
USERNAME = re.compile(r"[A-Za-z0-9_.-]{1,64}")


def create_app(database, username, password, clock=time.time):
    if not USERNAME.fullmatch(username) or not 12 <= len(password) <= 256:
        raise ValueError("Use a valid username and a password of 12 to 256 characters.")

    app = Flask(__name__)
    app.config["TRUSTED_HOSTS"] = ["127.0.0.1", "localhost"]
    password_hash = generate_password_hash(password)

    with closing(sqlite3.connect(database)) as db, db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS attempts ("
            "scope TEXT PRIMARY KEY, failures INTEGER NOT NULL, expires REAL NOT NULL)"
        )
        db.execute(
            "CREATE TABLE IF NOT EXISTS token ("
            "value TEXT PRIMARY KEY, expires REAL NOT NULL)"
        )

    @app.after_request
    def prevent_caching(response):
        response.headers["Cache-Control"] = "no-store"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    # /login.php — имя из формулировки задания; /vulnerabilities/brute/ —
    # путь DVWA, с которым совместим переборщик из задачи 1.
    @app.get("/login.php")
    @app.get(LOGIN_PATH)
    def authenticate():
        args = request.args
        with closing(sqlite3.connect(database, isolation_level="IMMEDIATE")) as db, db:
            now = clock()
            db.execute("DELETE FROM token WHERE expires <= ?", (now,))
            db.execute("DELETE FROM attempts WHERE expires <= ?", (now,))

            if not args:
                token = secrets.token_urlsafe(32)
                db.execute("INSERT INTO token VALUES (?, ?)", (token, now + WINDOW_SECONDS))
                return jsonify(user_token=token)

            expected = {"username", "password", "user_token", "Login"}
            if set(args) != expected or any(len(args.getlist(key)) != 1 for key in expected):
                return jsonify(error="Invalid request."), 400
            supplied_name = args["username"]
            supplied_password = args["password"]
            supplied_token = args["user_token"]
            if (
                args["Login"] != "Login"
                or not USERNAME.fullmatch(supplied_name)
                or not 1 <= len(supplied_password) <= 256
                or not 1 <= len(supplied_token) <= 128
            ):
                return jsonify(error="Invalid request."), 400
            if not db.execute("DELETE FROM token WHERE value = ?", (supplied_token,)).rowcount:
                return jsonify(error="Invalid or expired token."), 403

            # A global budget avoids creating one database row per invented username.
            # SQLite serializes writers so concurrent requests share the same budget.
            limit = db.execute(
                "SELECT failures, expires FROM attempts WHERE scope = 'login'"
            ).fetchone()
            if limit and limit[0] >= MAX_FAILURES:
                retry_after = max(1, int(limit[1] - now + 0.999))
                return jsonify(error="Too many attempts."), 429, {"Retry-After": str(retry_after)}

            password_matches = check_password_hash(password_hash, supplied_password)
            if secrets.compare_digest(supplied_name, username) and password_matches:
                return jsonify(authenticated=True)

            db.execute(
                "INSERT INTO attempts VALUES ('login', 1, ?) "
                "ON CONFLICT(scope) DO UPDATE SET failures = failures + 1",
                (now + WINDOW_SECONDS,),
            )
            return jsonify(error="Invalid credentials."), 401

    return app


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the demo login service.")
    parser.add_argument("--container", action="store_true",
                        help="Listen on the container interface. Publish only to host loopback.")
    args = parser.parse_args()
    # The assignment's GET protocol puts credentials in the URL. Keep the
    # host port local and suppress Werkzeug's query-string access log.
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    state = Path(__file__).with_name(".state")
    state.mkdir(exist_ok=True)
    app = create_app(
        state / "login.sqlite3",
        input("Demo username: ").strip(),
        getpass.getpass("Demo password: "),
    )
    app.run(host="0.0.0.0" if args.container else "127.0.0.1", port=8044)
