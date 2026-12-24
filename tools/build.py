import os, shutil, subprocess, sys, hashlib, json

ROOT = r"D:\wowfguides-ptbr"
SITE = os.path.join(ROOT, "site")
DIST = os.path.join(ROOT, "dist")
TOOLS = os.path.join(ROOT, "tools")
PY = sys.executable

def run(cmd, cwd=ROOT):
    print('>', ' '.join(cmd))
    r = subprocess.run(cmd, cwd=cwd)
    if r.returncode != 0:
        raise SystemExit(r.returncode)

def hash_file(p):
    return hashlib.sha256(open(p,'rb').read()).hexdigest()[:10]

def stamp_i18n(site_dir):
    # stamp i18n.js references with content hash
    for raid in ['hyjal-summit','barrow-deeps','onyxias-lair']:
        i18n = os.path.join(site_dir, raid, 'i18n.js')
        if not os.path.exists(i18n): continue
        h = hash_file(i18n)
        for root,dirs,files in os.walk(os.path.join(site_dir, raid)):
            for fn in files:
                if not fn.endswith('.html'): continue
                hp=os.path.join(root,fn)
                s=open(hp,'r',encoding='utf-8',errors='ignore').read()
                if 'i18n.js' in s:
                    import re
                    s2=re.sub(r'i18n\.js(\?v=[^"\']*)?', f'i18n.js?v={h}', s)
                    if s2!=s:
                        open(hp,'w',encoding='utf-8',newline='').write(s2)
        print('stamped', raid, h)

def copy_site():
    if os.path.exists(DIST):
        try:
            shutil.rmtree(DIST)
        except PermissionError:
            # best-effort: clear contents if dir is locked/held
            for name in os.listdir(DIST):
                p = os.path.join(DIST, name)
                if os.path.isdir(p):
                    shutil.rmtree(p, ignore_errors=True)
                else:
                    try:
                        os.remove(p)
                    except Exception:
                        pass
            if os.path.exists(DIST) and os.listdir(DIST):
                raise
    shutil.copytree(SITE, DIST, dirs_exist_ok=True)
    print('copied site -> dist')

def manifest(dist_dir):
    m = {"name":"WoWF Guides PT-BR","files":0,"bytes":0}
    for root,dirs,files in os.walk(dist_dir):
        for fn in files:
            p=os.path.join(root,fn)
            m['files']+=1
            m['bytes']+=os.path.getsize(p)
    open(os.path.join(dist_dir,'build-manifest.json'),'w',encoding='utf-8').write(json.dumps(m,ensure_ascii=False,indent=2))
    print('manifest', m)

def main():
    run([PY, os.path.join(TOOLS,'validate_content.py')])
    run([PY, os.path.join(TOOLS,'validate_audio.py')])
    run([PY, os.path.join(TOOLS,'verify_assets.py')])
    stamp_i18n(SITE)
    copy_site()
    stamp_i18n(DIST)
    # ensure serve scripts in dist
    for name in ['serve.py','serve.cmd']:
        src=os.path.join(SITE,name)
        if os.path.exists(src): shutil.copy2(src, os.path.join(DIST,name))
    manifest(DIST)
    print('BUILD OK')

if __name__=='__main__':
    main()
