import threading
import unittest
try:
    from app import app
except ModuleNotFoundError as exc:
    if exc.name != 'flask':
        raise
    app = None

@unittest.skipIf(app is None, 'Flask no instalado')
class WebTests(unittest.TestCase):
    def setUp(self):
        self.client=app.test_client()

    def test_index(self):
        self.assertEqual(self.client.get('/').status_code,200)

    def test_demo(self):
        self.assertEqual(self.client.get('/demo/get').status_code,200)
        self.assertEqual(self.client.post('/demo/items',json={'name':'Cubans'}).status_code,201)
        self.assertEqual(self.client.post('/demo/items',json={}).status_code,400)
        self.assertEqual(self.client.put('/demo/items/1',json={'name':'Update'}).status_code,200)
        self.assertEqual(self.client.delete('/demo/items/1').status_code,204)
        self.assertEqual(self.client.post('/demo/get').status_code,405)
        self.assertEqual(self.client.get('/demo/error').status_code,500)

    def test_demo_redirect_and_large(self):
        r = self.client.get('/demo/redirect')
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers['Location'].endswith('/demo/get'))
        self.assertGreater(len(self.client.get('/demo/large').data), 256 * 1024)

    def test_client_against_demo_server(self):
        # El cliente HTTP real contra el servidor demo en un puerto libre.
        from werkzeug.serving import make_server
        from http_client import send_request, MAX_BYTES
        server = make_server('127.0.0.1', 0, app, threaded=True)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f'http://127.0.0.1:{server.server_port}/demo'
            redirect = send_request({'url': base + '/redirect'})
            self.assertEqual(redirect['status'], 302)
            self.assertTrue(redirect['headers']['Location'].endswith('/demo/get'))
            large = send_request({'url': base + '/large'})
            self.assertTrue(large['truncated'])
            self.assertEqual(large['size_bytes'], MAX_BYTES)
        finally:
            server.shutdown()
            thread.join()

    def test_validation(self):
        self.assertEqual(self.client.post('/api/send',json={'url':''}).status_code,400)
