import os, shutil, subprocess, sys, hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
DIST = ROOT / "dist"
TOOLS = ROOT / "tools"
PY = sys.executable

def run(cmd, cwd=None):
    if cwd is None:
        cwd = str(ROOT)
    print('>', ' '.join(cmd))
    r = subprocess.run(cmd, cwd=cwd)
    if r.returncode != 0:
        raise SystemExit(r.returncode)

def hash_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:10]

def stamp_i18n(site_dir):
    # stamp i18n.js references with content hash
    for raid in ['hyjal-summit','barrow-deeps','onyxias-lair']:
        i18n = Path(site_dir) / raid / 'i18n.js'
        if not i18n.exists(): continue
        h = hash_file(str(i18n))
        for root,dirs,files in os.walk(Path(site_dir) / raid):
            for fn in files:
                if not fn.endswith('.html'): continue
                hp=os.path.join(root,fn)
                s=Path(hp).read_text(encoding='utf-8',errors='ignore')
                if 'i18n.js' in s:
                    import re
                    s2=re.sub(r'i18n\.js(\?v=[^"\']*)?', f'i18n.js?v={h}', s)
                    if s2!=s:
                        Path(hp).write_text(s2, encoding='utf-8', newline='')
        print('stamped', raid, h)

def copy_site():
    if DIST.exists():
        try:
            shutil.rmtree(DIST)
        except PermissionError:
            # best-effort: clear contents if dir is locked/held
            for name in os.listdir(DIST):
                p = str(DIST / name)
                if Path(p).is_dir():
                    shutil.rmtree(p, ignore_errors=True)
                else:
                    try:
                        os.remove(p)
                    except Exception:
                        pass
            if DIST.exists() and os.listdir(DIST):
                raise
    shutil.copytree(SITE, DIST, dirs_exist_ok=True)
    print('copied site -> dist')

def manifest(dist_dir):
    m = {"name":"WoW Tele Raids","files":0,"bytes":0}
    for root,dirs,files in os.walk(dist_dir):
        for fn in files:
            p=os.path.join(root,fn)
            m['files']+=1
            m['bytes']+=os.path.getsize(p)
    (Path(dist_dir) / 'build-manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2), encoding='utf-8')
    print('manifest', m)

def main():
    run([PY, str(TOOLS / 'validate_content.py')])
    run([PY, str(TOOLS / 'validate_audio.py')])
    run([PY, str(TOOLS / 'verify_assets.py')])
    stamp_i18n(str(SITE))
    copy_site()
    stamp_i18n(str(DIST))
    # ensure serve scripts in dist
    for name in ['serve.py','serve.cmd']:
        src=SITE / name
        if src.exists(): shutil.copy2(src, DIST / name)
    manifest(str(DIST))
    print('BUILD OK')

if __name__=='__main__':
    main()
