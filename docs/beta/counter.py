"""Browser-only exercise. One build per attempt, fresh state per simulation."""
import json
from rb.compiler import Compiler
from rb.dev import simulate
from rb.ir import encode
from rb.language import Program, check


def evaluate(source):
    check(len(source.encode()) <= 4096, 'Keep your program under 4 KiB.')
    program = Program(encode(source))
    check(set(program.inputs)=={'amount'} and program.inputs['amount'][1]=='u64',
          'Keep the original amount:u64 input.')
    check(set(program.accounts)=={'state'}, 'Keep the state account.')
    state = program.accounts['state']
    check(state.flags=={'signer','mut','owned'} and set(state.fields)=={'value'}
          and state.fields['value'][1]=='u64', 'Keep the original account declaration.')
    compiler = Compiler(program)
    binary, _ = compiler.build()
    groups = [
        [(0, 7)],
        [(1, 0), (25, 0)],
        [(100, 12)],
        [(101, 3), (250, 1)],
        [(2**64-1, 0), (2**32+1, 0)],
        [(2, 89), (37, 420), (99, 1), (11, 2**32)],
    ]
    results = []
    for group in groups:
        failure = None
        for amount, initial in group:
            valid = 1 <= amount <= 100
            case = dict(inputs={'amount':amount},accounts={'state':{'value':initial}},
                        status=0 if valid else 13,
                        expect={'state.value': initial+amount if valid else initial})
            try:
                simulate(compiler,binary,case)
            except ValueError as exc:
                goal = 'store '+str(initial+amount) if valid else 'reject the request using require'
                failure = f'For amount {amount} and starting value {initial}, {goal}.'
                if not str(exc).startswith(('wrong state','expected ')):
                    failure = str(exc)
                break
        results.append(failure)
    return json.dumps(dict(results=results,size=len(binary)))
