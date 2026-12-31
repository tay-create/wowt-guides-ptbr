import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

h = subprocess.check_output(['curl.exe', '-s', 'https://wowfguides.com/hyjal-summit/bandalar/'], text=True, encoding='utf-8', errors='ignore')
start = h.find("  // ---------- narration timing")
end = h.find('</script>', start)
chunk = h[start:end]
open(r'.\tools\engine_sample.js', 'w', encoding='utf-8').write(chunk)
print('saved', len(chunk), 'chars')
print(chunk[:200])
