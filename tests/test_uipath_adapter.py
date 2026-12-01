"""Offline UiPath boundary tests. No UiPath login, cloud runs, or model calls."""
import contextlib
import datetime as dt
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import server
import uipath_adapter as adapter


def request_fixture():
    return {'request_id': 'test-request-123',
            'expires_at': (dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=180)).isoformat(),
            'profile': {'wants_products': True},
            'recommendation': {'products': [{'id': 'p-moisture'}]},
            'availability': {'slots': [{'id': 'dr-ayu_2026-12-02_0900'}]}}


def result_fixture(request):
    return {'schema_version': 'beautyclinic.result.v1', 'request_id': request['request_id'],
            'mode': 'uipath_ai', 'route': 'products', 'reply': 'Pelembap adalah pilihan opsional.',
            'selected_product_ids': ['p-moisture'], 'selected_slot_ids': [],
            'needs_human_review': False, 'model_called': True}


def execution_fixture(request):
    return {'Result': 'Success', 'Code': 'FlowDebug', 'Data': {'finalStatus': 'Completed',
            'instanceId': 'instance-12345678', 'solutionId': 'solution-12345678', 'failed': [],
            'outputs': {'result': result_fixture(request)}, 'fullOutputPath': 'private-record.json'}}


class UiPathBackendTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = server.ClinicStore(Path(self.temp.name) / 'clinic.sqlite3')
        self.owner = self.store.new_session()
        self.env = patch.dict(os.environ, {'AGENT_BACKEND': 'uipath'})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.temp.cleanup()

    def test_explicit_uipath_configuration_has_its_own_mode(self):
        self.assertEqual(self.store.mode(), 'uipath_ai')

    def profile(self):
        return self.store.normalize_profile({'concern': 'Kulit kering', 'skin_type': 'dry',
                                             'budget': 200000, 'owned_categories': ['cleanser']})

    def test_snapshot_preserves_budget_filters_and_excludes_identity_without_writes(self):
        profile = self.profile()
        with self.store.connect() as db:
            before = dict(db.execute('SELECT * FROM sessions WHERE id=?', (self.owner,)).fetchone())
        snapshot = self.store.uipath_snapshot(self.owner, 'Produk untuk kulit kering', profile)
        budget = snapshot['recommendation']['budget_summary']
        self.assertEqual((budget['total_candidate_price'], budget['over_budget_by']), (215000, 15000))
        self.assertFalse(budget['all_candidates_fit'])
        raw = json.dumps(snapshot)
        self.assertNotIn(self.owner, raw)
        for forbidden in ('owner', 'username', 'password', 'cookie', 'context_token', 'api_key', 'allergies'):
            self.assertNotIn('"' + forbidden + '"', raw)
        self.assertLessEqual(len(snapshot['availability']['slots']), 16)
        self.assertTrue(all(item['available'] for item in snapshot['availability']['slots']))
        with self.store.connect() as db:
            self.assertEqual(dict(db.execute('SELECT * FROM sessions WHERE id=?', (self.owner,)).fetchone()), before)
            self.assertEqual(db.execute('SELECT COUNT(*) FROM bookings').fetchone()[0], 0)

    def test_full_default_snapshot_fits_cloud_limit_with_sixteen_slots(self):
        day = server.now().date() + dt.timedelta(days=1)
        if day.weekday() == 6:
            day += dt.timedelta(days=1)
        profile = self.store.normalize_profile({'concern': 'Kulit kering', 'skin_type': 'dry', 'budget': 250000})
        snapshot = self.store.uipath_snapshot(self.owner, 'Produk dan jadwal ' + day.isoformat(), profile)
        self.assertEqual(len(snapshot['availability']['slots']), 16)
        for ascii_mode in (True, False):
            encoded = json.dumps({'request': snapshot}, ensure_ascii=ascii_mode, separators=(',', ':'))
            self.assertLessEqual(len(encoded), 9500)
        expected = self.store.recommendation_result(profile)
        self.assertEqual([p['id'] for p in snapshot['recommendation']['products']], [p['id'] for p in expected['products']])

    def test_gates_never_dispatch_and_opt_out_persists(self):
        with patch.object(adapter, 'run_flow') as runner:
            response = self.store.chat(self.owner, {'message': 'Saya sulit bernapas', 'profile': self.profile()})
            self.assertTrue(response['review_required'])
            response = self.store.chat(self.owner, {'message': 'produk apa yang sesuai?',
                                       'profile': dict(self.profile(), concern='kulit iritasi')})
            self.assertTrue(response['review_required'])
            self.store.chat(self.owner, {'message': 'tidak mau produk', 'profile': self.profile()})
            response = self.store.chat(self.owner, {'message': 'produk apa saja?', 'profile': self.profile()})
            self.assertTrue(response['products_opted_out'])
            runner.assert_not_called()
        with self.assertRaises(server.APIError):
            self.store.uipath_snapshot(self.owner, 'produk', self.profile())

    def test_success_appends_trusted_budget_and_failure_never_falls_back(self):
        def successful_run(snapshot):
            return adapter.parse_execution(json.dumps(execution_fixture(snapshot)), snapshot)
        with patch.object(adapter, 'run_flow', side_effect=successful_run):
            response = self.store.chat(self.owner, {'message': 'Produk kulit kering', 'profile': self.profile()})
        self.assertEqual(response['mode'], 'uipath_ai')
        self.assertIn('Rp215.000', response['reply'])
        self.assertIn('Rp15.000', response['reply'])
        self.assertIn('Reservasi belum dibuat', response['reply'])
        self.assertEqual(response['integration']['status'], 'Completed')
        self.assertEqual(response['trace'][-1]['tool'], 'uipath_flow')
        with (patch.object(adapter, 'run_flow', side_effect=adapter.AdapterError('Workflow gagal')),
              patch.object(self.store, 'n8n_chat') as n8n,
              patch.object(self.store, 'live_chat') as direct):
            with self.assertRaises(server.APIError):
                self.store.chat(self.owner, {'message': 'Produk kulit kering', 'profile': self.profile()})
            n8n.assert_not_called()
            direct.assert_not_called()
        self.assertEqual(self.store.bookings(self.owner)['bookings'], [])

    def test_invalid_date_is_rejected_before_cloud_execution(self):
        with patch.object(adapter, 'run_flow') as runner:
            with self.assertRaises(server.APIError) as error:
                self.store.chat(self.owner, {'message': 'Jadwal 2000-01-01', 'profile': self.profile()})
            self.assertEqual(error.exception.status, 422)
            runner.assert_not_called()


class UiPathContractTests(unittest.TestCase):
    def test_private_project_pointer_precedes_portable_fallback_and_explicit_path_wins(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            public = root / 'uipath' / 'Beauty_Clinic' / 'Beauty_Clinic'
            private = root / 'private-project'
            explicit = root / 'explicit-project'
            for project in (public, private, explicit):
                project.mkdir(parents=True)
                (project / 'project.uiproj').write_text('{}', encoding='utf-8')
            pointer = root / '.runtime' / 'uipath' / 'project-path.txt'
            pointer.parent.mkdir(parents=True)
            node = root / 'node.exe'
            cli = root / 'cli.js'
            node.touch()
            cli.touch()
            with (patch.object(adapter, 'ROOT', root),
                  patch.dict(os.environ, {'UIPATH_NODE_EXE': str(node), 'UIPATH_FLOW_CLI': str(cli),
                                          'USERPROFILE': str(root), 'HOME': str(root)}, clear=True)):
                self.assertEqual(adapter.configuration()['project_dir'], public.resolve())
                pointer.write_text(str(private) + '\n', encoding='utf-8')
                self.assertEqual(adapter.configuration()['project_dir'], private.resolve())
                pointer.write_text('relative/project', encoding='utf-8')
                with self.assertRaises(adapter.AdapterError): adapter.configuration()
                with patch.dict(os.environ, {'UIPATH_PROJECT_DIR': str(explicit)}):
                    self.assertEqual(adapter.configuration()['project_dir'], explicit.resolve())

    def test_progress_prefix_requires_one_complete_trailing_envelope(self):
        request = request_fixture()
        serialized = json.dumps(execution_fixture(request), indent=2)
        progress = 'Uploading solution...\nPolling { not JSON }\nFetching output variables...\n'
        actual = adapter.parse_execution((progress + serialized + '\n').encode(), request)
        self.assertEqual(actual['receipt']['status'], 'Completed')
        for invalid in (progress + serialized + '\nmore output', progress + '{truncated',
                        serialized + '\n' + json.dumps({'not': 'an execution'}),
                        serialized.replace('"Code": "FlowDebug",', '"Code": "Faulted", "Code": "FlowDebug",')):
            with self.subTest(invalid=invalid[:30]):
                with self.assertRaises(adapter.AdapterError):
                    adapter.parse_execution(invalid, request)

    def test_completed_with_unknown_outputs_or_failed_execution_is_rejected(self):
        request = request_fixture()
        for edit in ('variablesError', 'missing', 'faulted', 'failed', 'incidents', 'code', 'result', 'returncode', 'oversized'):
            with self.subTest(edit=edit):
                envelope = execution_fixture(request)
                data = envelope['Data']
                if edit == 'variablesError': data['variablesError'] = {'attempts': 3}
                elif edit == 'missing': data['outputs'] = {}
                elif edit == 'faulted': data['finalStatus'] = 'Faulted'
                elif edit == 'failed': data['failed'] = [{'elementId': 'agent', 'status': 'Faulted'}]
                elif edit == 'incidents': data['incidents'] = [{'errorMessage': 'sensitive raw response'}]
                elif edit == 'code': envelope['Code'] = 'FlowDebugStudioWebHandoff'
                elif edit == 'result': envelope['Result'] = 'Failure'
                raw = json.dumps(envelope) if edit != 'oversized' else 'x' * (adapter.MAX_OUTPUT + 1)
                with self.assertRaises(adapter.AdapterError) as error:
                    adapter.parse_execution(raw, request, 1 if edit == 'returncode' else 0)
                self.assertNotIn('sensitive raw response', str(error.exception))

    def test_valid_object_and_json_string_results_but_no_fabricated_ids(self):
        request = request_fixture()
        for stringify in (False, True):
            envelope = execution_fixture(request)
            if stringify: envelope['Data']['outputs']['result'] = json.dumps(result_fixture(request))
            actual = adapter.parse_execution(json.dumps(envelope), request)
            self.assertEqual(actual['result']['request_id'], request['request_id'])
            self.assertNotIn('fullOutputPath', actual['receipt'])
        changes = ({'request_id': 'another-user'}, {'mode': 'n8n_ai'}, {'model_called': False},
                   {'reply': ''}, {'selected_product_ids': ['p-incomplete']},
                   {'selected_slot_ids': ['invented-slot']}, {'selected_product_ids': ['p-moisture'] * 2},
                   {'needs_human_review': 'false'}, {'schema_version': 'v2'}, {'extra': 'unsupported'})
        for change in changes:
            with self.subTest(change=change):
                result = result_fixture(request)
                result.update(change)
                with self.assertRaises(adapter.AdapterError): adapter.validate_result(request, result)
        request['expires_at'] = '2000-01-01T00:00:00+00:00'
        with self.assertRaises(adapter.AdapterError): adapter.validate_result(request, result_fixture(request))

    def test_child_environment_never_inherits_provider_or_app_secrets(self):
        child = adapter.cli_environment({'PATH': 'tool-path', 'USERPROFILE': 'demo-home',
            'AZURE_OPENAI_API_KEY': 'secret1', 'N8N_BRIDGE_SECRET': 'secret2',
            'AI_API_KEY': 'secret3', 'APP_ADMIN_PASSWORD': 'secret4', 'UNKNOWN_TOKEN': 'secret5'})
        self.assertEqual(child, {'PATH': 'tool-path', 'USERPROFILE': 'demo-home', 'NO_COLOR': '1'})

    def test_real_subprocess_contract_private_capture_and_input_cleanup(self):
        # A local Python stand-in exercises argv, file transport and capture. No cloud APIs.
        with tempfile.TemporaryDirectory(prefix='clinic adapter ') as temporary:
            root = Path(temporary)
            (root / 'Main.flow').write_text('{}', encoding='utf-8')
            script = root / 'fake_cli.py'
            script.write_text('''import json, os, pathlib, sys
assert sys.argv[1] == 'debug'
assert 'AZURE_OPENAI_API_KEY' not in os.environ
assert 'N8N_BRIDGE_SECRET' not in os.environ
path = sys.argv[sys.argv.index('--inputs')+1]
assert path.startswith('@')
request = json.loads(pathlib.Path(path[1:]).read_text(encoding='utf-8'))['request']
if request.get('message') == 'failure':
    print('raw-secret-from-provider', file=sys.stderr)
    print('raw-secret-from-provider')
    sys.exit(1)
result = {'schema_version':'beautyclinic.result.v1', 'request_id':request['request_id'],
 'mode':'uipath_ai','route':'products','reply':'Pilihan opsional.',
 'selected_product_ids':['p-moisture'],'selected_slot_ids':[],
 'needs_human_review':False,'model_called':True}
print(json.dumps({'Result':'Success','Code':'FlowDebug','Data':{'finalStatus':'Completed',
 'instanceId':'instance-12345678','solutionId':'solution-12345678','failed':[],
 'outputs':{'result':result}}}))
''', encoding='utf-8')
            options = dict(project_dir=root, cli_entry=script, node_exe=Path(sys.executable),
                           runtime_dir=root / 'runtime', timeout=10)
            captured = io.StringIO()
            with patch.dict(os.environ, {'AZURE_OPENAI_API_KEY': 'never-forward', 'N8N_BRIDGE_SECRET': 'never-forward'}), contextlib.redirect_stdout(captured), contextlib.redirect_stderr(captured):
                receipt = adapter.run_flow(request_fixture(), **options)['receipt']
                self.assertEqual(receipt['status'], 'Completed')
                self.assertRegex(receipt['flow_sha256'], r'^[a-f0-9]{64}$')
                request = dict(request_fixture(), message='failure')
                with self.assertRaises(adapter.AdapterError) as error:
                    adapter.run_flow(request, **options)
            self.assertEqual(captured.getvalue(), '')
            self.assertNotIn('raw-secret', str(error.exception))
            self.assertEqual(list((root / 'runtime').iterdir()), [])

    def test_concurrent_run_is_rejected_before_launch(self):
        adapter._RUN_LOCK.acquire()
        try:
            with self.assertRaises(adapter.AdapterError) as error:
                adapter.run_flow(request_fixture())
            self.assertEqual(error.exception.status, 429)
        finally:
            adapter._RUN_LOCK.release()

    def test_oversized_input_is_rejected_before_cli_upload(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            request = dict(request_fixture(), message='x' * 10000)
            with patch.object(adapter.subprocess, 'Popen') as popen:
                with self.assertRaises(adapter.AdapterError) as error:
                    adapter.run_flow(request, project_dir=root, cli_entry=root / 'fake',
                                     node_exe=Path(sys.executable), runtime_dir=root / 'runtime')
                self.assertEqual(error.exception.status, 422)
                popen.assert_not_called()

    def test_timeout_is_sanitized_cleans_input_and_does_not_retry(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'Main.flow').write_text('{}', encoding='utf-8')
            with (patch.object(adapter.subprocess, 'Popen') as popen,
                  patch.object(adapter, '_stop_process') as stop):
                process = popen.return_value
                process.communicate.side_effect = [subprocess.TimeoutExpired('private-command', 145),
                                                   (b'private-output', b'private-error')]
                with self.assertRaises(adapter.AdapterError) as error:
                    adapter.run_flow(request_fixture(), project_dir=root, cli_entry=root / 'fake',
                                     node_exe=Path(sys.executable), runtime_dir=root / 'runtime')
                self.assertIn('Status cloud belum pasti', str(error.exception))
                self.assertNotIn('private', str(error.exception))
                popen.assert_called_once()
                stop.assert_called_once_with(process)
            self.assertEqual(list((root / 'runtime').iterdir()), [])
            self.assertFalse(adapter._RUN_LOCK.locked())


if __name__ == '__main__':
    unittest.main()
