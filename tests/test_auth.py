"""Offline access-control tests with temporary databases; no model calls."""
import hashlib
import http.client
import json
import os
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

import server


class AccessTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {'APP_USER_PASSWORD': 'admin123', 'APP_ADMIN_PASSWORD': 'admin123'})
        self.env.start()
        self.tmp = tempfile.TemporaryDirectory()
        self.store = server.ClinicStore(Path(self.tmp.name) / 'access.sqlite3')
        self.httpd = server.make_server(self.store, 0)
        self.port = self.httpd.server_address[1]
        self.worker = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.worker.start()

    def tearDown(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.worker.join()
        self.tmp.cleanup()
        self.env.stop()

    def request(self, method, path, body=None, cookie=None, headers=None):
        conn = http.client.HTTPConnection('127.0.0.1', self.port, timeout=5)
        h = {'Origin': f'http://127.0.0.1:{self.port}', 'Content-Type': 'application/json'}
        if cookie:
            h['Cookie'] = cookie
        h.update(headers or {})
        conn.request(method, path, json.dumps(body) if body is not None else None, h)
        response = conn.getresponse()
        raw = response.read()
        content_type = response.getheader('Content-Type', '')
        result = response.status, dict(response.getheaders()), json.loads(raw) if 'application/json' in content_type else raw
        conn.close()
        return result

    def login(self, username='beauty.user', cookie=None):
        status, headers, payload = self.request('POST', '/api/auth/login',
            {'username': username, 'password': 'admin123', 'role': 'admin'}, cookie)
        self.assertEqual(status, 200)
        return headers['Set-Cookie'].split(';', 1)[0], payload

    def test_public_shell_and_all_data_routes_require_login(self):
        self.assertEqual(self.request('GET', '/')[0], 200)
        status, headers, payload = self.request('GET', '/api/auth/me')
        self.assertEqual((status, payload), (200, {'authenticated': False, 'user': None}))
        self.assertNotIn('Set-Cookie', headers)
        for path in ('/api/bootstrap', '/api/slots', '/api/bookings', '/api/admin'):
            self.assertEqual(self.request('GET', path)[0], 401, path)
        for path in ('/api/recommend', '/api/chat', '/api/bookings', '/api/admin/slots', '/api/bookings/missing/cancel'):
            self.assertEqual(self.request('POST', path, {})[0], 401, path)
        legacy_owner = self.store.new_session()
        self.assertEqual(self.request('GET', '/api/bootstrap', cookie='clinic_session=' + legacy_owner)[0], 401)
        self.assertEqual(self.request('GET', '/api/admin', headers={'X-Admin-Key': 'demo-admin'})[0], 401)

    def test_user_role_cannot_be_overridden_and_admin_can_manage_slots(self):
        user_cookie, payload = self.login()
        self.assertEqual(payload, {'authenticated': True, 'user': {'username': 'beauty.user', 'role': 'user'}})
        self.assertEqual(self.request('GET', '/api/bootstrap', cookie=user_cookie)[0], 200)
        self.assertEqual(self.request('GET', '/api/admin', cookie=user_cookie, headers={'X-Admin-Key': 'demo-admin'})[0], 403)
        self.assertEqual(self.request('POST', '/api/admin/slots', {}, user_cookie)[0], 403)
        admin_cookie, payload = self.login('beauty.admin')
        self.assertEqual(payload['user']['role'], 'admin')
        self.assertEqual(self.request('GET', '/api/admin', cookie=admin_cookie)[0], 200)
        with self.store.connect() as db:
            slot = db.execute('SELECT id FROM slots ORDER BY date,time LIMIT 1').fetchone()['id']
        self.assertEqual(self.request('POST', '/api/admin/slots', {'slot_id': slot, 'blocked': True}, admin_cookie)[0], 200)
        with self.store.connect() as db:
            self.assertEqual(db.execute('SELECT blocked FROM slots WHERE id=?', (slot,)).fetchone()['blocked'], 1)

    def test_wrong_credentials_origin_and_no_password_in_response(self):
        errors = []
        for username, password in (('beauty.user', 'wrong'), ('unknown', 'admin123')):
            status, headers, payload = self.request('POST', '/api/auth/login', {'username': username, 'password': password})
            self.assertEqual(status, 401)
            self.assertNotIn('Set-Cookie', headers)
            errors.append(payload)
        self.assertEqual(errors[0], errors[1])
        status, _, _ = self.request('POST', '/api/auth/login',
            {'username': 'beauty.user', 'password': 'admin123'}, headers={'Origin': 'https://evil.example'})
        self.assertEqual(status, 403)
        cookie, payload = self.login()
        self.assertNotIn('password', json.dumps(payload))
        self.assertNotIn('owner', json.dumps(payload))
        self.assertEqual(self.request('POST', '/api/auth/logout', {}, cookie, {'Origin': 'https://evil.example'})[0], 403)
        self.assertTrue(self.request('GET', '/api/auth/me', cookie=cookie)[2]['authenticated'])

    def test_cookie_rotation_revocation_expiry_and_token_hash_storage(self):
        first, _ = self.login()
        status, headers, _ = self.request('POST', '/api/auth/login',
            {'username': 'beauty.user', 'password': 'admin123'}, first)
        second = headers['Set-Cookie'].split(';', 1)[0]
        self.assertNotEqual(first, second)
        for flag in ('HttpOnly', 'SameSite=Strict', 'Max-Age=28800'):
            self.assertIn(flag, headers['Set-Cookie'])
        self.assertFalse(self.request('GET', '/api/auth/me', cookie=first)[2]['authenticated'])
        raw_token = second.split('=', 1)[1]
        with self.store.connect() as db:
            hashes = [row['token_hash'] for row in db.execute('SELECT token_hash FROM auth_sessions')]
        self.assertIn(hashlib.sha256(raw_token.encode()).hexdigest(), hashes)
        self.assertNotIn(raw_token, hashes)
        status, headers, payload = self.request('POST', '/api/auth/logout', {}, second)
        self.assertEqual(payload, {'authenticated': False, 'user': None})
        self.assertIn('Max-Age=0', headers['Set-Cookie'])
        self.assertEqual(self.request('GET', '/api/bookings', cookie=second)[0], 401)
        third, _ = self.login()
        with self.store.connect() as db:
            db.execute('UPDATE auth_sessions SET expires_at=?', (time.time() - 1,))
        self.assertFalse(self.request('GET', '/api/auth/me', cookie=third)[2]['authenticated'])
        self.assertEqual(self.request('GET', '/api/bootstrap', cookie=third)[0], 401)

    def test_bookings_persist_per_account_after_logout_and_restart(self):
        cookie, _ = self.login()
        account = self.store.authenticate(cookie.split('=', 1)[1])
        with self.store.connect() as db:
            slot = db.execute('SELECT id FROM slots WHERE date>? ORDER BY date,time LIMIT 1', (self.store.date_min,)).fetchone()['id']
        status, _, payload = self.request('POST', '/api/bookings',
            {'slot_id': slot, 'customer_name': 'Account Test', 'service_id': 'consultation',
             'product_ids': [], 'confirmed': True, 'request_id': 'access-booking'}, cookie)
        self.assertEqual(status, 201)
        booking_id = payload['booking']['id']
        self.request('POST', '/api/auth/logout', {}, cookie)
        with patch.dict(os.environ, {'APP_USER_PASSWORD': 'different-initial-password'}):
            restarted = server.ClinicStore(self.store.path)
        token, principal = restarted.login({'username': 'beauty.user', 'password': 'admin123'}, 'restart-test')
        self.assertEqual(principal['owner'], account['owner'])
        self.assertEqual(restarted.bookings(principal['owner'])['bookings'][0]['id'], booking_id)
        cookie, _ = self.login()
        self.assertEqual(self.request('GET', '/api/bookings', cookie=cookie)[2]['bookings'][0]['id'], booking_id)
        admin_cookie, _ = self.login('beauty.admin')
        self.assertEqual(self.request('GET', '/api/bookings', cookie=admin_cookie)[2]['bookings'], [])
        self.assertEqual(self.request('POST', f'/api/bookings/{booking_id}/cancel', {'confirmed': True}, admin_cookie)[0], 404)

    def test_passwords_salted_and_rate_limit_is_bounded(self):
        with self.store.connect() as db:
            accounts = [dict(row) for row in db.execute('SELECT * FROM accounts')]
        self.assertEqual(len(accounts), 2)
        self.assertNotEqual(accounts[0]['password_salt'], accounts[1]['password_salt'])
        self.assertNotEqual(accounts[0]['password_hash'], accounts[1]['password_hash'])
        self.assertNotIn('admin123', json.dumps(accounts))
        for _ in range(10):
            self.assertEqual(self.request('POST', '/api/auth/login', {'username': None, 'password': None})[0], 401)
        self.assertEqual(self.request('POST', '/api/auth/login', {'username': 'beauty.user', 'password': 'admin123'})[0], 429)
        with patch('server.time.monotonic', return_value=time.monotonic() + 61):
            self.login()
        with self.store.login_lock:
            self.store.login_attempts = {str(index): (time.monotonic(), 1) for index in range(1024)}
        with self.assertRaises(server.APIError) as raised:
            self.store.check_login_limit('new-address')
        self.assertEqual(raised.exception.status, 429)


if __name__ == '__main__':
    unittest.main(verbosity=2)
