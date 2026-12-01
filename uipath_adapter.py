"""Local, read-only bridge to the official UiPath Maestro cloud debug runner.

The CLI owns authentication. Its output is private; only validated result fields
and a small execution receipt may leave this module. No provider secrets are read.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import tempfile
import threading

ROOT = Path(__file__).resolve().parent
MAX_OUTPUT = 1_000_000
MAX_INPUT = 9_500
_RUN_LOCK = threading.Lock()


class AdapterError(Exception):
    def __init__(self, message, status=502):
        self.status = status
        super().__init__(message)


def configuration():
    """Discover installed tools and the exported solution; explicit paths win."""
    home = Path.home()
    project = os.getenv('UIPATH_PROJECT_DIR')
    pointer = ROOT / '.runtime' / 'uipath' / 'project-path.txt'
    if not project and pointer.exists():
        try:
            if not pointer.is_file() or pointer.is_symlink() or pointer.stat().st_size > 4096:
                raise ValueError()
            text = pointer.read_text(encoding='utf-8-sig').strip()
            if not text or '\n' in text or '\r' in text or '\0' in text or not Path(text).is_absolute():
                raise ValueError()
            project = Path(text)
            if not project.is_dir() or not (project / 'project.uiproj').is_file():
                raise ValueError()
        except (OSError, UnicodeError, ValueError):
            raise AdapterError('Pointer project UiPath lokal tidak valid. Isi .runtime/uipath/project-path.txt dengan satu path absolut ke folder project.uiproj.', 503) from None
    if not project:
        candidates = (ROOT / 'uipath' / 'Beauty_Clinic' / 'Beauty_Clinic',
                      ROOT / 'uipath' / 'Beauty_Clinic')
        project = next((p for p in candidates if (p / 'project.uiproj').is_file()), None)
    cli = os.getenv('UIPATH_FLOW_CLI')
    if not cli:
        candidates = []
        for extensions in (home / '.vscode' / 'extensions', home / '.vscode-insiders' / 'extensions'):
            if extensions.is_dir():
                candidates.extend(extensions.glob('uipath.uipath-maestro-*/dist/node_modules/@uipath/flow-tool/dist/index.js'))
        cli = max(candidates, key=lambda p: p.stat().st_mtime, default=None)
    node = os.getenv('UIPATH_NODE_EXE') or shutil.which('node')
    if not node:
        bundled = home / '.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe'
        node = bundled if bundled.is_file() else None
    try:
        timeout = int(os.getenv('UIPATH_FLOW_TIMEOUT_SECONDS', '120'))
    except ValueError:
        raise AdapterError('UIPATH_FLOW_TIMEOUT_SECONDS harus angka antara 10 dan 120.', 503) from None
    if not 10 <= timeout <= 120:
        raise AdapterError('UIPATH_FLOW_TIMEOUT_SECONDS harus angka antara 10 dan 120.', 503)
    if not project or not (Path(project) / 'project.uiproj').is_file():
        raise AdapterError('Project UiPath belum ditemukan. Atur UIPATH_PROJECT_DIR ke folder project.uiproj.', 503)
    if not cli or not Path(cli).is_file() or not node or not Path(node).is_file():
        raise AdapterError('UiPath Maestro CLI atau Node.js belum ditemukan. Pasang extension UiPath Maestro dan Node.js.', 503)
    return {'project_dir': Path(project).resolve(), 'cli_entry': Path(cli).resolve(),
            'node_exe': Path(node).resolve(), 'timeout': timeout,
            'runtime_dir': ROOT / '.runtime' / 'uipath'}


def configured():
    try:
        configuration()
        return True
    except (AdapterError, OSError):
        return False


def cli_environment(environ=None):
    """Only OS/runtime settings, never inherited application/provider secrets."""
    source = os.environ if environ is None else environ
    allowed = {'PATH', 'PATHEXT', 'SYSTEMROOT', 'WINDIR', 'COMSPEC', 'USERPROFILE',
               'HOME', 'HOMEDRIVE', 'HOMEPATH', 'APPDATA', 'LOCALAPPDATA', 'TEMP', 'TMP',
               'PROGRAMFILES', 'PROGRAMFILES(X86)', 'PROGRAMW6432', 'PROGRAMDATA',
               'LANG', 'LC_ALL', 'LC_CTYPE', 'TZ', 'NUMBER_OF_PROCESSORS',
               'PROCESSOR_ARCHITECTURE', 'PROCESSOR_ARCHITEW6432',
               'NODE_EXTRA_CA_CERTS', 'SSL_CERT_FILE', 'SSL_CERT_DIR',
               'HTTP_PROXY', 'HTTPS_PROXY', 'NO_PROXY'}
    result = {key: value for key, value in source.items() if key.upper() in allowed}
    result['NO_COLOR'] = '1'
    return result


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key')
        result[key] = value
    return result


def _trailing_envelope(raw):
    """Skip progress lines, never guess by slicing between arbitrary braces."""
    if isinstance(raw, bytes):
        text = raw.decode('utf-8-sig')
    elif isinstance(raw, str):
        text = raw.lstrip('\ufeff')
    else:
        raise ValueError('invalid CLI output type')
    decoder = json.JSONDecoder(object_pairs_hook=_unique_object)
    # A CLI JSON envelope starts on its own line. Nested objects do not consume
    # the final outer braces, so raw_decode + empty trailing text rejects them.
    starts = [match.start(1) for match in re.finditer(r'(?m)^[ \t]*(\{)', text)]
    for start in reversed(starts[-64:]):
        try:
            value, end = decoder.raw_decode(text, start)
        except (ValueError, RecursionError):
            continue
        if not text[end:].strip():
            return value
    raise ValueError('no complete trailing CLI envelope')


def validate_result(request, value):
    """Validate a declared flow output against the exact supplied snapshot."""
    try:
        if isinstance(value, str):
            if len(value.encode('utf-8')) > 30000:
                raise ValueError()
            value = json.loads(value, object_pairs_hook=_unique_object)
        required = {'schema_version', 'request_id', 'mode', 'route', 'reply',
                    'selected_product_ids', 'selected_slot_ids',
                    'needs_human_review', 'model_called'}
        if not isinstance(value, dict) or set(value) != required:
            raise ValueError()
        if (value['schema_version'] != 'beautyclinic.result.v1'
                or value['request_id'] != request['request_id']
                or value['mode'] != 'uipath_ai'
                or value['route'] not in ('products', 'slots', 'catalog')
                or value['model_called'] is not True
                or type(value['needs_human_review']) is not bool):
            raise ValueError()
        reply = value['reply']
        if not isinstance(reply, str) or not reply.strip() or len(reply) > 5000:
            raise ValueError()
        for field, candidates, limit in (
                ('selected_product_ids', request['recommendation']['products'], 3),
                ('selected_slot_ids', request['availability']['slots'], 16)):
            ids = value[field]
            permitted = {item['id'] for item in candidates}
            if (not isinstance(ids, list) or len(ids) > limit
                    or any(not isinstance(item, str) for item in ids)
                    or len(set(ids)) != len(ids) or not set(ids) <= permitted):
                raise ValueError()
        if value['needs_human_review'] and value['selected_product_ids']:
            raise ValueError()
        if not request['profile']['wants_products'] and value['selected_product_ids']:
            raise ValueError()
        expires = dt.datetime.fromisoformat(request['expires_at'])
        if expires.tzinfo is None or expires <= dt.datetime.now(dt.timezone.utc):
            raise ValueError()
    except (ValueError, TypeError, KeyError, OverflowError, RecursionError):
        raise AdapterError('Hasil UiPath tidak sesuai kontrak atau snapshot sudah kedaluwarsa. Tidak ada transaksi yang dilakukan.') from None
    return dict(value, reply=reply.strip())


def parse_execution(raw, request, returncode=0):
    """Completed does not imply that declared output variables were retrieved."""
    try:
        if returncode != 0 or len(raw) > MAX_OUTPUT:
            raise ValueError()
        envelope = _trailing_envelope(raw)
        data = envelope['Data']
        if (envelope.get('Result') != 'Success' or envelope.get('Code') != 'FlowDebug'
                or data.get('finalStatus') != 'Completed'
                or not isinstance(data.get('failed'), list) or data['failed']
                or data.get('incidents') or 'variablesError' in data
                or data.get('missingOutputs') or not isinstance(data.get('outputs'), dict)
                or 'result' not in data['outputs']):
            raise ValueError()
        for key in ('instanceId', 'solutionId'):
            if not isinstance(data.get(key), str) or not re.fullmatch(r'[A-Za-z0-9_-]{8,100}', data[key]):
                raise ValueError()
    except (ValueError, TypeError, KeyError, AttributeError, UnicodeError):
        raise AdapterError('Eksekusi UiPath belum berhasil atau hasilnya belum dapat dibaca. Periksa Executions di UiPath. Tidak ada fallback atau transaksi yang dilakukan.') from None
    result = validate_result(request, data['outputs']['result'])
    return {'result': result, 'receipt': {'backend': 'uipath', 'status': 'Completed',
            'instance_id': data['instanceId'], 'solution_id': data['solutionId']}}


def _stop_process(process):
    if os.name == 'nt':
        try:
            subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           timeout=10, creationflags=subprocess.CREATE_NO_WINDOW)
        except (OSError, subprocess.TimeoutExpired):
            pass
        if process.poll() is None:
            process.kill()
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    process.wait(timeout=10)


def run_flow(request, *, project_dir=None, cli_entry=None, node_exe=None,
             runtime_dir=None, timeout=None):
    """One real official CLI run, with private capture and no automatic retry."""
    if not _RUN_LOCK.acquire(blocking=False):
        raise AdapterError('Workflow UiPath sedang memproses permintaan lain. Coba kembali setelah selesai.', 429)
    try:
        if any(value is None for value in (project_dir, cli_entry, node_exe)):
            config = configuration()
            project_dir = project_dir or config['project_dir']
            cli_entry = cli_entry or config['cli_entry']
            node_exe = node_exe or config['node_exe']
            timeout = timeout or config['timeout']
        timeout = timeout or 120
        runtime_dir = Path(runtime_dir or ROOT / '.runtime' / 'uipath')
        project_dir = Path(project_dir).resolve()
        # Conservative ASCII serialization also bounds JS UTF-16 input length.
        if len(json.dumps({'request': request}, ensure_ascii=True, separators=(',', ':'))) > MAX_INPUT:
            raise AdapterError('Snapshot terlalu besar untuk workflow demo.', 422)
        input_bytes = json.dumps({'request': request}, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
        flow_files = sorted(project_dir.glob('*.flow'))
        if len(flow_files) != 1:
            raise AdapterError('Project UiPath harus memiliki satu file flow utama.', 503)
        flow_hash = hashlib.sha256(flow_files[0].read_bytes()).hexdigest()
        runtime_dir.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='request-', dir=runtime_dir) as temporary:
            input_path = Path(temporary) / 'input.json'
            input_path.write_bytes(input_bytes)
            command = [str(node_exe), str(cli_entry), 'debug', str(project_dir),
                       '--inputs', '@' + str(input_path), '--summary', '--timeout', str(timeout)]
            options = {'cwd': str(project_dir), 'env': cli_environment(), 'shell': False,
                       'stdin': subprocess.DEVNULL, 'stdout': subprocess.PIPE, 'stderr': subprocess.PIPE}
            if os.name == 'nt':
                options['creationflags'] = subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
            else:
                options['start_new_session'] = True
            try:
                process = subprocess.Popen(command, **options)
                try:
                    stdout, _private_stderr = process.communicate(timeout=timeout + 25)
                except subprocess.TimeoutExpired:
                    _stop_process(process)
                    process.communicate()
                    raise AdapterError('Waktu tunggu UiPath habis. Status cloud belum pasti; periksa Executions sebelum mencoba lagi. Tidak ada reservasi yang dibuat.') from None
            except OSError:
                raise AdapterError('UiPath CLI tidak dapat dijalankan. Periksa instalasi dan konfigurasi lokal.', 503) from None
            output = parse_execution(stdout, request, process.returncode)
            output['receipt']['flow_sha256'] = flow_hash
            return output
    finally:
        _RUN_LOCK.release()
