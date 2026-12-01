"""Local n8n simulation smoke with demo login. No provider keys or booking writes."""
import argparse
import datetime as dt
import http.cookiejar
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

parser=argparse.ArgumentParser()
parser.add_argument('--base',default='http://127.0.0.1:8765')
parser.add_argument('--runtime',choices=('docker','npm'),default='npm')
parser.add_argument('--n8n-version',help='Exact version verified with the running n8n CLI (required for Docker).')
parser.add_argument('--package',default=str(Path.home()/'.cache'/'beautyclinic-n8n'/'node_modules'/'n8n'/'package.json'))
parser.add_argument('--out',default=str(Path(__file__).resolve().parents[1]/'.runtime'/'n8n-smoke-result.json'))
args=parser.parse_args()
parsed=urllib.parse.urlsplit(args.base)
try: port=parsed.port
except ValueError: parser.error('Invalid loopback port.')
if (parsed.scheme!='http' or parsed.hostname not in ('127.0.0.1','localhost') or not port
        or parsed.username or parsed.password or parsed.query or parsed.fragment
        or parsed.path not in ('','/')):
    parser.error('Smoke is restricted to a loopback HTTP origin with an explicit port.')
args.base=args.base.rstrip('/')
package=Path(args.package)
if args.n8n_version:
    n8n_version=args.n8n_version.strip()
    version_source='explicit_cli_verification'
elif args.runtime=='npm' and package.exists():
    n8n_version=json.loads(package.read_text(encoding='utf-8'))['version']
    version_source='installed_package_json'
else:
    parser.error('Cannot verify n8n version. Supply --n8n-version from the running n8n CLI, or an existing npm --package.')
checks=[]

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

class Client:
    def __init__(self):
        self.opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect(),urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    def call(self,path,body=None):
        request=urllib.request.Request(args.base+path,
          data=json.dumps(body).encode() if body is not None else None,
          headers={'Origin':args.base,'Content-Type':'application/json'})
        start=time.monotonic()
        with self.opener.open(request,timeout=90) as response:
            payload=json.loads(response.read())
            return payload,dict(response.headers),(time.monotonic()-start)

def check(name,condition,**facts):
    checks.append(dict(name=name,passed=bool(condition),**facts))
    if not condition:
        raise AssertionError(name)

report={'local_runtime_only':True,'external_ai_called':False,'checks':checks,
        'runtime':args.runtime,'n8n_version':n8n_version,'version_source':version_source,
        'timestamp_wib':dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).isoformat()}
report['installed_n8n_version']=n8n_version
try:
    client=Client()
    health,headers,_=client.call('/health')
    check('health_without_session_cookie','Set-Cookie' not in headers and health.get('status')=='ok')
    login={'username':'beauty.user','password':os.getenv('BEAUTYCLINIC_TEST_PASSWORD','admin123')}
    auth,_,_=client.call('/api/auth/login',login)
    check('authenticated_demo_user',auth.get('authenticated') is True and auth.get('user',{}).get('role')=='user')
    bootstrap,_,_=client.call('/api/bootstrap')
    check('configured_n8n_simulation',bootstrap.get('mode')=='n8n_simulation',mode=bootstrap.get('mode'))
    profile={'concern':'kulit kering','skin_type':'dry','budget':200000,'allergies':[],
             'owned_categories':[],'needs_review':False}
    client.call('/api/recommend',profile)
    recommendations,_,seconds=client.call('/api/chat',{'message':'Rekomendasikan produk untuk kulit kering','profile':profile})
    names=[t.get('tool') for t in recommendations.get('trace',[])]
    check('actual_n8n_product_roundtrip',recommendations.get('mode')=='n8n_simulation' and 'n8n_workflow' in names and 'recommend_products' in names,
          tools=names,seconds=round(seconds,3),reply_excerpt=recommendations.get('reply','')[:200])
    day=dt.date.fromisoformat(bootstrap['today'])+dt.timedelta(days=1)
    if day.weekday()==6: day+=dt.timedelta(days=1)
    slots,_,seconds=client.call('/api/chat',{'message':'Cari jadwal konsultasi '+day.isoformat(),'profile':profile})
    names=[t.get('tool') for t in slots.get('trace',[])]
    check('actual_n8n_slot_roundtrip',slots.get('mode')=='n8n_simulation' and 'n8n_workflow' in names and 'get_available_slots' in names,
          tools=names,seconds=round(seconds,3),reply_excerpt=slots.get('reply','')[:200])
    refused,_,_=client.call('/api/chat',{'message':'Saya tidak mau produk','profile':profile})
    names=[t.get('tool') for t in refused.get('trace',[])]
    check('refusal_before_n8n',refused.get('products_opted_out') is True and 'n8n_workflow' not in names,tools=names)
    followup,_,_=client.call('/api/chat',{'message':'Kulit saya terasa kering','profile':profile})
    names=[t.get('tool') for t in followup.get('trace',[])]
    check('refusal_persists',followup.get('products_opted_out') is True and 'recommend_products' not in names,tools=names)
    clinical=Client();clinical.call('/api/auth/login',login);clinical.call('/api/bootstrap')
    urgent,_,_=clinical.call('/api/chat',{'message':'Bibir bengkak dan sulit bernapas','profile':{}})
    names=[t.get('tool') for t in urgent.get('trace',[])]
    check('clinical_gate_before_n8n',urgent.get('review_required') is True and 'clinical_boundary' in names and 'n8n_workflow' not in names,tools=names)
    report['passed']=True
except Exception as exc:
    report['passed']=False
    report['error']=str(exc)
    if isinstance(exc,urllib.error.HTTPError):
        try:
            report['backend_error']=json.loads(exc.read(10000)).get('error','Unspecified API error')
        finally:
            exc.close()
finally:
    for active in (locals().get('client'),locals().get('clinical')):
        if active is not None:
            try: active.call('/api/auth/logout',{})
            except Exception:
                report['passed']=False
                report['logout_cleanup_failed']=True
    Path(args.out).parent.mkdir(parents=True,exist_ok=True)
    Path(args.out).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,ensure_ascii=True,indent=2))
raise SystemExit(0 if report['passed'] else 1)
