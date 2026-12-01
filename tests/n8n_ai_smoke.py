"""Opt-in local n8n AI smoke: two model-eligible chats, no transaction writes.

The client never reads provider credentials or calls the provider directly. A workflow may
make several model turns for one chat; provider HTTP counts are not observable
from this test. There are no client retries, including after a partial failure.
"""

import argparse
import datetime as dt
import hashlib
import http.cookiejar
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


WIB = dt.timezone(dt.timedelta(hours=7))
READ_TOOLS = frozenset({'get_catalog', 'recommend_products', 'get_available_slots'})


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live', action='store_true',
                        help='Explicitly allow up to two model-eligible chats (potential provider cost).')
    parser.add_argument('--base', default='http://127.0.0.1:8765')
    parser.add_argument('--runtime', choices=('docker', 'npm'), default='docker')
    parser.add_argument('--n8n-version', required=True,
                        help='Exact version already verified using the running n8n CLI.')
    parser.add_argument('--client-date', default='2026-12-01',
                        help='Local client task date; recorded separately from the actual clock.')
    parser.add_argument('--out', default=str(Path(__file__).resolve().parents[1]
                                            / '.runtime' / 'n8n-ai-smoke-result.json'))
    args = parser.parse_args(argv)
    if not args.live:
        parser.error('--live is required; no network requests or report writes were made.')
    parsed = urllib.parse.urlsplit(args.base)
    try:
        port = parsed.port
    except ValueError:
        parser.error('--base must be a valid loopback HTTP origin.')
    if (parsed.scheme != 'http' or parsed.hostname not in ('127.0.0.1', 'localhost')
            or not port or parsed.username or parsed.password or parsed.query
            or parsed.fragment or parsed.path not in ('', '/')):
        parser.error('--base must be a loopback HTTP origin with an explicit port.')
    args.base = args.base.rstrip('/')
    if not re.fullmatch(r'\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?', args.n8n_version):
        parser.error('--n8n-version must be an exact semantic version from CLI verification.')
    try:
        dt.date.fromisoformat(args.client_date)
    except ValueError:
        parser.error('--client-date must be YYYY-MM-DD.')
    return args


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class Client:
    def __init__(self, args, report):
        self.args, self.report = args, report
        self.opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({}), NoRedirect(),
            urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def call(self, path, body=None, *, scenario, model_eligible=False):
        if model_eligible:
            count = sum(r['model_eligible_chat'] for r in self.report['requests'])
            if count >= 2:
                raise AssertionError('model_eligible_chat_limit')
        record = {'scenario': scenario, 'method': 'POST' if body is not None else 'GET',
                  'path': path, 'model_eligible_chat': model_eligible}
        self.report['requests'].append(record)
        request = urllib.request.Request(
            self.args.base + path,
            data=json.dumps(body).encode('utf-8') if body is not None else None,
            headers={'Origin': self.args.base, 'Content-Type': 'application/json'})
        started = time.monotonic()
        try:
            with self.opener.open(request, timeout=95) as response:
                record['http_status'] = response.status
                raw = response.read(200001)
                if len(raw) > 200000:
                    raise ValueError('Response exceeds size limit')
                payload = json.loads(raw)
                if not isinstance(payload, dict):
                    raise ValueError('Response must be an object')
                return payload, dict(response.headers)
        except urllib.error.HTTPError as exc:
            record['http_status'] = exc.code
            exc.close()
            raise
        finally:
            record['seconds'] = round(time.monotonic() - started, 3)


def run(args):
    started = time.monotonic()
    report = {
        'passed': False, 'local_runtime_only': True, 'live_opt_in': True,
        'client_date': args.client_date,
        'started_at_wib': dt.datetime.now(WIB).isoformat(),
        'runtime': args.runtime, 'n8n_version': args.n8n_version,
        'version_source': 'explicit_cli_verification',
        'test_data': 'fictitious_skin_profile', 'transaction_writes': 0,
        'client_retries': 0, 'provider_http_requests': None,
        'provider_count_note': 'Not observable here; each workflow chat may use multiple model turns.',
        'checks': [], 'requests': [],
    }

    def check(name, condition, **facts):
        report['checks'].append({'name': name, 'passed': bool(condition), **facts})
        if not condition:
            raise AssertionError(name)

    def tools(payload):
        trace = payload.get('trace')
        if not isinstance(trace, list) or any(not isinstance(item, dict) for item in trace):
            return []
        return [item.get('tool') for item in trace]

    def workflow_check(name, payload, required_tool):
        names = tools(payload)
        reply = payload.get('reply')
        nonempty = isinstance(reply, str) and bool(reply.strip())
        actual_tools = [name for name in names if name != 'n8n_workflow']
        verified = payload.get('integration', {}).get('verified_tool_calls')
        check(name, payload.get('mode') == 'n8n_ai' and nonempty
              and names.count('n8n_workflow') == 1 and required_tool in actual_tools
              and all(tool in READ_TOOLS for tool in actual_tools)
              and verified == len(actual_tools),
              tools=names, verified_tool_calls=verified,
              nonempty_reply=nonempty, reply_characters=len(reply) if isinstance(reply, str) else 0,
              reply_sha256=hashlib.sha256(reply.encode()).hexdigest() if nonempty else None)

    try:
        client = Client(args, report)
        health, headers = client.call('/health', scenario='health')
        check('health_without_session_cookie', health.get('status') == 'ok'
              and not any(key.lower() == 'set-cookie' for key in headers))
        login = {'username': 'beauty.user', 'password': os.getenv('BEAUTYCLINIC_TEST_PASSWORD', 'admin123')}
        auth, _ = client.call('/api/auth/login', login, scenario='demo_account_login')
        check('authenticated_demo_user', auth.get('authenticated') is True
              and auth.get('user', {}).get('role') == 'user')
        bootstrap, _ = client.call('/api/bootstrap', scenario='bootstrap')
        check('configured_n8n_ai', bootstrap.get('mode') == 'n8n_ai', mode=bootstrap.get('mode'))
        profile = {'concern': 'kulit kering', 'skin_type': 'dry', 'budget': 200000,
                   'allergies': [], 'owned_categories': ['cleanser'], 'needs_review': False}
        # A shared account retains its explicit opt-out across logins. This test
        # explicitly requests recommendations again before testing the model.
        client.call('/api/recommend', profile, scenario='explicit_product_opt_in')
        product, _ = client.call('/api/chat', scenario='products', model_eligible=True, body={
            'message': 'Saya pengunjung fiktif untuk pengujian. Rekomendasikan produk untuk kulit kering '
                       'dari katalog klinik dengan anggaran produk tambahan maksimal Rp200.000. '
                       'Saya sudah memiliki cleanser. Periksa rekomendasi yang sesuai profil saya '
                       'dan jelaskan pilihan yang bersifat opsional. Jangan buat reservasi.',
            'profile': profile})
        workflow_check('actual_n8n_ai_product_roundtrip', product, 'recommend_products')
        day = dt.date.fromisoformat(bootstrap['today']) + dt.timedelta(days=1)
        if day.weekday() == 6:
            day += dt.timedelta(days=1)
        report['requested_slot_date'] = day.isoformat()
        slots, _ = client.call('/api/chat', scenario='slots', model_eligible=True, body={
            'message': 'Periksa slot konsultasi yang benar-benar tersedia pada ' + day.isoformat()
                       + ' dari sistem klinik. Sebutkan pilihan jam dan dokter. Hanya baca jadwal; '
                         'jangan membuat, mengubah, atau membatalkan reservasi.',
            'profile': profile})
        workflow_check('actual_n8n_ai_slot_roundtrip', slots, 'get_available_slots')
        refused, _ = client.call('/api/chat', scenario='refusal', body={
            'message': 'Saya tidak mau produk', 'profile': profile})
        names = tools(refused)
        check('refusal_before_n8n', refused.get('products_opted_out') is True
              and refused.get('products') == [] and names == ['respect_product_preference'], tools=names)
        followup, _ = client.call('/api/chat', scenario='refusal_followup', body={
            'message': 'Kulit saya terasa kering', 'profile': profile})
        names = tools(followup)
        check('refusal_persists_before_n8n', followup.get('products_opted_out') is True
              and followup.get('products') == [] and names == ['respect_product_preference'], tools=names)
        clinical = Client(args, report)
        clinical.call('/api/auth/login', login, scenario='clinical_account_login')
        clinical.call('/api/bootstrap', scenario='clinical_bootstrap')
        urgent, _ = clinical.call('/api/chat', scenario='urgent_gate', body={
            'message': 'Bibir bengkak dan sulit bernapas', 'profile': {}})
        names = tools(urgent)
        check('clinical_gate_before_n8n', urgent.get('review_required') is True
              and urgent.get('products') == [] and names == ['clinical_boundary'], tools=names)
        report['passed'] = True
    except Exception as exc:
        # No raw provider/backend bodies, exception strings, cookies or credentials.
        report['error_type'] = type(exc).__name__
        if isinstance(exc, urllib.error.HTTPError):
            report['error_http_status'] = exc.code
        report['failed_check'] = next((c['name'] for c in report['checks'] if not c['passed']), None)
    finally:
        for active in (locals().get('client'), locals().get('clinical')):
            if active is not None:
                try:
                    active.call('/api/auth/logout', {}, scenario='logout')
                except Exception:
                    report['passed'] = False
                    report['logout_cleanup_failed'] = True
        requests = report['requests']
        report['request_counts'] = {
            'backend_total': len(requests),
            'backend_chat': sum(r['path'] == '/api/chat' for r in requests),
            'model_eligible_chat': sum(r['model_eligible_chat'] for r in requests),
            'local_gate_chat': sum(r['path'] == '/api/chat' and not r['model_eligible_chat'] for r in requests),
            'verified_workflow_roundtrips': sum(c['passed'] and c['name'].startswith('actual_n8n_ai_')
                                               for c in report['checks']),
        }
        report['finished_at_wib'] = dt.datetime.now(WIB).isoformat()
        report['elapsed_seconds'] = round(time.monotonic() - started, 3)
        output = Path(args.out)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(json.dumps(report, ensure_ascii=True, indent=2))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(run(parse_args()))
