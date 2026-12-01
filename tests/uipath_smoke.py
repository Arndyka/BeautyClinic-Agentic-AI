"""Opt-in live local website -> UiPath Cloud -> Azure check. No booking writes.

Run only after configuring the tenant: python tests/uipath_smoke.py --run-live
This calls the configured model and may consume provider/UiPath quota.
"""
import argparse
import datetime as dt
import http.cookiejar
import json
from pathlib import Path
import urllib.parse
import urllib.request


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', default='http://127.0.0.1:8766')
    parser.add_argument('--scenario', choices=('products', 'slots', 'both'), default='both')
    parser.add_argument('--run-live', action='store_true')
    parser.add_argument('--output', type=Path, default=Path('.runtime/uipath/website-live-result.json'))
    args = parser.parse_args()
    if not args.run_live:
        parser.error('--run-live is required; no inference was performed')
    parsed = urllib.parse.urlparse(args.base)
    if parsed.scheme != 'http' or parsed.hostname not in ('127.0.0.1', 'localhost') or parsed.path not in ('', '/'):
        parser.error('--base must be a loopback HTTP origin')
    base = args.base.rstrip('/')
    client = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def call(path, body=None):
        headers = {'Origin': base}
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            headers['Content-Type'] = 'application/json'
        request = urllib.request.Request(base + path, data=data, headers=headers)
        with client.open(request, timeout=180) as response:
            return json.load(response)

    call('/api/auth/login', {'username': 'beauty.user', 'password': 'admin123'})
    try:
        boot = call('/api/bootstrap')
        assert boot['mode'] == 'uipath_ai', 'Expected actual local UiPath configuration'
        before = call('/api/bookings')
        date = dt.date.fromisoformat(boot['date_min']) + dt.timedelta(days=1)
        if date.weekday() == 6:
            date += dt.timedelta(days=1)
        profile = {'concern': 'Kulit kering', 'skin_type': 'dry', 'budget': 200000,
                   'allergies': [], 'owned_categories': ['cleanser'], 'needs_review': False}
        recommendation = call('/api/recommend', profile)
        allowed_products = {product['id'] for product in recommendation['products']}
        checks = []
        scenarios = ('products', 'slots') if args.scenario == 'both' else (args.scenario,)
        for scenario in scenarios:
            message = ('Rekomendasikan produk opsional untuk kulit kering. Anggaran Rp200.000, '
                       'sudah punya cleanser. Sebutkan harga dan jelaskan jika total kandidat melebihi anggaran.')
            if scenario == 'slots':
                message = f'Apa slot konsultasi tersedia pada {date.isoformat()}? Tampilkan beberapa pilihan tanpa membuat reservasi.'
            result = call('/api/chat', {'message': message, 'profile': profile})
            receipt = result.get('integration', {})
            assert result['mode'] == 'uipath_ai' and receipt.get('backend') == 'uipath'
            assert receipt.get('status') == 'Completed' and receipt.get('instance_id')
            assert any(item['tool'] == 'uipath_flow' for item in result['trace'])
            assert result['reply'].strip() and not result['review_required']
            assert set(result['suggested_product_ids']) <= allowed_products
            if scenario == 'products':
                assert result['suggested_product_ids'], 'Product response must select an eligible candidate'
                assert '215.000' in result['reply'] and '200.000' in result['reply'], 'Trusted budget summary missing'
            else:
                slots = call('/api/slots?date=' + date.isoformat())['slots']
                allowed_slots = {slot['id'] for slot in slots if slot['available']}
                assert result['suggested_slot_ids'] and set(result['suggested_slot_ids']) <= allowed_slots
            assert call('/api/bookings') == before, 'Chat must not change reservations'
            checks.append({'scenario': scenario, 'result': 'PASS', 'receipt': receipt,
                           'selected_product_ids': result['suggested_product_ids'],
                           'selected_slot_ids': result['suggested_slot_ids'],
                           'booking_unchanged': True, 'reply_characters': len(result['reply'])})
        report = {'verified_at': dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).isoformat(),
                  'result': 'PASS', 'source': 'authenticated local HTTP, real UiPath debug runner',
                  'checks': checks, 'limits': ['Demo data only', 'No payment or booking was created',
                                             'Tool execution detail is inspected separately in UiPath']}
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
        print(json.dumps(report, indent=2, ensure_ascii=False))
    finally:
        call('/api/auth/logout', {})


if __name__ == '__main__':
    main()
