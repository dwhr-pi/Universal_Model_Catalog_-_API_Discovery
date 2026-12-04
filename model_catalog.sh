#!/usr/bin/env bash
set -euo pipefail
umask 077
if [[ ${1:-} == --update || ${1:-} == --export-qwen-desktop || ${1:-} == --catalog ]]; then
    command="$1"
    shift
    script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
    if [[ $command == --export-qwen-desktop ]]; then
        exec python3 "$script_dir/export_qwen_desktop.py" "$@"
    fi
    if [[ $command == --catalog ]]; then
        exec python3 "$script_dir/provider_catalog.py" "$@"
    fi
    if (( $# )); then
        printf 'Aufruf: bash model_catalog.sh --update\n' >&2
        exit 2
    fi
    cd -- "$script_dir"
    if ! git_root="$(git rev-parse --show-toplevel 2>/dev/null)" || [[ ! $git_root -ef . ]]; then
        printf 'Update benötigt einen Git-Checkout mit model_catalog.sh im Hauptverzeichnis.\n' >&2
        exit 1
    fi
    if ! git rev-parse --symbolic-full-name '@{upstream}' >/dev/null 2>&1; then
        printf 'Für den aktuellen Branch ist kein Git-Upstream eingerichtet. Prüfe git branch -vv.\n' >&2
        exit 1
    fi
    tracked_changes="$(git -c core.fileMode=false status --porcelain --untracked-files=no)"
    if [[ -n $tracked_changes ]]; then
        printf 'Update abgebrochen: Es gibt lokale Änderungen an versionierten Dateien. Prüfe git status.\n' >&2
        exit 1
    fi
    before="$(git rev-parse --short HEAD)"
    git fetch
    if ! git merge-base --is-ancestor HEAD '@{upstream}'; then
        printf 'Update abgebrochen: Der Git-Upstream enthält den lokalen Stand nicht. Prüfe git status -sb.\n' >&2
        exit 1
    fi
    git -c core.fileMode=false merge --ff-only --no-overwrite-ignore '@{upstream}'
    printf 'Katalogstand: %s → %s\n' "$before" "$(git rev-parse --short HEAD)"
    exit 0
fi
exec python3 - "${BASH_SOURCE[0]}" "$@" <<'PY'
import json, os, sys, csv, shlex, io, pathlib, urllib.request, urllib.parse, urllib.error, getpass, datetime, tempfile, zipfile, re, subprocess
sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve().parent))
import provider_catalog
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
defaults.append(entry('jan','http://127.0.0.1:1337/v1',auth='optional'))
# V1.1: Anbieter-Websites und Key-Portale (keine Zugangsdaten).
link_metadata = {'openai': {'website_url': 'https://openai.com',
            'api_key_url': 'https://platform.openai.com/api-keys',
            'api_key_note': 'API Keys im Konto verwalten'},
 'openrouter': {'website_url': 'https://openrouter.ai',
                'api_key_url': 'https://openrouter.ai/keys',
                'api_key_note': 'API Keys im Konto verwalten'},
 'requesty': {'website_url': 'https://www.requesty.ai',
              'api_key_url': 'https://app.requesty.ai/api-keys',
              'api_key_note': 'API Keys im Konto verwalten'},
 'requesty-eu': {'website_url': 'https://www.requesty.ai',
                 'api_key_url': 'https://app.requesty.ai/api-keys',
                 'api_key_note': 'API Keys im Konto verwalten'},
 'gemini': {'website_url': 'https://ai.google.dev',
            'api_key_url': 'https://aistudio.google.com/apikey',
            'api_key_note': 'API Keys im Konto verwalten'},
 'ollama-cloud': {'website_url': 'https://ollama.com',
                  'api_key_url': 'https://ollama.com/settings/keys',
                  'api_key_note': 'API Keys im Konto verwalten'},
 'ollama-local': {'website_url': 'https://ollama.com',
                  'api_key_url': None,
                  'api_key_note': 'Kein API-Key erforderlich'},
 'anthropic': {'website_url': 'https://www.anthropic.com',
               'api_key_url': 'https://console.anthropic.com/settings/keys',
               'api_key_note': 'API Keys im Konto verwalten'},
 'mistral': {'website_url': 'https://mistral.ai',
             'api_key_url': 'https://console.mistral.ai/api-keys',
             'api_key_note': 'API Keys im Konto verwalten'},
 'groq': {'website_url': 'https://groq.com',
          'api_key_url': 'https://console.groq.com/keys',
          'api_key_note': 'API Keys im Konto verwalten'},
 'deepseek': {'website_url': 'https://www.deepseek.com',
              'api_key_url': 'https://platform.deepseek.com/api_keys',
              'api_key_note': 'API Keys im Konto verwalten'},
 'xai': {'website_url': 'https://x.ai',
         'api_key_url': 'https://console.x.ai',
         'api_key_note': 'Konsole: Team → API Keys'},
 'cerebras': {'website_url': 'https://www.cerebras.ai',
              'api_key_url': 'https://cloud.cerebras.ai/platform',
              'api_key_note': 'Plattform: API Keys'},
 'together': {'website_url': 'https://www.together.ai',
              'api_key_url': 'https://api.together.ai/settings/api-keys',
              'api_key_note': 'API Keys im Konto verwalten'},
 'fireworks': {'website_url': 'https://fireworks.ai',
               'api_key_url': 'https://fireworks.ai/account/api-keys',
               'api_key_note': 'API Keys im Konto verwalten'},
 'nvidia': {'website_url': 'https://build.nvidia.com',
            'api_key_url': 'https://build.nvidia.com',
            'api_key_note': 'Modell wählen → Get API Key'},
 'lm-studio': {'website_url': 'https://lmstudio.ai',
               'api_key_url': None,
               'api_key_note': 'Schlüssel lokal bzw. durch Administrator '
                               'konfigurieren; kein zentrales Key-Portal'},
 'vllm': {'website_url': 'https://github.com/vllm-project/vllm',
          'api_key_url': None,
          'api_key_note': 'Schlüssel lokal bzw. durch Administrator '
                          'konfigurieren; kein zentrales Key-Portal'},
 'litellm': {'website_url': 'https://github.com/BerriAI/litellm',
             'api_key_url': None,
             'api_key_note': 'Schlüssel lokal bzw. durch Administrator '
                             'konfigurieren; kein zentrales Key-Portal'},
 'jan': {'website_url': 'https://jan.ai/', 'api_key_url': None, 'api_key_note': 'Jan: Local API Server in den Einstellungen starten; dort API-Key und Port prüfen.'},
 'llama-cpp': {'website_url': 'https://github.com/ggml-org/llama.cpp',
               'api_key_url': None,
               'api_key_note': 'Schlüssel lokal bzw. durch Administrator '
                               'konfigurieren; kein zentrales Key-Portal'},
 'alibaba-beijing': {'website_url': 'https://www.alibabacloud.com/product/modelstudio',
                     'api_key_url': 'https://modelstudio.console.alibabacloud.com/cn-beijing/model/settings/api-key',
                     'api_key_note': 'Passenden Workspace und Region wählen'},
 'alibaba-frankfurt': {'website_url': 'https://www.alibabacloud.com/product/modelstudio',
                       'api_key_url': 'https://modelstudio.console.alibabacloud.com/eu-central-1/model/settings/api-key',
                       'api_key_note': 'Passenden Workspace und Region wählen'},
 'alibaba-virginia': {'website_url': 'https://www.alibabacloud.com/product/modelstudio',
                      'api_key_url': 'https://modelstudio.console.alibabacloud.com/us-east-1/model/settings/api-key',
                      'api_key_note': 'Passenden Workspace und Region wählen'},
 'alibaba-singapore': {'website_url': 'https://www.alibabacloud.com/product/modelstudio',
                       'api_key_url': 'https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/settings/api-key',
                       'api_key_note': 'Passenden Workspace und Region wählen'},
 'alibaba-hongkong': {'website_url': 'https://www.alibabacloud.com/product/modelstudio',
                      'api_key_url': 'https://modelstudio.console.alibabacloud.com/cn-hongkong/model/settings/api-key',
                      'api_key_note': 'Passenden Workspace und Region wählen'},
 'alibaba-tokyo': {'website_url': 'https://www.alibabacloud.com/product/modelstudio',
                   'api_key_url': 'https://modelstudio.console.alibabacloud.com/ap-northeast-1/model/settings/api-key',
                   'api_key_note': 'Passenden Workspace und Region wählen'}}
for e in defaults:
    e.update(link_metadata[e['id']])

free_candidates=[('modelscope', 'https://api-inference.modelscope.cn/v1', 'https://modelscope.cn', 'https://modelscope.cn/my/myaccesstoken'), ('siliconflow', 'https://api.siliconflow.com/v1', 'https://siliconflow.com', 'https://cloud.siliconflow.com/account/ak'), ('zai', 'https://api.z.ai/api/paas/v4', 'https://z.ai', 'https://z.ai/manage-apikey/apikey-list'), ('sambanova', 'https://api.sambanova.ai/v1', 'https://sambanova.ai', 'https://cloud.sambanova.ai/apis'), ('llm7', 'https://api.llm7.io/v1', 'https://llm7.io', 'https://llm7.io'), ('ovh-anonymous', 'https://oai.endpoints.kepler.ai.cloud.ovh.net/v1', 'https://www.ovhcloud.com', 'https://www.ovhcloud.com/en/public-cloud/ai-endpoints/'), ('opencode-zen', 'https://opencode.ai/zen/v1', 'https://opencode.ai/zen', 'https://opencode.ai/zen'), ('kilo', 'https://api.kilo.ai/api/gateway', 'https://kilo.ai', 'https://app.kilo.ai'), ('axforge', 'https://api.axforge.ai/v1', 'https://axforge.ai', 'https://axforge.ai'), ('runcrate', 'https://api.runcrate.ai/v1', 'https://runcrate.ai', 'https://runcrate.ai'), ('huggingface', 'https://router.huggingface.co/v1', 'https://huggingface.co', 'https://huggingface.co/settings/tokens')]
for pid,base,site,portal in free_candidates:
    defaults.append(entry(pid,base,auth="none" if pid=="ovh-anonymous" else "optional" if pid in ("llm7","kilo") else "bearer"))
    link_metadata[pid]=dict(website_url=site,api_key_url=portal,api_key_note="Discovery-Kandidat: Portal und Tarif vor Nutzung prüfen.", discovery_source="community", free_access_verified=False)

defaults.extend(provider_catalog.api_entries())
if not registry.exists(): save(registry,defaults)
providers=json.loads(registry.read_text())
changed=False
for d in defaults:
    if not any(e['id']==d['id'] for e in providers):
        providers.append(d); changed=True
for e in providers:
    for k,v in link_metadata.get(e['id'],{}).items():
        if k not in e:
            e[k]=v; changed=True
if changed:
    save(registry,providers)
def show_links(e):
    print('Website: '+(e.get('website_url') or 'Nicht hinterlegt'))
    print('API-Key-Portal: '+(e.get('api_key_url') or 'Kein Portal hinterlegt'))
    if e.get('api_key_note'): print('Hinweis: '+e['api_key_note'])
    print('API Base URL: '+e['base_url'])
    if e.get('inference_base_url'): print('Inference Base URL: '+e['inference_base_url'])
def public_link(prompt):
    v=ask(prompt)
    if not v: return None
    u=urllib.parse.urlsplit(v)
    if u.scheme!='https' or not u.hostname or u.username or u.password or u.query or any(ord(c)<32 for c in v):
        raise ValueError('Nur öffentliche HTTPS-Links ohne Zugangsdaten oder Query-Parameter')
    return v
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**kw): return None
opener=urllib.request.build_opener(NoRedirect())
def ask(s):
    with open('/dev/tty','r') as tty:
        print(s,end='',flush=True); return tty.readline().strip()
def fetch(e):
    id=e['id']; base=e['base_url'].rstrip('/'); path=e['path']; adapter=e['adapter']; auth=e['auth']; u=urllib.parse.urlsplit(base)
    official = provider_catalog.official_entry(e)
    if not re.fullmatch(r'[a-zA-Z0-9_-]+',id) or u.username or u.password or u.query or u.fragment or not path.startswith('/') or path.startswith('//') or '?' in path or '#' in path: raise ValueError('Ungültige Konfiguration')
    if u.scheme!='https' and not (u.scheme=='http' and u.hostname in ('localhost','127.0.0.1','::1')): raise ValueError('HTTPS erforderlich (außer Loopback)')
    print('\n'+id+' | '+base+path)
    show_links(e)
    if ask('Abfragen? [j/N]: ').lower()!='j': return 'ÜBERSPRUNGEN'
    headers={'Accept':'application/json'}
    folder = ''
    if official and auth != 'none':
        settings = dict(official)
        if auth == 'yandex':
            folder = os.environ.get(official['folder_env'], '')
            if not folder:
                raise ValueError('YANDEX_FOLDER_ID fehlt.')
            if os.environ.get(official['iam_env']) and ask('IAM-Token statt API-Key verwenden? [j/N]: ').lower() == 'j':
                settings.update(key_env=official['iam_env'], credential_type='iam')
        key = credential(settings)
        if not key:
            return 'ÜBERSPRUNGEN'
        headers.update(provider_catalog.credential_headers(settings, key, folder))
    elif auth!='none':
        key=credential(e)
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
        if adapter=='hf-baidu': q={'author':'baidu'}
        request_data = None
        if official and adapter == 'qianfan-tokenplan':
            q = {'Action': 'DescribeSupportModels'}
            headers['Content-Type'] = 'application/json'
            request_data = b'{}'
        url=base+path+('?' + urllib.parse.urlencode(q) if q else '')
        if adapter == 'hf-baidu' and token:
            url = token
        with opener.open(urllib.request.Request(url,headers=headers,data=request_data),timeout=60) as r:
            body = r.read(8 * 1024 * 1024 + 1)
            if len(body) > 8 * 1024 * 1024:
                raise ValueError('Modelllistenantwort zu groß')
            d = json.loads(body)
            if adapter == 'hf-baidu':
                d, token = provider_catalog.hf_baidu_page(d, ','.join(r.headers.get_all('Link', [])))
        batch=(d if adapter=='hf-baidu' else
               provider_catalog.tokenplan_rows(d) if adapter=='qianfan-tokenplan' else
               d['output']['models'] if adapter=='alibaba' else d['models'] if adapter in ('gemini','ollama') else d['data'])
        if not isinstance(batch,list): raise ValueError('Keine Modellliste')
        ids=[m.get('id') or m.get('model') or m.get('name') for m in batch]
        if any(not isinstance(i,str) or not i for i in ids) or len(set(ids))!=len(ids) or seen.intersection(ids): raise ValueError('Fehlende oder doppelte Modell-ID')
        seen.update(ids)
        if id not in ('baidu-qianfan-cn', 'baidu-qianfan-international', 'yandex-ai-studio', 'baidu-huggingface'):
            pages.append(d)
        rows.extend(dict(id=i,metadata=m) for i,m in zip(ids,batch)); print(f'Seite {page}: {len(batch)} Modelle')
        if adapter=='alibaba':
            if len(batch)<20: break
        elif adapter=='gemini':
            token=d.get('nextPageToken');
            if not token: break
        elif adapter=='anthropic':
            if not d.get('has_more'): break
            token=d.get('last_id');
            if not token: raise ValueError('Pagination unvollständig')
        elif adapter=='hf-baidu':
            if not token: break
        else:
            if d.get('has_more') or d.get('next') or d.get('nextPageToken'): raise ValueError('Nicht unterstützte Pagination')
            break
    else: raise ValueError('Seitenlimit erreicht')
    if id == 'yandex-ai-studio':
        rows, pages = provider_catalog.yandex_public_rows(rows, folder), []
    elif id == 'baidu-qianfan-cn':
        rows, pages = provider_catalog.qianfan_public_rows(rows), []
    elif id == 'baidu-qianfan-international':
        pages = []
    save(root/(id+'.catalog.json'),dict(provider=official or e,fetched_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),model_count=len(rows),inference_tested=False,free_access_verified=False,data=rows,raw_pages=pages)); return f'OK ({len(rows)})'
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
        for p in files+[registry,root/'unified_discovery.json',root/'last_run.json',root/'free-source-index.json']+list(root.glob('source-*.md')):
            if p.exists(): z.write(p,p.name)
    print(target, '| Angebote:',len(data))

# V2: separate credentials and preview-only configuration exports.
keys={}
def envname(e):
    if e.get('key_env') and any(p['id'] == e['id'] for p in provider_catalog.api_entries()):
        return e['key_env']
    return 'UMC_'+e['id'].upper().replace('-','_')+'_'+__import__('hashlib').sha256(e['id'].encode()).hexdigest()[:8].upper()+'_API_KEY'
def credential(e):
    n=envname(e)
    if n in keys: return keys[n]
    k=os.environ.get(n,'')
    if k and ask('Umgebungsschlüssel '+n+' verwenden? [j/N]: ').lower()=='j':
        keys[n]=k; return k
    k=getpass.getpass('API-Key (leer zum Überspringen): ')
    if k: keys[n]=k
    return k
def rows_all():
    result=[]; fresh=set(); mapping={e['id']:e for e in providers}
    for p in sorted(root.glob('*.catalog.json')):
        d=json.loads(p.read_text()); e=d['provider']; fresh.add(e['id'])
        for m in d['data']: result.append((e,m['id'],m['metadata'],{},d['fetched_at']))
    p=root/'legacy-v4.json'
    if p.exists():
        for m in json.loads(p.read_text())['models']:
            id=m['provider'].replace('alibaba-dashscope-','alibaba-')
            if id in mapping and id not in fresh: result.append((mapping[id],m['id'],m.get('source_metadata') or {},m,'V4 snapshot'))
    return result
def import_v4():
    p=pathlib.Path(ask('Pfad zur unified-model-catalog-v4.zip: ')).expanduser()
    with zipfile.ZipFile(p) as z:
        d=json.loads(z.read('unified_model_catalog.json'))
    if d.get('schema_version')!=4 or not isinstance(d.get('models'),list): raise ValueError('Kein V4 Katalog')
    save(root/'legacy-v4.json',d); print('Import:',len(d['models']))
def classify(e,i,m,old):
    p=m.get('pricing') if isinstance(m.get('pricing'),dict) else {}
    a=p.get('prompt',m.get('input_price')); b=p.get('completion',m.get('output_price'))
    try:
        a,b=float(a),float(b); cost='nullpreis-kandidat' if a==b==0 else 'kostenpflichtig' if min(a,b)>=0 and max(a,b)>0 else 'unbekannt'
    except (ValueError,TypeError): cost='unbekannt'
    if old.get('free_text_tokens') is False: cost='kostenpflichtig' if old.get('pricing') else cost
    if old.get('free_text_tokens') is True: cost='nullpreis-kandidat'
    if e['id']=='ollama-local' and not i.endswith('-cloud') and not i.endswith(':cloud') and not m.get('remote_model') and not m.get('remote_host') and (m.get('size') or 0)>0: cost='lokal-kandidat'
    caps=m.get('capabilities') or []; features=m.get('features') or []; arch=m.get('architecture') or {}; params=m.get('supported_parameters') or []
    tools=old.get('tool_calling') is True or m.get('supports_tool_calling') is True or m.get('supports_tools') is True or 'tools' in params or 'tools' in caps or 'function-calling' in features
    thinking=old.get('thinking') is True or m.get('supports_reasoning') is True or m.get('thinking') is True or 'thinking' in caps or 'reasoning' in params
    chat=tools or m.get('api')=='chat' or ('text' in (arch.get('output_modalities') or []) and 'text' in (arch.get('input_modalities') or [])) or 'completion' in caps or ('generateContent' in (m.get('supportedGenerationMethods') or []) and re.match(r'^gemini-',i.removeprefix('models/')) is not None)
    if re.search(r'embed|rerank|moderation|transcri|whisper|realtime|tts|image|video|decision|audio|robotics|lyria|genie',i,re.I): chat=False
    return cost,chat,tools,thinking
def configs():
    order=ask('Sortierung Anbieter [a], Modell [m], Kosten [k]: ').lower()
    rows=[]
    for e,i,m,old,stamp in rows_all():
        cost,chat,tools,thinking=classify(e,i,m,old)
        rows.append((e,i,m,old,stamp,cost,chat,tools,thinking))
    rows.sort(key=lambda r: (r[1].casefold(),r[0]['id']) if order=='m' else (r[5],r[0]['id'],r[1].casefold()) if order=='k' else (r[0]['id'],r[1].casefold()))
    out=root/'configuration-preview'; out.mkdir(mode=0o700,exist_ok=True)
    with (out/'model-index.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(['provider','model','cost','chat_candidate','tools_reported','thinking_reported','source_date']); w.writerows((e['id'],i,c,ch,t,th,st) for e,i,m,o,st,c,ch,t,th in rows)
    scope=ask('Nur lokale Kandidaten [Enter] oder Cloud-VORSCHAU [cloud]: ')
    q={}; oc={}; excluded=[]; seen=set(); required=set()
    for e,i,m,old,stamp,cost,chat,tools,thinking in rows:
        if e['id'] in ('baidu-qianfan-cn', 'baidu-qianfan-international', 'baidu-ernie-local',
                       'baidu-huggingface', 'yandex-ai-studio'):
            excluded.append({'provider':e['id'],'id':i,'reason':'client routing contract unverified'})
            continue
        if not chat or (cost!='lokal-kandidat' and scope!='cloud') or old.get('access_status')=='payment_required':
            excluded.append({'provider':e['id'],'id':i,'reason':'cost/payment or chat not established'}); continue
        adapter=e['adapter']; base=e.get('inference_base_url',e['base_url']); proto='openai'; api='openai-completions'
        if adapter=='gemini': proto='gemini'; api='google-generative-ai'; i=i.removeprefix('models/'); base=base.removesuffix('/v1beta')
        elif adapter=='anthropic': proto='anthropic'; api='anthropic-messages'; base=base.removesuffix('/v1')
        elif adapter=='ollama':
            if e['id']!='ollama-local': continue
            base=base.rstrip('/')+'/v1'
        n=envname(e); required.add(n); identity=(proto,i,base)
        if identity in seen: continue
        seen.add(identity)
        label=f'[{cost}] {e["id"]} | {i}' if order!='m' else f'{i} | {e["id"]} [{cost}]'
        gc={}; ctx=old.get('context_window') or m.get('context_length') or m.get('context_window'); mx=old.get('max_output_tokens') or m.get('max_output_tokens')
        if isinstance(ctx,int) and ctx>0: gc['contextWindowSize']=ctx
        cfg=dict(id=i,name=label,baseUrl=base,envKey=n)
        if gc: cfg['generationConfig']=gc
        q.setdefault(proto,[]).append(cfg)
        # OpenClaw preview requires known context and output limits, avoids invented cost metadata.
        if isinstance(ctx,int) and isinstance(mx,int) and 0<mx<=ctx:
            p=oc.setdefault(e['id'],dict(baseUrl=base,api=api,apiKey='${'+n+'}',models=[])); p['models'].append(dict(id=i,name=label,contextWindow=ctx,maxTokens=mx))
    save(out/'qwen.settings.fragment.json',{'modelProviders':q})
    save(out/'openclaw.fragment.json',{'models':{'mode':'merge','providers':oc}})
    save(out/'excluded.json',excluded)
    save(out/'routing-policy.json',{'paid_usage_allowed':False,'automatic_paid_fallback':False,'unknown_pricing_allowed':False,'enforced':False})
    (out/'required-env.txt').write_text('\n'.join(sorted(required))+'\n')
    print('Vorschau:',out,'Qwen:',sum(map(len,q.values())),'OpenClaw:',sum(len(p['models']) for p in oc.values()))
    print('Keine Live-Konfiguration geändert. Cloud-Vorschau NICHT aktivieren ohne Kostenschutz.')
    if required and ask('Sitzungsschlüssel separat als private Shell-Datei speichern? [j/N]: ').lower()=='j':
        target=root/'private-credentials.sh'
        if target.exists(): print('Datei existiert, wird nicht überschrieben.'); return
        with target.open('x') as f:
            for e in providers:
                n=envname(e)
                if n not in required: continue
                k=keys.get(n) or os.environ.get(n)
                if not k and e['auth']=='none': k='ollama-local'
                if not k: k=credential(e)
                if k: f.write('export '+n+'='+shlex.quote(k)+'\n')
        target.chmod(0o600); print('Private Datei:',target)

def free_sources():
    sources={'freellms':'https://raw.githubusercontent.com/freellms/awesome-freellm-apis/main/README.md','mnfst':'https://raw.githubusercontent.com/mnfst/awesome-free-llm-apis/main/README.md'}
    results=[]
    for name,url in sources.items():
        try:
            with opener.open(urllib.request.Request(url,method='GET'),timeout=45) as r: raw=r.read(4000001)
            if len(raw)>4000000: raise ValueError('Quelle zu groß')
            md=raw.decode('utf-8'); (root/('source-'+name+'.md')).write_text(md,encoding='utf-8')
            urls=sorted(set(re.findall(r'https://[^\s<>\)\]\"`]+',md)))
            results.append(dict(source=name,url=url,fetched_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),urls=urls,verified=False))
            print(name,':',len(urls),'Recherchelinks; keine automatische Freigabe')
        except Exception as ex: print(name,type(ex).__name__)
    if results: save(root/'free-source-index.json',results)
    print('Quellen sind Recherchematerial, keine Modellfreigabe. Menü G fragt registrierte Kandidaten direkt ab.')

def browse_providers():
    page_size = 25
    page = 0
    last_page = (len(providers) - 1) // page_size
    while True:
        print(f'\n=== ANBIETER | Seite {page + 1}/{last_page + 1} ===')
        start = page * page_size
        for i, provider in enumerate(providers[start:start + page_size], start + 1):
            print(f'{i:2}) {provider["id"]}')
        print()
        options = [label for available, label in (
            (page > 0, 'V) Vorherige Seite'),
            (page < last_page, 'W) Nächste Seite'),
            (True, '0) Hauptmenü'),
        ) if available]
        print('  '.join(options))
        choice = ask('Anbieternummer oder Navigation: ').lower()
        if choice in ('', '0'):
            return
        if choice == 'v' and page > 0:
            page -= 1
        elif choice == 'w' and page < last_page:
            page += 1
        elif choice.isdecimal() and len(choice) <= len(str(len(providers))) and 1 <= int(choice) <= len(providers):
            run([providers[int(choice) - 1]])
            ask('Enter für die Anbieterliste … ')
        else:
            print('Ungültige Auswahl')


def update_tool():
    print('\n=== TOOL-UPDATE | Universal Model Catalog ===\n')
    if ask('Programmdateien aus dem eingerichteten Git-Upstream aktualisieren? [j/N]: ').lower() != 'j':
        return False
    launcher = pathlib.Path(sys.argv[1]).resolve()
    try:
        result = subprocess.run(['bash', str(launcher), '--update'], check=False)
    except OSError as exc:
        print(f'Tool-Update konnte nicht gestartet werden: {exc}')
    else:
        if result.returncode == 0:
            print('Tool-Update abgeschlossen. Starte den Katalog erneut mit: bash model_catalog.sh')
            return True
        print('Tool-Update nicht abgeschlossen. Prüfe die Meldung oben.')
    ask('\nEnter für das Hauptmenü … ')
    return False


while True:
    print('\n=== UNIVERSAL MODEL CATALOG V2.2 ===')
    print('Anbieter')
    print('  P) Anbieterliste   A) Alle Anbieter   B) Alibaba   L) Lokale Server')
    print('  N) Neuer Anbieter  U) Anbieter-URLs')
    print('\nKatalog und Konfiguration')
    print('  E) Export   I) V4 importieren   C) Konfigurationsvorschau')
    print('  F) FreeLLMs-Quellen   G) Free-API-Kandidaten')
    print('\n  T) Tool aktualisieren   0) Ende')
    c=ask('Auswahl: ').lower()
    if c=='0': break
    if c=='p': browse_providers()
    elif c=='t':
        if update_tool():
            break
    elif c=='a': run(providers)
    elif c=='b': run([e for e in providers if e['id'].startswith('alibaba-')])
    elif c=='l': run([e for e in providers if e['base_url'].startswith('http://127.0.0.1')])
    elif c=='e': export()
    elif c=='f': free_sources()
    elif c=='g': run([e for e in providers if e['id'] in {x[0] for x in free_candidates} or e['id'] in ('gemini','groq','openrouter','requesty','mistral','nvidia','cerebras')])
    elif c=='i':
        try: import_v4()
        except Exception as ex: print('FEHLER:',type(ex).__name__)
    elif c=='c':
        print('\n=== KONFIGURATIONSVORSCHAU ===\n')
        try: configs()
        except Exception as ex: print('FEHLER:',type(ex).__name__)
        ask('\nEnter für das Hauptmenü … ')
    elif c=='u':
        for e in providers:
            print('\n'+e['id']); show_links(e)
    elif c=='n':
        id=ask('Eindeutiger Anbietername: ')
        if not re.fullmatch(r'[a-zA-Z0-9_-]+',id) or any(e['id']==id for e in providers): print('Ungültig oder vorhanden'); continue
        base=ask('API Base URL (ohne Schlüssel): '); path=ask('Modelllistenpfad [/models]: ') or '/models'; adapter=ask('Adapter openai/gemini/alibaba/ollama/anthropic [openai]: ') or 'openai'; auth=ask('Auth bearer/optional/none/google/anthropic [bearer]: ') or 'bearer'
        if adapter not in ('openai','gemini','alibaba','ollama','anthropic') or auth not in ('bearer','optional','none','google','anthropic'): print('Ungültig'); continue
        u=urllib.parse.urlsplit(base)
        if u.username or u.password or u.query or u.fragment or not u.hostname or not path.startswith('/') or '?' in path or '#' in path: print('Ungültige URL'); continue
        try:
            website=public_link('Website (optional): ')
            portal=public_link('API-Key-Portal (optional, niemals den Key eingeben): ')
        except ValueError as ex:
            print(ex); continue
        e=entry(id,base,path,adapter,auth)
        e.update(website_url=website,api_key_url=portal)
        providers.append(e); save(registry,providers)
    elif c.isdigit() and 1<=int(c)<=len(providers): run([providers[int(c)-1]])
    else: print('Ungültige Auswahl')
PY
