import concurrent.futures
import datetime as dt
import http.client
import json
import os
import tempfile
import threading
import unittest
from unittest.mock import patch
from pathlib import Path

import server


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = server.ClinicStore(Path(self.tmp.name) / 'clinic.sqlite3')
        self.owner = self.store.new_session()
        self.other = self.store.new_session()
        tomorrow = server.now().date() + dt.timedelta(days=1)
        if tomorrow.weekday() == 6:
            tomorrow += dt.timedelta(days=1)
        self.day = tomorrow.isoformat()
        self.slots = self.store.list_slots(self.day, 'dr-ayu')['slots']
        self.slot = next(x['id'] for x in self.slots if x['available'])

    def tearDown(self):
        self.tmp.cleanup()

    def payload(self, **changes):
        result = dict(slot_id=self.slot, customer_name='Pengunjung Demo',
                      service_id='consultation', product_ids=[], confirmed=True,
                      request_id='request-001')
        result.update(changes)
        return result

    def test_concurrent_same_slot_has_one_winner(self):
        barrier = threading.Barrier(2)
        def reserve(owner):
            barrier.wait()
            try:
                self.store.book(owner, self.payload())
                return 201
            except server.APIError as e:
                return e.status
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(reserve, [self.owner, self.other]))
        self.assertEqual(sorted(results), [201, 409])

    def test_retry_is_idempotent_and_mismatched_payload_rejected(self):
        a = self.store.book(self.owner, self.payload())
        b = self.store.book(self.owner, self.payload())
        self.assertEqual(a['booking']['id'], b['booking']['id'])
        self.assertEqual(len(self.store.bookings(self.owner)['bookings']), 1)
        with self.assertRaises(server.APIError) as cm:
            self.store.book(self.owner, self.payload(customer_name='Nama lain'))
        self.assertEqual(cm.exception.status, 409)

    def test_ownership_and_explicit_confirmation(self):
        with self.assertRaises(server.APIError):
            self.store.book(self.owner, self.payload(confirmed=False))
        b = self.store.book(self.owner, self.payload())['booking']
        self.assertEqual(self.store.bookings(self.other)['bookings'], [])
        with self.assertRaises(server.APIError) as cm:
            self.store.cancel(self.other, b['id'], {'confirmed': True})
        self.assertEqual(cm.exception.status, 404)

    def test_budget_allergy_owned_and_incomplete_catalog_filters(self):
        r = self.store.recommend(self.owner, {'concern': 'kering', 'skin_type': 'kering',
                     'budget': 100000, 'allergies': [], 'owned_categories': ['cleanser']})
        self.assertTrue(r['products'])
        self.assertTrue(all(x['price'] <= 100000 for x in r['products']))
        self.assertTrue(all(x['category'] != 'cleanser' for x in r['products']))
        self.assertTrue(all(x['ingredients_complete'] for x in r['products']))
        a = self.store.recommend(self.owner, {'concern': 'kering', 'allergies': ['glycerin']})
        self.assertTrue(a['review_required'])
        self.assertEqual(a['products'], [])
        z = self.store.recommend(self.owner, {'concern': 'kering', 'budget': 1})
        self.assertEqual(z['products'], [])

    def test_stock_rechecked_cancel_restores_and_price_is_server_side(self):
        r = self.store.recommend(self.owner, {'concern': 'kering', 'budget': 200000})
        product = r['products'][0]
        before = product['stock']
        body = self.payload(product_ids=[product['id']], total=1)
        b = self.store.book(self.owner, body)['booking']
        self.assertEqual(b['total'], 100000 + product['price'])
        self.assertEqual(next(x for x in self.store.catalog()['products'] if x['id'] == product['id'])['stock'], before - 1)
        self.store.cancel(self.owner, b['id'], {'confirmed': True})
        self.store.cancel(self.owner, b['id'], {'confirmed': True})
        self.assertEqual(next(x for x in self.store.catalog()['products'] if x['id'] == product['id'])['stock'], before)
        self.assertTrue(next(x for x in self.store.list_slots(self.day, 'dr-ayu')['slots'] if x['id'] == self.slot)['available'])

    def test_out_of_stock_at_confirmation_fails_without_booking(self):
        r = self.store.recommend(self.owner, {'concern': 'kering', 'budget': 200000})
        product = r['products'][0]
        with self.store.connect() as db:
            db.execute('UPDATE products SET stock=0 WHERE id=?', (product['id'],))
        with self.assertRaises(server.APIError) as cm:
            self.store.book(self.owner, self.payload(product_ids=[product['id']]))
        self.assertEqual(cm.exception.status, 409)
        self.assertEqual(self.store.bookings(self.owner)['bookings'], [])

    def test_reschedule_conflict_keeps_original_then_successful_move(self):
        slots = [x['id'] for x in self.slots if x['available']]
        a = self.store.book(self.owner, self.payload())['booking']
        self.store.book(self.other, self.payload(slot_id=slots[1]))
        with self.assertRaises(server.APIError):
            self.store.reschedule(self.owner, a['id'], dict(slot_id=slots[1], confirmed=True, request_id='move1'))
        self.assertEqual(self.store.bookings(self.owner)['bookings'][0]['slot_id'], slots[0])
        moved = self.store.reschedule(self.owner, a['id'], dict(slot_id=slots[2], confirmed=True, request_id='move2'))
        self.assertEqual(moved['booking']['slot_id'], slots[2])

    def test_clinical_treatment_cannot_be_directly_reserved(self):
        with self.assertRaises(server.APIError) as cm:
            self.store.book(self.owner, self.payload(service_id='facial-hydration'))
        self.assertEqual(cm.exception.status, 422)

    def test_total_product_budget_and_bypass_rejected(self):
        with self.assertRaises(server.APIError):
            self.store.book(self.owner, self.payload(product_ids=['p-cleanser']))
        r = self.store.recommend(self.owner, {'concern': 'kering', 'budget': 150000})
        chosen = r['products'][:2]
        self.assertEqual(len(chosen), 2)
        self.assertGreater(sum(p['price'] for p in chosen), 150000)
        with self.assertRaises(server.APIError) as cm:
            self.store.book(self.owner, self.payload(product_ids=[p['id'] for p in chosen]))
        self.assertEqual(cm.exception.status, 422)
        self.assertEqual(self.store.bookings(self.owner)['bookings'], [])

    def test_treatment_topics_returned_but_review_profile_stops_sales(self):
        r = self.store.recommend(self.owner, {'concern':'kering', 'skin_type':'dry'})
        self.assertTrue(any(s['id']=='facial-hydration' and s['requires_consultation'] for s in r['services']))
        r = self.store.recommend(self.owner, {'concern':'kering', 'skin_type':'unknown'})
        self.assertTrue(r['review_required'])
        self.assertEqual(r['products'], [])

    def test_live_model_tool_loop_with_local_stub(self):
        # Validate real HTTP model integration and tool execution without a provider account.
        class Provider(server.BaseHTTPRequestHandler):
            requests=[]
            def log_message(self,*args): pass
            def do_POST(self):
                body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                Provider.requests.append(body)
                if len(Provider.requests)==1:
                    msg={'role':'assistant','content':None,'tool_calls':[{'id':'test-call','type':'function','function':{'name':'recommend_products','arguments':'{}'}}]}
                else:
                    msg={'role':'assistant','content':'Berikut pilihan kosmetik opsional dari katalog simulasi.'}
                raw=json.dumps({'choices':[{'message':msg}]}).encode()
                self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
        provider=server.ThreadingHTTPServer(('127.0.0.1',0),Provider)
        thread=threading.Thread(target=provider.serve_forever,daemon=True);thread.start()
        try:
            with patch.dict(os.environ,{'AI_API_KEY':'test-only-fake','AI_MODEL':'local-stub','AI_BASE_URL':f'http://127.0.0.1:{provider.server_address[1]}/v1'}):
                r=self.store.chat(self.owner,{'message':'Produk untuk kulit kering', 'profile':{'concern':'kering','skin_type':'dry'}})
            self.assertEqual(r['mode'],'live')
            self.assertEqual(r['trace'][0]['tool'],'recommend_products')
            self.assertEqual(len(Provider.requests),2)
            tool_message=Provider.requests[1]['messages'][-1]
            self.assertEqual(tool_message['role'],'tool')
            self.assertTrue(json.loads(tool_message['content'])['products'])
        finally:
            provider.shutdown();provider.server_close();thread.join()

    def test_severe_reaction_stops_product_suggestions(self):
        r = self.store.chat(self.owner, {'message': 'Bibir bengkak dan sulit bernapas setelah produk', 'profile': {}})
        self.assertIn('darurat', r['reply'].lower())
        self.assertEqual(r.get('products', []), [])

    def test_product_refusal_persists_until_explicit_recommendation(self):
        profile={'concern':'kering','skin_type':'dry','budget':200000}
        self.store.recommend(self.owner,profile)
        refused=self.store.chat(self.owner,{'message':'Saya tidak mau produk','profile':profile})
        self.assertIn('tanpa produk',refused['reply'].lower())
        self.assertFalse(any(t['tool']=='recommend_products' for t in refused['trace']))
        followup=self.store.chat(self.owner,{'message':'Kulit saya terasa kering','profile':profile})
        self.assertIn('tanpa produk',followup['reply'].lower())
        self.assertFalse(any(t['tool']=='recommend_products' for t in followup['trace']))
        self.assertNotIn('Demo Daily',followup['reply'])
        with patch.dict(os.environ, {'AI_API_KEY':'test-only-fake','AI_MODEL':'unused'}):
            with patch('server.urllib.request.urlopen') as provider:
                live=self.store.chat(self.owner,{'message':'Kulit saya kering','profile':profile})
                self.assertTrue(live['products_opted_out'])
                provider.assert_not_called()
        with self.assertRaises(server.APIError):
            self.store.book(self.owner,self.payload(product_ids=['p-cleanser']))
        renewed=self.store.recommend(self.owner,profile)
        self.assertTrue(renewed['products'])
        followup=self.store.chat(self.owner,{'message':'Kulit saya terasa kering','profile':profile})
        self.assertTrue(any(t['tool']=='recommend_products' for t in followup['trace']))


class HTTPTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = server.ClinicStore(Path(self.tmp.name) / 'web.sqlite3')
        self.httpd = server.make_server(self.store, port=0)
        self.port = self.httpd.server_address[1]
        self.worker = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.worker.start()

    def tearDown(self):
        self.httpd.shutdown()
        self.httpd.server_close()
        self.worker.join()
        self.tmp.cleanup()

    def request(self, method, path, body=None, headers=None):
        conn = http.client.HTTPConnection('127.0.0.1', self.port, timeout=5)
        h = headers or {}
        raw = json.dumps(body) if body is not None else None
        conn.request(method, path, raw, h)
        r = conn.getresponse()
        data = r.read()
        result = r.status, dict(r.getheaders()), json.loads(data) if data else {}
        conn.close()
        return result

    def test_session_cookie_csrf_and_admin_auth(self):
        self.assertEqual(self.request('GET', '/api/bootstrap')[0], 401)
        login_headers = {'Content-Type': 'application/json', 'Origin': f'http://127.0.0.1:{self.port}'}
        status, headers, _ = self.request('POST', '/api/auth/login',
                                        {'username': 'beauty.user', 'password': 'admin123'}, login_headers)
        self.assertEqual(status, 200)
        cookie = headers['Set-Cookie']
        self.assertIn('HttpOnly', cookie)
        self.assertIn('SameSite=Strict', cookie)
        self.assertEqual(self.request('GET', '/api/admin')[0], 401)
        self.assertEqual(self.request('GET', '/api/admin', headers={'X-Admin-Key': 'demo-admin'})[0], 401)
        self.assertEqual(self.request('GET', '/api/admin', headers={'Cookie': cookie})[0], 403)
        h = {'Cookie': cookie, 'Content-Type': 'application/json', 'Origin': 'https://evil.example'}
        self.assertEqual(self.request('POST', '/api/recommend', {}, h)[0], 403)
        h['Origin'] = f'http://127.0.0.1:{self.port}'
        self.assertEqual(self.request('POST', '/api/recommend', {'concern':'kering'}, h)[0], 200)
        status, headers, _ = self.request('POST', '/api/auth/login',
                                        {'username': 'beauty.admin', 'password': 'admin123'}, login_headers)
        self.assertEqual(status, 200)
        self.assertEqual(self.request('GET', '/api/admin', headers={'Cookie': headers['Set-Cookie']})[0], 200)

    def test_health_is_stateless_and_internal_tools_require_bridge_auth(self):
        status,headers,_=self.request('GET','/health')
        self.assertEqual(status,200)
        self.assertNotIn('Set-Cookie',headers)
        with patch.dict(os.environ,{'N8N_BRIDGE_SECRET':'test-long-internal-secret-1234567890'}):
            owner=self.store.new_session()
            token=self.store.create_context(owner,'Test',self.store.normalize_profile({}))
            payload={'context_token':token,'tool':'verify_context','args':{}}
            headers={'Content-Type':'application/json'}
            self.assertEqual(self.request('POST','/internal/tools',payload,headers)[0],401)
            headers['X-Clinic-Bridge']=os.environ['N8N_BRIDGE_SECRET']
            self.assertEqual(self.request('POST','/internal/tools',payload,headers)[0],200)


class N8NBridgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.store=server.ClinicStore(Path(self.tmp.name)/'bridge.sqlite3')
        self.owner=self.store.new_session()
        self.env=patch.dict(os.environ, {'AGENT_BACKEND':'n8n','N8N_WORKFLOW_MODE':'simulation',
                                        'N8N_BRIDGE_SECRET':'test-bridge-secret-long-enough-123456789'})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def test_tool_budget_summary_distinguishes_alternatives_from_affordable_bundle(self):
        for budget, all_fit in ((200000, False), (215000, True)):
            with self.subTest(budget=budget):
                profile=self.store.normalize_profile({'concern':'kering','skin_type':'dry',
                        'budget':budget,'owned_categories':['cleanser']})
                normal=self.store.recommend(self.owner,profile)
                self.assertNotIn('budget_summary',normal)
                with self.store.connect() as db:
                    before=tuple(db.execute('SELECT profile,eligible FROM sessions WHERE id=?',(self.owner,)).fetchone())
                bookings_before=self.store.bookings(self.owner)
                token=self.store.create_context(self.owner,'Rekomendasi produk',profile)
                result=self.store.internal_tool({'context_token':token,'tool':'recommend_products','args':{}})
                self.assertEqual(sorted(p['price'] for p in result['products']),[95000,120000])
                summary=result['budget_summary']
                self.assertEqual(summary['budget'],budget)
                self.assertEqual(summary['total_candidate_price'],215000)
                self.assertEqual(summary['all_candidates_fit'],all_fit)
                self.assertEqual(summary['over_budget_by'],max(215000-budget,0))
                self.assertEqual(summary['scope'],'optional_products_only')
                self.assertIn('alternatif',summary['statement'])
                if not all_fit:
                    self.assertIn('Rp215.000',summary['statement'])
                    self.assertIn('Rp200.000',summary['statement'])
                    self.assertIn('melebihi',summary['statement'])
                with self.store.connect() as db:
                    after=tuple(db.execute('SELECT profile,eligible FROM sessions WHERE id=?',(self.owner,)).fetchone())
                self.assertEqual(after,before)
                self.assertEqual(self.store.bookings(self.owner),bookings_before)
                self.assertEqual(self.store.resolve_context(token)['profile'],profile)

    def test_context_token_is_opaque_and_rejects_tamper_identity_and_expiry(self):
        token=self.store.create_context(self.owner,'Kulit kering',self.store.normalize_profile({'concern':'kering'}))
        self.assertNotIn(self.owner,token)
        verified=self.store.internal_tool({'context_token':token,'tool':'verify_context','args':{}})
        self.assertNotIn('owner',verified)
        with self.assertRaises(server.APIError):
            self.store.internal_tool({'context_token':token+'x','tool':'get_catalog','args':{}})
        with self.assertRaises(server.APIError):
            self.store.internal_tool({'context_token':token,'tool':'recommend_products','args':{'owner':'different-user'}})
        with self.assertRaises(server.APIError):
            self.store.internal_tool({'context_token':token,'tool':'book','args':{}})
        with patch('server.time.time',return_value=server.time.time()+1000):
            with self.assertRaises(server.APIError):
                self.store.internal_tool({'context_token':token,'tool':'get_catalog','args':{}})

    def test_n8n_workflow_roundtrip_and_failure_without_fallback(self):
        store=self.store
        class Workflow(server.BaseHTTPRequestHandler):
            received=[]
            fail=False
            def log_message(self,*args): pass
            def do_POST(self):
                body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                Workflow.received.append((body,self.headers.get('X-Clinic-Bridge')))
                store.internal_tool({'context_token':body['context_token'],'tool':'recommend_products','args':{}})
                result={'reply':'Pilihan opsional berasal dari katalog simulasi.','mode':'n8n_simulation','request_id':body['request_id']}
                raw=json.dumps(result).encode()
                self.send_response(503 if Workflow.fail else 200)
                self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
        endpoint=server.ThreadingHTTPServer(('127.0.0.1',0),Workflow)
        worker=threading.Thread(target=endpoint.serve_forever,daemon=True);worker.start()
        try:
            with patch.dict(os.environ,{'N8N_WEBHOOK_URL':f'http://127.0.0.1:{endpoint.server_address[1]}/webhook/demo'}):
                result=store.chat(self.owner,{'message':'Kulit kering','profile':{'concern':'kering'}})
                self.assertEqual(result['mode'],'n8n_simulation')
                self.assertTrue(any(t['tool']=='recommend_products' for t in result['trace']))
                self.assertNotIn(self.owner,json.dumps(Workflow.received))
                self.assertEqual(Workflow.received[0][1],os.environ['N8N_BRIDGE_SECRET'])
                Workflow.fail=True
                with self.assertRaises(server.APIError) as cm:
                    store.chat(self.owner,{'message':'Kulit kering','profile':{'concern':'kering'}})
                self.assertEqual(cm.exception.status,502)
        finally:
            endpoint.shutdown();endpoint.server_close();worker.join()

    def test_clinical_gate_and_refusal_never_dispatch_to_n8n(self):
        with patch('server.urllib.request.OpenerDirector.open') as outgoing:
            a=self.store.chat(self.owner,{'message':'sulit bernapas','profile':{}})
            self.assertTrue(a['review_required'])
            b=self.store.chat(self.owner,{'message':'tanpa produk','profile':{}})
            self.assertTrue(b['products_opted_out'])
            c=self.store.chat(self.owner,{'message':'Kulit kering','profile':{}})
            self.assertTrue(c['products_opted_out'])
            outgoing.assert_not_called()

    def test_outbound_url_and_missing_secret_are_rejected(self):
        for url in ('file:///etc/passwd','http://169.254.169.254/latest','https://user:pass@example.com/path'):
            with patch.dict(os.environ,{'N8N_WEBHOOK_URL':url}):
                with self.assertRaises(server.APIError):
                    self.store.chat(self.owner,{'message':'Kulit kering','profile':{}})
        with patch.dict(os.environ,{'N8N_BRIDGE_SECRET':''}):
            with self.assertRaises(server.APIError):
                self.store.create_context(self.owner,'Test',{})


if __name__ == '__main__':
    unittest.main(verbosity=2)
