#!/usr/bin/env bash
set -euo pipefail
umask 077
exec python3 - "$@" <<'PY'
import json, os, sys, pathlib, urllib.request, urllib.parse, urllib.error, getpass, datetime, tempfile, zipfile, re
root=pathlib.Path(os.environ.get('MODEL_CATALOG_DIR',str(pathlib.Path.home()/'ai-model-catalog'/'discovery')))
root.mkdir(parents=True,exist_ok=True)
registry=root/'providers.json'
def save(p,d):
    with tempfile.NamedTemporaryFile(mode='w',dir=p.parent,delete=False,encoding='utf-8') as f:
        json.dump(d,f,ensure_ascii=False,indent=2); name=f.name
    os.replace(name,p)
def entry(id,base,path='/models',adapter='openai',auth='bearer'):
    return dict(id=id,base_url=base,path=path,adapter=adapter,auth=auth)
defaults=[entry('openai','https://api.openai.com/v1'),entry('openrouter','https://openrouter.ai/api/v1',auth='optional'),entry('requesty','https://router.requesty.ai/v1'),entry('requesty-eu','https://router.eu.requesty.ai/v1'),entry('gemini','https://generativelanguage.googleapis.com/v1beta',adapter='gemini',auth='google'),entry('ollama-cloud','https://ollama.com','/api/tags','ollama'),entry('ollama-local','http://127.0.0.1:11434','/api/tags','ollama','none'),entry('anthropic','https://api.anthropic.com/v1',adapter='anthropic',auth='anthropic'),entry('mistral','https://api.mistral.ai/v1'),entry('groq','https://api.groq.com/openai/v1'),entry('deepseek','https://api.deepseek.com/v1'),entry('xai','https://api.x.ai/v1'),entry('cerebras','https://api.cerebras.ai/v1'),entry('together','https://api.together.xyz/v1'),entry('fireworks','https://api.fireworks.ai/inference/v1'),entry('nvidia','https://integrate.api.nvidia.com/v1'),entry('lm-studio','http://127.0.0.1:1234/v1',auth='optional'),entry('vllm','http://127.0.0.1:8000/v1',auth='optional'),entry('litellm','http://127.0.0.1:4000/v1',auth='optional'),entry('llama-cpp','http://127.0.0.1:8080/v1',auth='optional')]
for name,region,ws in [('beijing','cn-beijing','ws-gvnk3ghsa18nkr18'),('frankfurt','eu-central-1','ws-sebyo8d7xi4qbf5l'),('virginia','us-east-1','ws-1koq7vg18btzcgyk'),('singapore','ap-southeast-1','ws-yjxmh4v5krqm6zxi'),('hongkong','cn-hongkong','ws-wnq6iia2neqg0hie'),('tokyo','ap-northeast-1','ws-p40vvwki5qogthqc')]:
    e=entry('alibaba-'+name,f'https://{ws}.{region}.maas.aliyuncs.com/api/v1',adapter='alibaba'); e.update(region=region,inference_base_url=e['base_url'].replace('/api/v1','/compatible-mode/v1')); defaults.append(e)
if not registry.exists(): save(registry,defaults)
providers=json.loads(registry.read_text())
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**kw): return None
opener=urllib.request.build_opener(NoRedirect())
def ask(s):
    with open('/dev/tty','r') as tty:
        print(s,end='',flush=True); return tty.readline().strip()
def fetch(e):
    id=e['id']; base=e['base_url'].rstrip('/'); path=e['path']; adapter=e['adapter']; auth=e['auth']; u=urllib.parse.urlsplit(base)
    if not re.fullmatch(r'[a-zA-Z0-9_-]+',id) or u.username or u.password or u.query or u.fragment or not path.startswith('/') or path.startswith('//') or '?' in path or '#' in path: raise ValueError('Ungültige Konfiguration')
    if u.scheme!='https' and not (u.scheme=='http' and u.hostname in ('localhost','127.0.0.1','::1')): raise ValueError('HTTPS erforderlich (außer Loopback)')
    print('\n'+id+' | '+base+path)
    if ask('Abfragen? [j/N]: ').lower()!='j': return 'ÜBERSPRUNGEN'
    headers={'Accept':'application/json'}
    if auth!='none':
        key=getpass.getpass('API-Key (leer nur bei optional): ')
        if not key and auth!='optional': return 'ÜBERSPRUNGEN'
        if key:
            if auth=='google': headers['x-goog-api-key']=key
            elif auth=='anthropic': headers.update({'x-api-key':key,'anthropic-version':'2023-06-01'})
            else: headers['Authorization']='Bearer '+key
    if adapter=='anthropic': headers['anthropic-version']='2023-06-01'
    rows=[]; pages=[]; seen=set(); token=None
    for page in range(1,1001):
        q={}
        if adapter=='alibaba': q={'language':'en-US','page_no':page,'page_size':20}
        if adapter=='gemini': q={'pageSize':1000,**({'pageToken':token} if token else {})}
        if adapter=='anthropic': q={'limit':100,**({'after_id':token} if token else {})}
        url=base+path+('?' + urllib.parse.urlencode(q) if q else '')
        with opener.open(urllib.request.Request(url,headers=headers,method='GET'),timeout=60) as r: d=json.load(r)
        batch=d['output']['models'] if adapter=='alibaba' else d['models'] if adapter in ('gemini','ollama') else d['data']
        if not isinstance(batch,list): raise ValueError('Keine Modellliste')
        ids=[m.get('id') or m.get('model') or m.get('name') for m in batch]
        if any(not isinstance(i,str) or not i for i in ids) or len(set(ids))!=len(ids) or seen.intersection(ids): raise ValueError('Fehlende oder doppelte Modell-ID')
        seen.update(ids); pages.append(d); rows.extend(dict(id=i,metadata=m) for i,m in zip(ids,batch)); print(f'Seite {page}: {len(batch)} Modelle')
        if adapter=='alibaba':
            if len(batch)<20: break
        elif adapter=='gemini':
            token=d.get('nextPageToken');
            if not token: break
        elif adapter=='anthropic':
            if not d.get('has_more'): break
            token=d.get('last_id');
            if not token: raise ValueError('Pagination unvollständig')
        else:
            if d.get('has_more') or d.get('next') or d.get('nextPageToken'): raise ValueError('Nicht unterstützte Pagination')
            break
    else: raise ValueError('Seitenlimit erreicht')
    save(root/(id+'.catalog.json'),dict(provider=e,fetched_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),model_count=len(rows),inference_tested=False,free_access_verified=False,data=rows,raw_pages=pages)); return f'OK ({len(rows)})'
def run(es):
    results={}
    for e in es:
        try: results[e['id']]=fetch(e)
        except urllib.error.HTTPError as ex: results[e['id']]=f'HTTP {ex.code}'
        except Exception as ex: results[e['id']]='FEHLER: '+type(ex).__name__
    print('\nGESAMTERGEBNIS'); [print(k,v) for k,v in results.items()]; save(root/'last_run.json',results)
def export():
    files=sorted(root.glob('*.catalog.json')); data=[]
    for p in files:
        d=json.loads(p.read_text()); data.extend(dict(provider=d['provider'],fetched_at=d['fetched_at'],free_access_verified=False,inference_tested=False,**m) for m in d['data'])
    save(root/'unified_discovery.json',dict(model_count=len(data),data=data)); target=root/('model-catalog-export-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.zip')
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
        for p in files+[registry,root/'unified_discovery.json',root/'last_run.json']:
            if p.exists(): z.write(p,p.name)
    print(target, '| Angebote:',len(data))
while True:
    print('\n=== UNIVERSAL MODEL CATALOG ===')
    for i,e in enumerate(providers,1): print(f'{i:2}) {e["id"]}')
    print('A) Alle Anbieter  B) Alibaba  L) Lokale Server  N) Neuer Anbieter  E) Export  0) Ende')
    c=ask('Auswahl: ').lower()
    if c=='0': break
    if c=='a': run(providers)
    elif c=='b': run([e for e in providers if e['id'].startswith('alibaba-')])
    elif c=='l': run([e for e in providers if e['base_url'].startswith('http://127.0.0.1')])
    elif c=='e': export()
    elif c=='n':
        id=ask('Eindeutiger Anbietername: ')
        if not re.fullmatch(r'[a-zA-Z0-9_-]+',id) or any(e['id']==id for e in providers): print('Ungültig oder vorhanden'); continue
        base=ask('API Base URL (ohne Schlüssel): '); path=ask('Modelllistenpfad [/models]: ') or '/models'; adapter=ask('Adapter openai/gemini/alibaba/ollama/anthropic [openai]: ') or 'openai'; auth=ask('Auth bearer/optional/none/google/anthropic [bearer]: ') or 'bearer'
        if adapter not in ('openai','gemini','alibaba','ollama','anthropic') or auth not in ('bearer','optional','none','google','anthropic'): print('Ungültig'); continue
        u=urllib.parse.urlsplit(base)
        if u.username or u.password or u.query or u.fragment or not u.hostname or not path.startswith('/') or '?' in path or '#' in path: print('Ungültige URL'); continue
        providers.append(entry(id,base,path,adapter,auth)); save(registry,providers)
    elif c.isdigit() and 1<=int(c)<=len(providers): run([providers[int(c)-1]])
    else: print('Ungültige Auswahl')
PY
