#!/usr/bin/env python3
"""Merge a reviewed preview into a strict JSON configuration; never handles keys."""
import argparse, json, pathlib, os, tempfile, shutil, datetime
p=argparse.ArgumentParser(); p.add_argument('app',choices=['qwen','openclaw']); p.add_argument('target',type=pathlib.Path); p.add_argument('--root',type=pathlib.Path,default=pathlib.Path(os.environ.get('MODEL_CATALOG_DIR',str(pathlib.Path.home()/'ai-model-catalog/discovery')))); p.add_argument('--apply',action='store_true'); a=p.parse_args()
source=a.root/'configuration-preview'/('qwen.settings.fragment.json' if a.app=='qwen' else 'openclaw.fragment.json'); fragment=json.loads(source.read_text()); target=a.target.expanduser(); data=json.loads(target.read_text()) if target.exists() else {}
if not isinstance(data,dict): raise SystemExit('JSON object required')
added=0
if a.app=='qwen':
    groups=data.setdefault('modelProviders',{})
    for proto,rows in fragment['modelProviders'].items():
        dest=groups.setdefault(proto,[])
        for row in rows:
            if not any((x.get('id'),x.get('baseUrl'),x.get('wireApi','chat-completions'))==(row['id'],row['baseUrl'],row.get('wireApi','chat-completions')) for x in dest): dest.append(row); added+=1
else:
    dest=data.setdefault('models',{}).setdefault('providers',{})
    for name,row in fragment['models']['providers'].items():
        if name not in dest: dest[name]=row; added+=len(row['models'])
        else: print('Existing provider preserved:',name)
print('Target:',target,'New entries:',added)
if not a.apply: print('Dry run; no changes.'); raise SystemExit(0)
if input('Existing configuration stays active. No runtime cost guard. Type APPLY: ')!='APPLY': raise SystemExit('Cancelled')
target.parent.mkdir(parents=True,exist_ok=True)
if target.exists():
    backup=target.with_name(target.name+'.bak.'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')); shutil.copyfile(target,backup); backup.chmod(0o600); print('Backup:',backup)
with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=target.parent,delete=False) as f:
    json.dump(data,f,indent=2,ensure_ascii=False); name=f.name
os.chmod(name,0o600); os.replace(name,target)
