"""Historial local mínimo: no guarda URL completa, headers ni body."""
import sqlite3
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

DB = Path(__file__).resolve().parent / 'instance' / 'history.db'


def connect():
    DB.parent.mkdir(exist_ok=True)
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.execute('CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY, created TEXT, method TEXT, host TEXT, status INTEGER, elapsed REAL, size INTEGER)')
    return con


def save(result):
    con = connect()
    try:
        with con:
            con.execute('INSERT INTO history (created, method, host, status, elapsed, size) VALUES (?, ?, ?, ?, ?, ?)',
                        (datetime.now().isoformat(timespec='seconds'), result['method'], urlsplit(result['url']).hostname,
                         result['status'], result['elapsed_ms'], result['size_bytes']))
            con.execute('DELETE FROM history WHERE id NOT IN (SELECT id FROM history ORDER BY id DESC LIMIT 100)')
    finally:
        con.close()


def list_history():
    con = connect()
    try:
        return [dict(row) for row in con.execute('SELECT * FROM history ORDER BY id DESC LIMIT 100')]
    finally:
        con.close()


def clear_history():
    con = connect()
    try:
        with con:
            con.execute('DELETE FROM history')
    finally:
        con.close()
