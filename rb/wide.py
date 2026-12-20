"""Lower packed u128 fields and expressions to checked Rootbit scalar IR."""
import ast
import re
from .language import check, ident
from .codec import MAX_SOURCE

B = 1 << 32
M = (1 << 64) - 1


def lower(source):
    if not re.search(r':\s*u128\b', source):
        return source
    check('__rb17' not in source, 'reserved wide integer prefix')
    wide, output = {}, []
    serial = 0

    def fresh():
        nonlocal serial
        serial += 1
        check(serial <= 2048, 'wide expansion limit')
        return '__rb17t' + str(serial)

    def bind(expr, mutable=False):
        name = fresh()
        output.append(('var ' if mutable else 'let ') + name + ' = ' + expr)
        return name

    def pair(name):
        return name+'__rb17lo',name+'__rb17hi'

    def compute(n):
        if isinstance(n,ast.Constant):
            check(type(n.value) is int and 0<=n.value<1<<128, 'u128 literal out of range')
            return str(n.value & M),str(n.value >> 64)
        if isinstance(n,(ast.Name,ast.Attribute)):
            key=ast.unparse(n)
            return wide.get(key,(key,'0'))
        check(isinstance(n,ast.BinOp),'expected a wide arithmetic expression')
        a,h=compute(n.left)
        b,k=compute(n.right)
        if isinstance(n.op,(ast.Add,ast.Sub)):
            lo=bind('0',True)
            if isinstance(n.op,ast.Add):
                hi=bind(f'{h}+{k}',True)
                output.extend([f'if {a} > {M}-{b}',f'{lo} = {a}-({M}-{b})-1',
                               f'{hi} = {hi}+1','else',f'{lo} = {a}+{b}','end'])
            else:
                hi=bind(f'{h}-{k}',True)
                output.extend([f'if {a} < {b}',f'{lo} = {M}-({b}-{a})+1',
                               f'{hi} = {hi}-1','else',f'{lo} = {a}-{b}','end'])
            return lo,hi
        if isinstance(n.op,ast.Mult):
            # Base 2^32 convolution. Any nonzero high-high product overflows.
            output.append(f'require {h}*{k} == 0')
            p=bind(f'({a}%{B})*({b}%{B})')
            u=bind(f'({a}/{B})*({b}%{B})+{p}/{B}')
            v=bind(f'({b}/{B})*({a}%{B})+{u}%{B}')
            lo=bind(f'({v}%{B})*{B}+{p}%{B}')
            hi=bind(f'({a}/{B})*({b}/{B})+{u}/{B}+{v}/{B}+{a}*{k}+{b}*{h}')
            return lo,hi
        check(isinstance(n.op,(ast.Div,ast.Mod)), 'unsupported wide operator')

        # Long division. Subtract before doubling to keep the remainder in u64.
        q=bind('0',True)
        r=bind('0',True)
        high=bind('0',True)
        bit=bind('0',True)
        if k!='0':
            take=bind('0',True)
            output.extend([f'if {k} > 0',f'{r} = {h}'])
            # A divisor >= 2^64 yields a single-word quotient. The shifted
            # remainder never exceeds the prefix of the dividend processed.
            for i in reversed(range(64)):
                output.extend([f'{high} = {high}*2+{r}/{1<<63}',
                               f'{r} = ({r}%{1<<63})*2+({a}/{1<<i})%2',
                               f'{take} = 0',f'if {high} > {k}',f'{take} = 1',
                               'else',f'if {high} == {k}',f'if {r} >= {b}',
                               f'{take} = 1','end','end','end',
                               f'{q} = {q}*2+{take}',f'if {take} == 1',
                               f'{high} = {high}-{k}',f'if {r} < {b}',
                               f'{high} = {high}-1',f'{r} = {M}-({b}-{r})+1',
                               'else',f'{r} = {r}-{b}','end','end'])
            if isinstance(n.op,ast.Div):output.append(f'{high} = 0')
            output.append('else')
        output.extend([f'require {b} > 0',f'{r} = {h}%{b}'])
        for i in reversed(range(64)):
            output.extend([f'{bit} = ({a}/{1<<i})%2',f'{q} = {q}*2',
                           f'if {r} >= {b}-{r}',f'{r} = {r}-({b}-{r})+{bit}',
                           f'{q} = {q}+1','else',f'{r} = {r}+{r}+{bit}',
                           f'if {r} == {b}',f'{r} = 0',f'{q} = {q}+1','end','end'])
        if isinstance(n.op,ast.Div):output.append(f'{high} = {h}/{b}')
        if k!='0':output.append('end')
        return (r if isinstance(n.op,ast.Mod) else q),high

    budget=0
    for raw in source.splitlines():
        line=raw.split('#',1)[0].strip()
        if not line:continue
        words=line.split()
        if words[0] in ('account','input'):
            prefix=words[1]+'.' if words[0]=='account' else ''
            def field(m):
                name=ident(m[1])
                key=prefix+name
                check(key not in wide,'duplicate wide field')
                wide[key]=pair(key)
                return ' '.join(x+':u64' for x in pair(name))
            line=re.sub(r'\b(\w+)\s*:\s*u128\b',field,line)
        elif '=' in line:
            lhs,expr=(s.strip() for s in line.split('=',1))
            local=re.fullmatch(r'let\s+(\w+)\s*:\s*u128',lhs)
            narrow=re.fullmatch(r'narrow\((.*)\)',expr)
            if local or lhs in wide or narrow:
                check(not (local and narrow),'redundant narrowing')
                try:node=ast.parse(narrow[1] if narrow else expr,mode='eval').body
                except SyntaxError as exc:raise ValueError('invalid wide expression') from exc
                lo,hi=compute(node)
                if local:
                    key=ident(local[1])
                    check(key not in wide,'duplicate wide local')
                    wide[key]=pair(key)
                    x,y=wide[key]
                    output.extend([f'let {x} = {lo}',f'let {y} = {hi}'])
                elif narrow:
                    check(lhs not in wide,'expected scalar destination')
                    output.extend([f'require {hi} == 0',f'{lhs} = {lo}'])
                else:
                    check('.' in lhs,'cannot assign wide input or immutable local')
                    x,y=wide[lhs]
                    output.extend([f'{x} = {lo}',f'{y} = {hi}'])
                budget+=len(output)
                check(budget<MAX_SOURCE and len(output)<16384,'wide expansion limit')
                continue
        output.append(line)
    return '\n'.join(output)
