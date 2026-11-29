import os
import psycopg2
from flask import Flask, request, jsonify

app = Flask(__name__)

def conn():
    return psycopg2.connect(
        host="db", dbname="notes", user="notes",
        password=os.environ["POSTGRES_PASSWORD"])

with conn() as c, c.cursor() as cur:
    cur.execute("CREATE TABLE IF NOT EXISTS notes "
                "(id SERIAL PRIMARY KEY, text TEXT NOT NULL)")

@app.get("/api/notes")
def list_notes():
    with conn() as c, c.cursor() as cur:
        cur.execute("SELECT id, text FROM notes ORDER BY id")
        return jsonify([{"id": i, "text": t} for i, t in cur.fetchall()])

@app.post("/api/notes")
def add_note():
    text = request.get_json()["text"]
    with conn() as c, c.cursor() as cur:
        cur.execute("INSERT INTO notes (text) VALUES (%s)", (text,))
    return jsonify({"ok": True}), 201