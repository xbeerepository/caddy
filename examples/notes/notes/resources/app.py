import json
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer


def connect():
    db = sqlite3.connect("/var/lib/notes/notes.db")
    # Keeps the last note even if the machine loses power right after the answer.
    db.execute("PRAGMA synchronous = EXTRA")
    db.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, text TEXT)")
    return db


class Notes(BaseHTTPRequestHandler):
    def reply(self, status, value):
        body = json.dumps(value, ensure_ascii=False).encode() + b"\n"
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        with connect() as db:
            rows = db.execute("SELECT id, text FROM notes ORDER BY id").fetchall()
        self.reply(200, [{"id": row[0], "text": row[1]} for row in rows])

    def do_POST(self):
        size = min(int(self.headers.get("Content-Length", 0)), 8192)
        text = self.rfile.read(size).decode("utf-8", "replace")
        with connect() as db:
            note = db.execute("INSERT INTO notes (text) VALUES (?)", (text,)).lastrowid
        self.reply(201, {"id": note, "text": text})


HTTPServer(("127.0.0.1", 8080), Notes).serve_forever()
