#!/bin/bash
# Build on Ubuntu x86_64 with CPython 3.10 shared runtime.
set -eu
cd "$(dirname "$0")/.."
python3 tools/package.py
work=$(mktemp -d)
dest=$work/rootbit-linux-x86_64
mkdir -p "$dest/modules"
cp dist/rootbit "$dest/rootbit.pyz"
cp dist/rootbit-native LICENSE "$dest/"
cp -L /usr/lib/x86_64-linux-gnu/libpython3.10.so.1.0 "$dest/"
cp /usr/share/doc/libpython3.10/copyright "$dest/CPython-copyright"
gcc -O2 native/launcher.c -L"$dest" -Wl,-rpath,'$ORIGIN' -l:libpython3.10.so.1.0 -o "$dest/rootbit"
python3 - "$dest" <<'PY'
import shutil,sys,zipfile
from pathlib import Path
d=Path(sys.argv[1])
base=Path('/usr/lib/python3.10')
with zipfile.ZipFile(d/'stdlib.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
 for p in base.rglob('*.py'):
    rel=p.relative_to(base)
    if rel.parts[0] not in ['test','idlelib','distutils','tkinter','ensurepip','unittest','venv','turtledemo','lib2to3']:
        z.write(p,str(rel))
for m in ['_ctypes','_contextvars','_posixshmem','_multiprocessing','_uuid','_typing','_hashlib','_ssl','_socket','_asyncio','_posixsubprocess','_multibytecodec','_bz2','_lzma','_decimal','_queue','_contextvars','_csv','_random','_json','_pickle','_struct','select','binascii','math','array','zlib','unicodedata','fcntl','_sha512','_sha256','_blake2','_md5','_sha1','_datetime','_opcode','_bisect','_heapq']:
 for p in (base/'lib-dynload').glob(m+'.*.so'):shutil.copy(p,d/'modules')
import z3
src=Path(z3.__file__).parent
target=d/'modules/z3'
(target/'lib').mkdir(parents=True)
for p in src.glob('*.py'):shutil.copy(p,target)
shutil.copy(src/'lib/libz3.so',target/'lib')
shutil.copy('notices/Z3-MIT.md',d)
PY
env -i PATH=/nonexistent "$dest/rootbit" verify verified/swap.root >/dev/null
env -i PATH=/nonexistent "$dest/rootbit" check examples/v09/fee.root
env -i PATH=/nonexistent "$dest/rootbit" packages
tar -C "$work" -czf dist/rootbit-1.5-linux-x86_64.tar.gz rootbit-linux-x86_64
