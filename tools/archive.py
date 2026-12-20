"""Package from a clean workspace. Exclude generated ELFs from public sources."""
from pathlib import Path
import hashlib
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

def allowed(p):
    if any(part in ('dist','node_modules','__pycache__','target','build','.git','.venv') or part.endswith('.egg-info') for part in p.parts):return False
    if p==Path('SHA256SUMS'):return False
    return p==Path('site/logo.png') or p.name in {'.gitignore','LICENSE','SHA256SUMS','Lean-SVM-Apache-2.0','Quasar-MIT','TypeSOL-MIT'} or p.suffix in {'.toml','.cfg','.py','.md','.rs','.root','.rbb','.asm','.lean','.sh','.c','.cpp','.html','.ts','.mjs','.js','.ld','.so','.csv','.lock','.json','.yml'}

def add(z,name,data):
    h=ZipInfo('rootbit-1.5/'+str(name))
    h.external_attr=(0o100755 if str(name).endswith('.sh') else 0o100644)<<16
    z.writestr(h,data,compress_type=ZIP_DEFLATED)

def main():
    dist=Path('dist')
    dist.mkdir(exist_ok=True)
    paths=sorted(p for p in Path('.').rglob('*') if p.is_file() and not p.is_symlink() and allowed(p))
    for flavor in ('source','replay'):
        output=dist/('rootbit-1.5-'+flavor+'.zip')
        files={}
        with ZipFile(output,'w') as z:
            for p in paths:
                if flavor=='source' and (p.suffix in ('.so','.rbb') or p.name.endswith('.ts.c')):continue
                data=p.read_bytes()
                files[p]=hashlib.sha256(data).hexdigest()
                add(z,p,data)
            sums=''.join(f'{v}  {k}\n' for k,v in files.items())
            add(z,'SHA256SUMS',sums)
            if flavor=='replay':Path('SHA256SUMS').write_text(sums)
        with ZipFile(output) as z:
            assert z.testzip() is None
            print(flavor,len(files),output.stat().st_size)
    (dist/'SHA256SUMS').write_text(''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in sorted(dist.iterdir()) if p.is_file() and p.name!='SHA256SUMS'))
if __name__=='__main__':main()
