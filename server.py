"""Local portfolio server. Run with Python 3.9+."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from contextlib import closing
import json
import os
import re
import sqlite3

ROOT = Path(__file__).resolve().parent
DB = ROOT / 'portfolio.sqlite3'
ASSETS = {'/': 'index.html', '/style.css': 'style.css', '/app.js': 'app.js'}
TYPES = {'html': 'text/html', 'css': 'text/css', 'js': 'text/javascript'}


def initialize():
    projects = json.loads((ROOT / 'projects.json').read_text(encoding='utf8'))
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute('''CREATE TABLE IF NOT EXISTS projects (
            slug TEXT PRIMARY KEY, title TEXT, category TEXT, summary TEXT,
            details TEXT, stack TEXT)''')
        db.execute('DELETE FROM projects')
        db.executemany('INSERT OR REPLACE INTO projects VALUES (?,?,?,?,?,?)', projects)
        db.execute('''CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY, name TEXT, email TEXT, message TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP)''')


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, data, mime='application/json'):
        if not isinstance(data, bytes):
            data = json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Content-Security-Policy', "default-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = self.path.split('?')[0]
        if path in ASSETS:
            file = ROOT / 'public' / ASSETS[path]
            return self.respond(200, file.read_bytes(), TYPES[file.suffix[1:]])
        if path == '/api/projects':
            with closing(sqlite3.connect(DB)) as db:
                db.row_factory = sqlite3.Row
                return self.respond(200, [dict(row) for row in db.execute('SELECT * FROM projects ORDER BY rowid')])
        self.respond(404, {'error': 'Not found'})

    def do_POST(self):
        if self.path != '/api/contact':
            return self.respond(404, {'error': 'Not found'})
        if self.headers.get_content_type() != 'application/json':
            return self.respond(415, {'error': 'Expected JSON'})
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 < size <= 16384:
                return self.respond(413, {'error': 'Invalid request size'})
            data = json.loads(self.rfile.read(size))
            name, email, message = (data[k].strip() for k in ('name', 'email', 'message'))
            if not (1 <= len(name) <= 80 and 1 <= len(message) <= 2000 and
                    len(email) <= 254 and re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', email)):
                raise ValueError
        except (ValueError, TypeError, AttributeError, KeyError, RecursionError):
            return self.respond(400, {'error': 'Check your name, email address and message.'})
        try:
            with closing(sqlite3.connect(DB)) as db, db:
                db.execute('INSERT INTO messages(name,email,message) VALUES (?,?,?)', (name, email, message))
        except sqlite3.Error:
            return self.respond(503, {'error': 'Storage unavailable. Please retry.'})
        self.respond(201, {'saved': True})


if __name__ == '__main__':
    initialize()
    port = int(os.getenv('PORT', '8000'))
    print(f'Open http://localhost:{port}', flush=True)
    ThreadingHTTPServer((os.getenv('HOST', '127.0.0.1'), port), Handler).serve_forever()
