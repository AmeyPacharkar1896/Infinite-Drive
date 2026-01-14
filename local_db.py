import sqlite3
import os

DB_FILE = "drive_index.db"

def initialize_db():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("CREATE TABLE IF NOT EXISTS uploads (id INTEGER PRIMARY KEY, file_name TEXT, original_size INTEGER, youtube_id TEXT)")
    conn.commit()
    conn.close()

def record_upload(filename, size, youtube_id):
    conn = sqlite3.connect(DB_FILE)
    conn.execute("INSERT INTO uploads (file_name, original_size, youtube_id) VALUES (?, ?, ?)", (filename, size, youtube_id))
    conn.commit()
    conn.close()