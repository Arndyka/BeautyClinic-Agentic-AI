"""Generate fresh fictitious Run Debug input; never calls UiPath or an LLM."""
from pathlib import Path
import argparse
import datetime as dt
import json
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scenario', choices=('products', 'slots'), default='products')
    parser.add_argument('--output-dir', type=Path, default=ROOT / '.runtime/uipath/demo-input')
    args = parser.parse_args()
    day = server.now().date() + dt.timedelta(days=1)
    if day.weekday() == 6:
        day += dt.timedelta(days=1)
    message = ('Produk apa yang sesuai untuk kulit kering dengan anggaran Rp200.000? '
               'Saya sudah memiliki cleanser. Jelaskan pilihan opsional dan totalnya.')
    if args.scenario == 'slots':
        message = f'Slot konsultasi apa yang tersedia pada {day.isoformat()}? Jangan buat reservasi.'
    else:
        message += f' Tanggal konsultasi yang saya pertimbangkan {day.isoformat()}.'
    with tempfile.TemporaryDirectory(prefix='beautyclinic-demo-') as temporary:
        store = server.ClinicStore(Path(temporary) / 'demo.sqlite3')
        owner = store.new_session()
        profile = store.normalize_profile({'concern': 'Kulit kering', 'skin_type': 'dry',
                                           'budget': 200000, 'owned_categories': ['cleanser']})
        request = store.uipath_snapshot(owner, message, profile)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    wrapped = args.output_dir / f'{args.scenario}-inputs.json'
    value = args.output_dir / f'{args.scenario}-request.json'
    wrapped.write_text(json.dumps({'request': request}, ensure_ascii=False, indent=2), encoding='utf-8')
    value.write_text(json.dumps(request, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'CLI --inputs @{wrapped.resolve()}')
    print(f'UI: salin isi {value.resolve()} ke input Object bernama request.')
    print(f'Berlaku sampai {request["expires_at"]}; buat ulang jika melewati 180 detik.')
    print('Hanya data demo. Tidak ada model, eksekusi cloud, atau reservasi yang dijalankan.')


if __name__ == '__main__':
    main()
