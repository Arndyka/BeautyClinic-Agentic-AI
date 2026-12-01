"""Offline checks for Azure setup: dummy credentials only; no Docker/provider calls."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('configure_azure', ROOT/'n8n'/'configure_azure.py')
azure = importlib.util.module_from_spec(spec)
spec.loader.exec_module(azure)
DUMMY_KEY = 'dummy-offline-credential-never-real'


class AzureSetupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root/'n8n').mkdir()
        (self.root/'n8n'/'workflow-ai.json').write_bytes((ROOT/'n8n'/'workflow-ai.json').read_bytes())
        self.initial = ('# keep comments and unrelated values\nN8N_WORKFLOW_MODE=simulation\n'
                        'ADMIN_KEY=keep-this\n'
                        'AZURE_OPENAI_ENDPOINT=https://example.openai.azure.com/openai/responses?api-version=2025-04-01-preview\n'
                        'AZURE_OPENAI_DEPLOYMENT=example-deployment\n'
                        f'AZURE_OPENAI_API_KEY={DUMMY_KEY}\n')
        (self.root/'.env').write_text(self.initial, encoding='utf-8')

    def test_endpoint_normalization_and_rejection(self):
        for path in ['', '/', '/openai/v1/', '/openai/v1/responses', '/openai/responses?api-version=2025-04-01-preview']:
            self.assertEqual(azure.normalize_endpoint('https://example.openai.azure.com'+path),
                             'https://example.openai.azure.com/openai/v1')
        for url in ['http://example.openai.azure.com', 'https://example.openai.azure.com.evil.com',
                    'https://user:pass@example.openai.azure.com', 'https://127.0.0.1',
                    'https://example.openai.azure.com:444', 'https://example.openai.azure.com/other',
                    'https://example.openai.azure.com/openai/v1?secret=bad',
                    'https://example.openai.azure.com/#fragment']:
            with self.subTest(url=url), self.assertRaises(azure.SetupError):
                azure.normalize_endpoint(url)

    def test_responses_model_uses_compatible_agent_and_bounded_read_tools(self):
        workflow = json.loads((ROOT/'n8n'/'workflow-ai.json').read_text())
        model = next(n for n in workflow['nodes'] if n['type']==azure.MODEL_TYPE)
        agent = next(n for n in workflow['nodes'] if n['type']=='@n8n/n8n-nodes-langchain.agent')
        # n8n 2.49.8's ToolsAgent V2 explicitly rejects Responses API models.
        if model['parameters'].get('responsesApiEnabled'):
            self.assertGreaterEqual(agent['typeVersion'], 3)
        self.assertEqual(agent['parameters']['options']['maxIterations'], 4)
        tools = {name for name, connection in workflow['connections'].items() if 'ai_tool' in connection}
        self.assertEqual(tools, {'get_catalog', 'recommend_products', 'get_available_slots'})

    def test_prepare_keeps_credentials_out_of_files_and_output(self):
        out = io.StringIO()
        with patch.object(azure, 'run_command') as run, contextlib.redirect_stdout(out):
            result = azure.configure(self.root, apply=False)
        run.assert_not_called()
        self.assertEqual((self.root/'.env').read_text(), self.initial)
        runtime = Path(result)
        text = runtime.read_text()
        self.assertNotIn(DUMMY_KEY, text+out.getvalue())
        self.assertNotIn('example.openai.azure.com', text)
        data = json.loads(text)
        model = next(n for n in data['nodes'] if n['type']==azure.MODEL_TYPE)
        self.assertEqual(model['parameters']['model']['value'], 'example-deployment')
        self.assertEqual(model['credentials']['azureOpenAiApi']['id'], azure.CREDENTIAL_ID)
        public = json.loads((ROOT/'n8n'/'workflow-ai.json').read_text())
        self.assertTrue(all('credentials' not in n for n in public['nodes']))

    def test_success_imports_before_activation_and_never_uses_key_in_command(self):
        calls = []
        def run(root, arguments, *, input_text=None, stage=''):
            self.assertNotIn(DUMMY_KEY, ' '.join(arguments))
            if 'import' in stage or 'publish' in stage:
                self.assertEqual((self.root/'.env').read_text(), self.initial)
            calls.append((arguments, input_text, stage))
        with patch.object(azure, 'run_command', side_effect=run), patch.object(azure, 'wait_ready'), contextlib.redirect_stdout(io.StringIO()) as out:
            azure.configure(self.root, apply=True)
        credential_payloads = [body for _, body, _ in calls if body and DUMMY_KEY in body]
        self.assertEqual(len(credential_payloads), 1)
        cred = json.loads(credential_payloads[0])[0]
        self.assertEqual(cred['data']['endpointType'], 'foundry')
        self.assertEqual(cred['data']['foundryEndpoint'], 'https://example.openai.azure.com/openai/v1')
        env = (self.root/'.env').read_text()
        self.assertIn('N8N_WORKFLOW_MODE=ai\n', env)
        self.assertIn('ADMIN_KEY=keep-this\n', env)
        self.assertNotIn(DUMMY_KEY, out.getvalue())
        self.assertTrue(any('--force-recreate' in args and args[-1]=='clinic' for args, _, _ in calls))

    def test_import_and_publish_failures_do_not_activate_ai(self):
        for failure in ['credential import', 'workflow import', 'workflow publish']:
            with self.subTest(stage=failure):
                calls = []
                def run(root, arguments, *, input_text=None, stage=''):
                    calls.append((arguments, stage))
                    if stage==failure:
                        raise azure.SetupError('Simulated operation failure.')
                with patch.object(azure, 'run_command', side_effect=run), patch.object(azure, 'wait_ready'), self.assertRaises(azure.SetupError):
                    azure.configure(self.root, apply=True)
                self.assertEqual((self.root/'.env').read_text(), self.initial)
                self.assertFalse(any('restart' in args or '--force-recreate' in args for args, _ in calls))
                self.assertTrue(any('cleanup' in stage for _, stage in calls))

    def test_clinic_activation_failure_restores_env(self):
        def run(root, arguments, *, input_text=None, stage=''):
            if stage=='clinic activation':
                raise azure.SetupError('Simulated operation failure.')
        with patch.object(azure, 'run_command', side_effect=run), patch.object(azure, 'wait_ready'), self.assertRaises(azure.SetupError):
            azure.configure(self.root, apply=True)
        self.assertEqual((self.root/'.env').read_text(), self.initial)
        self.assertFalse((self.root/'.env.azure.tmp').exists())

    def test_command_failure_does_not_expose_captured_output(self):
        result = type('Result', (), {'returncode':1, 'stdout':DUMMY_KEY, 'stderr':DUMMY_KEY})()
        with patch.object(azure.subprocess, 'run', return_value=result), self.assertRaises(azure.SetupError) as failure:
            azure.run_command(self.root, ['version'], stage='Docker check')
        self.assertNotIn(DUMMY_KEY, str(failure.exception))


if __name__=='__main__':
    unittest.main()
