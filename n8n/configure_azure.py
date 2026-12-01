"""Prepare/apply local Azure credentials without writing keys to workflow files.

Default: validate .env and prepare an ignored runtime workflow. --apply imports
only this project's fixed credential/workflow IDs and activates the Docker app.
"""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.parse import parse_qs, urlsplit
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
MODEL_TYPE = '@n8n/n8n-nodes-langchain.lmChatAzureOpenAi'
CREDENTIAL_ID = 'beautyclinic-azure-openai'
WORKFLOW_ID = 'beautyclinic-ai'
AZURE_SUFFIXES = ('.openai.azure.com', '.services.ai.azure.com', '.cognitiveservices.azure.com')


class SetupError(Exception):
    """A safe message that never includes subprocess output or credential values."""


def normalize_endpoint(endpoint):
    """Accept known Azure inference routes; return the native v1 base URL."""
    if not isinstance(endpoint, str) or any(c.isspace() for c in endpoint):
        raise SetupError('AZURE_OPENAI_ENDPOINT harus berupa URL HTTPS Azure tanpa spasi.')
    try:
        url = urlsplit(endpoint)
        host = (url.hostname or '').lower()
        port = url.port
    except ValueError:
        raise SetupError('AZURE_OPENAI_ENDPOINT tidak valid.') from None
    if (url.scheme != 'https' or url.username or url.password or url.fragment
            or port not in (None, 443) or not any(host.endswith(s) for s in AZURE_SUFFIXES)
            or not re.fullmatch(r'[a-z0-9]+(?:[a-z0-9.-]*[a-z0-9])?', host)
            or any(not label or label.startswith('-') or label.endswith('-') for label in host.split('.'))):
        raise SetupError('Endpoint harus HTTPS pada hostname Azure OpenAI/Foundry yang didukung, tanpa userinfo atau fragment.')
    path = url.path.rstrip('/')
    if path not in ('', '/openai/v1', '/openai/v1/responses', '/openai/responses'):
        raise SetupError('Gunakan endpoint resource, /openai/v1, atau endpoint Azure Responses.')
    query = parse_qs(url.query, keep_blank_values=True)
    if url.query and (path != '/openai/responses' or set(query) != {'api-version'}
                      or len(query['api-version']) != 1 or not query['api-version'][0]):
        raise SetupError('Query endpoint tidak didukung; hanya api-version pada endpoint Responses preview yang diterima.')
    return f'https://{host}/openai/v1'


def read_settings(root):
    try:
        original = (root/'.env').read_text(encoding='utf-8-sig')
    except OSError:
        raise SetupError('File .env lokal tidak tersedia. Jalankan n8n/setup.py dan isi konfigurasi Azure.') from None
    settings = {}
    for raw in original.splitlines():
        line = raw.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        name, value = line.split('=', 1)
        name, value = name.strip(), value.strip()
        if name.startswith('export '):
            name = name[7:].strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
            value = value[1:-1]
        if name.startswith('AZURE_OPENAI_') and name in settings:
            raise SetupError('Terdapat konfigurasi AZURE_OPENAI yang duplikat di .env.')
        settings[name] = value
    required = ('AZURE_OPENAI_ENDPOINT', 'AZURE_OPENAI_DEPLOYMENT', 'AZURE_OPENAI_API_KEY')
    if any(not settings.get(name) for name in required):
        raise SetupError('Isi AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_DEPLOYMENT, dan AZURE_OPENAI_API_KEY di .env lokal.')
    endpoint = normalize_endpoint(settings['AZURE_OPENAI_ENDPOINT'])
    deployment = settings['AZURE_OPENAI_DEPLOYMENT']
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,127}', deployment):
        raise SetupError('Nama deployment Azure tidak valid.')
    key = settings['AZURE_OPENAI_API_KEY']
    if any(c.isspace() for c in key):
        raise SetupError('API key harus satu nilai tanpa spasi atau baris baru.')
    return original, endpoint, deployment, key


def prepare_workflow(root, deployment):
    workflow = json.loads((root/'n8n'/'workflow-ai.json').read_text(encoding='utf-8-sig'))
    models = [node for node in workflow['nodes'] if node['type'] == MODEL_TYPE]
    if workflow.get('id') != WORKFLOW_ID or len(models) != 1:
        raise SetupError('Template bukan workflow Azure BeautyClinic yang diharapkan.')
    models[0]['parameters']['model'] = {'__rl':True, 'mode':'id', 'value':deployment}
    models[0]['credentials'] = {'azureOpenAiApi': {'id':CREDENTIAL_ID, 'name':'BeautyClinic Azure OpenAI'}}
    workflow['meta']['templateCredsSetupCompleted'] = True
    destination = root/'.runtime'/'workflows'/'workflow-ai-azure.json'
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(workflow, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    return destination, workflow


def run_command(root, arguments, *, input_text=None, stage='Docker operation'):
    try:
        result = subprocess.run(['docker', 'compose', *arguments], cwd=root,
                                input=input_text, text=True, encoding='utf-8',
                                capture_output=True, timeout=120, check=False)
    except (OSError, subprocess.SubprocessError):
        raise SetupError(f'{stage} gagal; periksa Docker lokal. Output tidak ditampilkan untuk melindungi credential.') from None
    if result.returncode:
        raise SetupError(f'{stage} gagal; mode backend belum dapat dipastikan. Output tidak ditampilkan untuk melindungi credential.')


def import_payload(root, payload, kind):
    # These are fixed project-specific paths and CLI verbs, never user input.
    plural = 'credentials' if kind == 'credential' else 'workflow'
    path = f'/tmp/beautyclinic-azure-{plural}.json'
    script = (f'set -eu; umask 077; trap \'rm -f -- "{path}"\' EXIT; '
              f'cat > "{path}"; n8n import:{plural} --input="{path}"')
    try:
        run_command(root, ['exec', '-T', 'n8n', 'sh', '-c', script],
                    input_text=json.dumps(payload, ensure_ascii=False), stage=f'{kind} import')
    finally:
        # Also clean up if the host docker client timed out or was interrupted.
        run_command(root, ['exec', '-T', 'n8n', 'rm', '-f', '--', path], stage=f'{kind} cleanup')


def wait_ready():
    deadline = time.monotonic()+45
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen('http://127.0.0.1:5678/healthz/readiness', timeout=2) as response:
                if response.status == 200:
                    return
        except (OSError, urllib.error.URLError):
            pass
        time.sleep(1)
    raise SetupError('n8n belum siap setelah restart. Konfigurasi mode backend dipertahankan.')


def atomic_env_write(root, content):
    temporary = root/'.env.azure.tmp'
    created = False
    try:
        # 0600 on POSIX; Windows inherits the project's existing user ACL.
        fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        created = True
        with os.fdopen(fd, 'w', encoding='utf-8', newline='') as stream:
            stream.write(content)
        os.replace(temporary, root/'.env')
    finally:
        if created:
            temporary.unlink(missing_ok=True)


def activate_settings(original):
    updates = {'AGENT_BACKEND':'n8n', 'N8N_WORKFLOW_MODE':'ai',
               'N8N_WEBHOOK_URL':'http://n8n:5678/webhook/beautyclinic-ai'}
    seen, lines = set(), []
    for line in original.splitlines():
        name = line.split('=', 1)[0].strip().removeprefix('export ').strip()
        if '=' in line and name in updates:
            lines.append(f'{name}={updates[name]}')
            seen.add(name)
        else:
            lines.append(line)
    lines.extend(f'{name}={value}' for name, value in updates.items() if name not in seen)
    return '\n'.join(lines)+'\n'


def configure(root=ROOT, *, apply=False):
    root = Path(root)
    original, endpoint, deployment, key = read_settings(root)
    destination, workflow = prepare_workflow(root, deployment)
    if not apply:
        print('Konfigurasi valid. Workflow privat disiapkan tanpa key; mode runtime belum diubah.')
        print('Gunakan --apply untuk impor dan aktivasi n8n Docker. Tidak ada panggilan model oleh helper ini.')
        return destination
    credential = [{'id':CREDENTIAL_ID, 'name':'BeautyClinic Azure OpenAI', 'type':'azureOpenAiApi',
                   'data':{'endpointType':'foundry', 'foundryEndpoint':endpoint, 'apiKey':key}}]
    import_payload(root, credential, 'credential')
    import_payload(root, workflow, 'workflow')
    run_command(root, ['exec', '-T', 'n8n', 'n8n', 'publish:workflow', f'--id={WORKFLOW_ID}'], stage='workflow publish')
    run_command(root, ['restart', 'n8n'], stage='n8n restart')
    wait_ready()
    atomic_env_write(root, activate_settings(original))
    try:
        run_command(root, ['up', '-d', '--no-deps', '--force-recreate', 'clinic'], stage='clinic activation')
    except (SetupError, KeyboardInterrupt):
        atomic_env_write(root, original)
        raise SetupError('Aktivasi clinic gagal. Isi .env dipulihkan; periksa status container sebelum mencoba lagi.') from None
    print('Credential dan workflow Azure diimpor; n8n direstart dan backend memakai mode n8n_ai.')
    print('Helper belum memanggil provider. Jalankan smoke test AI untuk membuktikan inference dan tool loop.')
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true', help='Import credential/workflow, publish, restart n8n and activate the local Docker backend.')
    args = parser.parse_args()
    try:
        configure(apply=args.apply)
    except SetupError as exc:
        print(f'Konfigurasi Azure gagal: {exc}')
        return 1
    except (OSError, ValueError, KeyError, KeyboardInterrupt):
        print('Konfigurasi Azure tidak selesai. Periksa template, izin file, dan status Docker lokal. Tidak ada detail credential yang dicetak.')
        return 1
    return 0


if __name__=='__main__':
    raise SystemExit(main())
