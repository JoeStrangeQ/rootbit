"""Maintainer-only checks. Never import or evaluate proposal data."""
from pathlib import Path
from hashlib import sha256
import subprocess
import sys
from rb import features, language, tlv
print('token fields', 'delegate_option' in Path('rb/language.py').read_text())
print('known extensions', len(tlv.NAMES))
for i in (1, 2):
    for script, args, target, source in [
        ('tools/playground.py', ['--output'], 'compiler.zip', 'docs/compiler.zip'),
        ('rootbit.py', ['--compact-errors', 'compare/full.root', '-o'], 'full.so', None),
    ]:
        dest = f'/tmp/{i}{target}'
        subprocess.run([sys.executable, '-ESB', script, *args, dest], check=True)
        digest = sha256(Path(dest).read_bytes()).hexdigest()
        print(i, target, digest, flush=True)
        if source:
            assert Path(dest).read_bytes() == Path(source).read_bytes()
        else:
            assert digest+'  bin/rootbit/full.so' in Path('compare/inputs.sha256').read_text().splitlines()
# Independently derived from the field layout and the baseline grammar.
for offset in (72, 129):
    for tag in (0, 1, 256, 257):
        data = bytearray(165)
        data[offset:offset+4] = tag.to_bytes(4, 'little')
        assert (data[offset] != tag) == (tag > 255)
assert not {'delegate_option', 'close_authority_option'} & language.TOKEN_FIELDS.keys()
print('options: one byte aliases 256 to zero and 257 to one')
fn = 'fn echo_num<T>(val:T) -> T\nreturn val\nend\n'
assert 'echo_num' not in features.functions(fn + 'let out = echo_num<u8>(9)')
assert 'echo_num' in features.functions(fn + 'let out = 7 * echo_num<u8>(9)')
print('nested typed expression remains unexpanded on baseline')
def locate(raw):
    for _ in range(28):
        if len(raw) < 2 or raw[:2] == bytes(2):
            return False
        if len(raw) < 4:
            raise ValueError
        size = int.from_bytes(raw[2:4], 'little')
        if size > len(raw)-4:
            raise ValueError
        if raw[:2] == b'\x07\x00':
            return True
        raw = raw[4+size:]
    raise ValueError
unknown = bytes.fromhex('ac010100ff')
known = bytes.fromhex('07000000')
assert locate(unknown+known) and not locate(unknown)
for malformed in (unknown[:-1], unknown[:3], unknown*28+known):
    try:
        locate(malformed)
    except ValueError:
        continue
    raise AssertionError
print('TLV independent reference: bounds, skip, cap OK')

# Independent compiler triage. No program or command from the report is used.
for variant in ('weight', 'narrow(weight * units / total)'):
    Path('/tmp/probe.root').write_text(f"""program allocation
input units:u64 floor:u64
account book mut owned weight:u64 supply:u64
var weight = book.weight
let total = book.supply + units
let share = {variant}
require share >= floor else 431
book.weight = weight - share
accept
""")
    for flags in ([], ['--compact-errors'], ['--compact-errors', '--fused'], ['--compact-errors','--range-opt']):
        result = subprocess.run([sys.executable, '-ESB', 'rootbit.py', *flags,
                                 '/tmp/probe.root', '-o', '/tmp/probe.so'],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        print(variant, flags, result.returncode, result.stdout.splitlines()[-1:], flush=True)

from rb import adaptive
from rb.sbpf import Assembler
for code in (1, 431):
    block = Assembler()
    block.check('==', 4, 0, code)
    for operation in ('dead', 'slots'):
        try:
            if operation == 'dead':
                adaptive.dead(block, 0, {5})
            else:
                list(adaptive.slots(block, 0, 1))
        except KeyError as error:
            assert code == 431 and error.args == ('error_431',)
            print(operation, 'unresolved custom error', error, flush=True)
        else:
            print(operation, 'handled', code, flush=True)
