import os, re, json, sys, subprocess, urllib.parse

ROOT = r"D:\wowfguides-ptbr"
SITE = os.path.join(ROOT, "site")
BASE = "https://wowfguides.com"

def collect_refs_from_json(jp):
    refs=set()
    try:
        txt=open(jp,'r',encoding='utf-8',errors='ignore').read()
    except:
        return refs
    refs.update(re.findall(r"""["']([^"']+\.(?:json|png|jpg|jpeg|webp|gif|bin|glb|mp3|ogg|wav|m4a|svg|webm))["']""", txt, re.I))
    try:
        d=json.loads(txt)
    except:
        return refs
    if isinstance(d,dict):
        # arena props: {props:[{k:"name"}]}
        for p in d.get('props',[]) or []:
            if isinstance(p,dict) and p.get('k'):
                refs.add(f"3d/props/{p['k']}.json")
        for k in ('tx','textures','images','models'):
            v=d.get(k)
            if isinstance(v,list):
                for item in v:
                    if isinstance(item,str): refs.add(item)
                    elif isinstance(item,dict):
                        for vv in item.values():
                            if isinstance(vv,str) and re.search(r'\.(json|png|jpg|jpeg|webp|gif|bin|glb)$',vv,re.I): refs.add(vv)
    return refs

def resolve_candidates(ref, rel_dir):
    raid = rel_dir.split('/')[0] if '/' in rel_dir else rel_dir
    bases=[BASE+'/'+rel_dir+'/', BASE+'/'+raid+'/', BASE+'/']
    if ref.startswith('http'):
        if ref.startswith(BASE): return [ref]
        return []
    if ref.startswith('/'):
        return [BASE+ref]
    return [urllib.parse.urljoin(b,ref) for b in bases]

def exists_local(url):
    local=os.path.join(SITE, url[len(BASE):].lstrip('/').replace('/','\\'))
    return os.path.exists(local), local

def fetch(url, out):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    r = subprocess.run(['curl.exe','-s','-L','-o', out, '-w','%{http_code}', url], capture_output=True, text=True)
    code = (r.stdout or '').strip()
    if code == '200' and os.path.exists(out) and os.path.getsize(out) > 0:
        return True
    try:
        if os.path.exists(out) and os.path.getsize(out) == 0: os.remove(out)
    except: pass
    return False

def main():
    fix = '--fix' in sys.argv
    missing=[]
    checked=0
    # scan 3d json files
    for root,dirs,files in os.walk(SITE):
        rel=os.path.relpath(root,SITE).replace('\\','/')
        if '/3d/' not in '/'+rel+'/': continue
        for fn in files:
            if not fn.endswith('.json'): continue
            jp=os.path.join(root,fn)
            refs=collect_refs_from_json(jp)
            for ref in refs:
                for url in resolve_candidates(ref, rel):
                    if not url.startswith(BASE): continue
                    ok, local = exists_local(url)
                    checked+=1
                    if ok:
                        break
                    # try next candidate
                else:
                    # none existed
                    # pick best candidate
                    cands=resolve_candidates(ref, rel)
                    if cands:
                        url=cands[0]
                        _, local = exists_local(url)
                        missing.append((os.path.relpath(jp,SITE), ref, url, local))

    # dedupe by url
    seen=set(); uniq=[]
    for m in missing:
        if m[2] in seen: continue
        seen.add(m[2]); uniq.append(m)

    print(f'CHECKED_REFS: {checked}')
    print(f'MISSING: {len(uniq)}')
    downloaded=0
    for src,ref,url,local in uniq[:200]:
        print('-', src, '->', ref)
        if fix:
            if fetch(url, local):
                downloaded+=1
                print('  FIXED')
    if fix:
        print(f'DOWNLOADED: {downloaded}')
    return 1 if uniq and not fix else 0

if __name__=='__main__':
    sys.exit(main())
