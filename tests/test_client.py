import json
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

import database
from http_client import send_request, validate_url, MAX_BYTES


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path == '/missing':
            code, mime, data = 404, 'text/plain', b'missing'
        elif self.path == '/binary':
            code, mime, data = 200, 'application/octet-stream', b'\x00\x01'
        elif self.path == '/large':
            code, mime, data = 200, 'text/plain', b'a' * (MAX_BYTES+20)
        elif self.path == '/redirect':
            self.send_response(302)
            self.send_header('Location', '/get')
            self.end_headers()
            return
        else:
            code, mime, data = 200, 'application/json', json.dumps({'path':self.path,'test':self.headers.get('X-Test')}).encode()
        self.send_response(code)
        self.send_header('Content-Type', mime)
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        data = self.rfile.read(int(self.headers['Content-Length']))
        self.send_response(201)
        self.send_header('Content-Type', self.headers['Content-Type'])
        self.end_headers()
        self.wfile.write(data)


class ClientTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1',0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.url = f'http://127.0.0.1:{cls.server.server_port}'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_get(self):
        result=send_request({'url':self.url+'/get','params':'{"name":"Cubans"}','headers':'{"X-Test":"ok"}'})
        self.assertEqual(result['status'],200)
        self.assertEqual(json.loads(result['body']),{'path':'/get?name=Cubans','test':'ok'})
        self.assertGreater(result['size_bytes'],0)
        self.assertEqual(next(x for x in result['security'] if x['name']=='X-Frame-Options')['state'],'Có')

    def test_post(self):
        result=send_request({'url':self.url+'/post','method':'POST','body_mode':'json','body':'{"name":"Cubans"}'})
        self.assertEqual(result['status'],201)
        self.assertEqual(json.loads(result['body']),{'name':'Cubans'})

    def test_form(self):
        result=send_request({'url':self.url+'/post','method':'POST','body_mode':'form','body':'{"name":"Cubans"}'})
        self.assertEqual(result['status'],201)

    def test_404(self):
        self.assertEqual(send_request({'url':self.url+'/missing'})['status'],404)

    def test_binary(self):
        self.assertEqual(send_request({'url':self.url+'/binary'})['body_kind'],'binary')

    def test_limit(self):
        result=send_request({'url':self.url+'/large'})
        self.assertTrue(result['truncated'])
        self.assertEqual(result['size_bytes'],MAX_BYTES)

    def test_redirect(self):
        self.assertEqual(send_request({'url':self.url+'/redirect'})['status'],302)

    def test_invalid(self):
        for url in ('','file:///etc/passwd','http://','http://user:pass@localhost'):
            with self.assertRaises(ValueError): validate_url(url)

    def test_bad_json(self):
        with self.assertRaises(ValueError):
            send_request({'url':self.url,'method':'POST','body_mode':'json','body':'{'})

    def test_history(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(database,'DB',Path(tmp)/'history.db'):
            database.save(send_request({'url':self.url+'/get?secret=demo'}))
            rows=database.list_history()
            self.assertEqual(len(rows),1)
            self.assertEqual(rows[0]['host'],'127.0.0.1')
            self.assertNotIn('url',rows[0])
            database.clear_history()
            self.assertEqual(database.list_history(),[])


if __name__=='__main__': unittest.main()
