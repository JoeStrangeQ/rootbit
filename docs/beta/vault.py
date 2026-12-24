"""Reproduce the dev6 quickstart and check its ELF in memory."""
import base64
import hashlib
import json

from rb.compiler import Compiler
from rb.dev import simulate
from rb.ir import encode
from rb.language import Program, check

REFERENCE = 'c0a64d22b911aaaef4c9701e3e65fb32cdda371bbdbf23573fa79d40e2c29145'


def evaluate(source):
    check(len(source.encode()) <= 4096, 'Keep your program under 4 KiB.')
    compiler = Compiler(Program(encode(source)))
    binary, _ = compiler.build()
    case = dict(inputs={'amount': 21}, accounts={'state': {'value': 41}},
                expect={'state.value': 42})
    simulate(compiler, binary, case)
    check(len(binary) == 456 and hashlib.sha256(binary).hexdigest() == REFERENCE,
          'The test passed but the build differs from my-vault. Reset the code and retry.')
    return json.dumps(dict(results=[None, None, None], size=len(binary), elf=base64.b64encode(binary).decode('ascii')))
