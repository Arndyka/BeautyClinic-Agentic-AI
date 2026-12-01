"""Create local secrets once and optional npm-specific workflow copies."""
import argparse
import json
import secrets
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--runtime',choices=['docker','npm'],default='docker')
args=parser.parse_args()
env=ROOT/'.env'
if env.exists():
    print('.env sudah ada dan dipertahankan. Sesuaikan URL sendiri bila mengganti runtime.')
else:
    host='127.0.0.1' if args.runtime=='npm' else 'n8n'
    content=(
        '# Local secrets. Never commit or distribute this file.\n'
        'AGENT_BACKEND=n8n\nN8N_WORKFLOW_MODE=simulation\n'
        f'N8N_WEBHOOK_URL=http://{host}:5678/webhook/beautyclinic-simulation\n'
        f'N8N_BRIDGE_SECRET={secrets.token_urlsafe(40)}\n'
        f'N8N_ENCRYPTION_KEY={secrets.token_hex(32)}\n'
        f'ADMIN_KEY={secrets.token_urlsafe(24)}\n'
        'APP_USER_PASSWORD=admin123\nAPP_ADMIN_PASSWORD=admin123\n'
        'APP_HOST=127.0.0.1\nAPP_ALLOWED_HOSTS=clinic:8765\n'
        'APP_ALLOWED_ORIGINS=http://127.0.0.1:8765,http://localhost:8765\n'
        'COOKIE_SECURE=false\nAI_BASE_URL=https://api.openai.com/v1\nAI_API_KEY=\nAI_MODEL=\n'
    )
    with env.open('x',encoding='utf-8') as stream:
        stream.write(content)
    print('.env dibuat dengan secret baru. Login aplikasi memakai akun beauty.user atau beauty.admin; lihat docs/user-access.md.')
if args.runtime=='npm':
    runtime=ROOT/'.runtime'/'workflows'
    runtime.mkdir(parents=True,exist_ok=True)
    for name in ('workflow-simulation.json','workflow-ai.json'):
        data=json.loads((ROOT/'n8n'/name).read_text(encoding='utf-8'))
        for node in data['nodes']:
            p=node.get('parameters',{})
            if p.get('url')=='http://clinic:8765/internal/tools':
                p['url']='http://127.0.0.1:8765/internal/tools'
        (runtime/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Salinan workflow npm dibuat di .runtime/workflows. Secret tidak disertakan.')
print('Workflow simulasi tidak memakai API model. Aktifkan workflow n8n sebelum mencoba chat.')
