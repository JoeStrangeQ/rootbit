"""Build the static developer site after generating proofs and the source archive."""
from pathlib import Path
import hashlib,html,os,re,shutil,subprocess,sys
os.chdir(Path(__file__).resolve().parents[1])
dest=Path('dist/site')
dest.mkdir(exist_ok=True)
subprocess.run([sys.executable,'tools/web.py',str(dest/'play')],check=True)
for name in ['V15.md','LANGUAGE.md','REVIEW.md','SECURITY.md','LICENSE']:
    shutil.copy(name,dest/name)
for file,name in [('site/logo.png','logo.png'),('verified/README.md','verification.md'),
                  ('dist/proofs/swap.json','swap.json'),('integrated/README.md','method.md'),
                  ('dist/rootbit-1.5-source.zip','source.zip')]:
    shutil.copy(file,dest/name)
for f in ['cases.csv','results.csv']:shutil.copy(Path('integrated/random')/f,dest/f)
report=subprocess.check_output([sys.executable,'integrated/random_report.py'],text=True)
rows=[]
for line in report.splitlines():
    if not line.startswith('| ') or 'Implementation' in line:continue
    cells=[html.escape(x.strip()) for x in line.split('|')[1:7]]
    rows.append('<tr><td>'+'</td><td>'.join(cells)+'</td></tr>')
if len(rows)!=9:raise ValueError('expected nine rows')
page=Path('site/index.html').read_text().replace('{{ROWS}}','\n'.join(rows))
(dest/'index.html').write_text(page)
(dest/'SHA256SUMS').write_text(hashlib.sha256((dest/'source.zip').read_bytes()).hexdigest()+'  source.zip\n')
for link in re.findall('(?:href|src)="([^"]+)"',page):
    if link!='https://github.com/SrMessiSOL/rootbit' and not link.startswith('#') and not (dest/link).exists():raise ValueError(link)
shutil.make_archive('dist/rootbit-1.5-site','zip',dest)
