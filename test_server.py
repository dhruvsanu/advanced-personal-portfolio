import json
import sqlite3
import tempfile
import threading
import unittest
from contextlib import closing
from http.client import HTTPConnection
from pathlib import Path
from unittest.mock import patch
import server


class PortfolioTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        db = patch.object(server, 'DB', Path(temp.name) / 'test.db')
        db.start()
        self.addCleanup(db.stop)
        server.initialize()
        http = server.ThreadingHTTPServer(('127.0.0.1', 0), server.Handler)
        threading.Thread(target=http.serve_forever, daemon=True).start()
        self.addCleanup(http.server_close)
        self.addCleanup(http.shutdown)
        self.client = HTTPConnection(*http.server_address, timeout=3)
        self.addCleanup(self.client.close)

    def request(self, path, body=None):
        self.client.request('GET' if body is None else 'POST', path, body,
                            {'Content-Type': 'application/json'})
        response = self.client.getresponse()
        return response.status, response.read()

    def test_public_routes(self):
        for path in server.ASSETS:
            self.assertEqual(self.request(path)[0], 200)
        for path in ('/portfolio.sqlite3', '/server.py', '/api/messages'):
            self.assertEqual(self.request(path)[0], 404)

    def test_project_catalog(self):
        server.initialize()
        rows = json.loads(self.request('/api/projects')[1])
        self.assertEqual([r['slug'] for r in rows], ['repo', 'gram', 'fraud'])

    def test_persistence(self):
        data = dict(name="O'Neil", email='test@example.org', message='Hello')
        self.assertEqual(self.request('/api/contact',json.dumps(data))[0], 201)
        server.initialize()
        with closing(sqlite3.connect(server.DB)) as db:
            self.assertEqual(db.execute('SELECT name,email,message FROM messages').fetchall(),
                             [tuple(data.values())])

    def test_invalid_requests(self):
        for body in ['{', '{}', 'null', json.dumps(dict(name='A', email='bad', message='Hi')),
                     json.dumps(dict(name='A', email='a@b.com', message='   '))]:
            self.assertEqual(self.request('/api/contact', body)[0], 400)
        self.assertEqual(self.request('/api/contact','x'*17000)[0],413)
        with closing(sqlite3.connect(server.DB)) as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM messages').fetchone()[0],0)
