"""Optional local typography setup on the owner's machine. No font binary bundled."""
from pathlib import Path
from urllib.request import urlopen, Request
import re
root=Path(__file__).resolve().parents[1]/'site'
url='https://cdn.jsdelivr.net/npm/allo-font@1.2.3/fonts/webfonts/AlloVariable.woff2'
license_url='https://cdn.jsdelivr.net/npm/allo-font@1.2.3/OFL.txt'
def fetch(u):
    with urlopen(Request(u,headers={'User-Agent':'Archread-font-setup/1.0'}),timeout=25) as r:return r.read()
font=fetch(url)
if font[:4]!=b'wOF2':raise SystemExit('Unexpected font response; no changes made.')
license_text=fetch(license_url)
if b'OPEN FONT LICENSE' not in license_text.upper():raise SystemExit('Could not verify accompanying license; no changes made.')
(root/'assets/AlloVariable.woff2').write_bytes(font)
(root/'assets/Allo-OFL.txt').write_bytes(license_text)
css=root/'assets/reader.css'; css.write_text(css.read_text().replace(url,'./AlloVariable.woff2'))
sw=root/'sw.js'; s=sw.read_text(); s=s.replace('const FILES=[','const FILES=["./assets/AlloVariable.woff2", "./assets/Allo-OFL.txt",',1) if './assets/AlloVariable.woff2' not in s else s
s=re.sub(r'const CACHE="[^"]+"','const CACHE="archread-v1-local-font"',s,count=1);sw.write_text(s)
print('Local font installed. Review licensing notice and deploy site/.')
