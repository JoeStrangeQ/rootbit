import ast, csv, hashlib, json, tempfile, unittest
from pathlib import Path
from rb import opt,registry,project,tlv
from rb.compiler import compile_program
from rb.ir import encode
from rb.profile import analyze
from rb.language import Program
from rb.compiler import Compiler

ROOT=Path(__file__).resolve().parents[1]

class Preview9(unittest.TestCase):
    def test_registry(self):
        src=ROOT/'registry/public'
        deps=registry.index(str(src))
        self.assertEqual(deps,registry.index('builtin'))
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)/'demo'
            project.create(folder)
            for spec,h in deps.items():
                with self.assertRaises(ValueError):registry.install(folder,str(src),spec,'0'*64)
                registry.install(folder,'builtin',spec,h)
            with self.assertRaises(ValueError):registry.fetch('http://invalid','index.json')
            main=folder/'src/main.root'
            main.write_text('program test\nuse fixed\nuse markets\nuse layouts\ninput x:u64\nlet z = bps_ceil(x,30)\naccept')
            compile_program(encode(project.source(main)))
            for h in deps.values():
                self.assertEqual(hashlib.sha256((src/(h+'.root')).read_bytes()).hexdigest(),h)

    def test_scoped_order(self):
        src="""program p
input x:u64 y:u64
account m mut owned n:u64
require x <= 500
require y <= 500
if x > 0
require x >= y
m.n = x - y
else
m.n = x - y
end
m.n = x - y
accept"""
        _,asm=compile_program(encode(src))
        self.assertEqual(asm.count('goto error_11'),2)
        self.assertEqual(compile_program(encode(src.replace('require x >= y','require x > 1')))[1].count('goto error_11'),3)

    def test_order_proof(self):
        for op in ('>=','<=','>','<','=='):
            test=ast.parse('x'+op+'y',mode='eval').body
            facts={'x':(0,63),'y':(0,63)}
            opt.learn(test,{'x','y'},facts)
            for expr in ('x-y','y-x'):
                b=opt.bounds(ast.parse(expr,mode='eval').body,facts)
                if b is None:continue
                for x in range(64):
                    for y in range(64):
                        if {'>=':x>=y,'<=':x<=y,'>':x>y,'<':x<y,'==':x==y}[op]:
                            result=x-y if expr=='x-y' else y-x
                            self.assertTrue(b[0]<=result<=b[1])

    def test_all_extensions(self):
        with (ROOT/'token22/catalog.csv').open() as f:rows=list(csv.reader(f))
        self.assertEqual(len(rows),27)
        for i,name,scope in rows:
            self.assertEqual(name,tlv.NAMES[int(i)-1])
            self.assertEqual(scope=='Account',int(i) in tlv.ACCOUNT)
            flag='token2022' if scope=='Account' else 'mint2022'
            src=f'program q\naccount s {flag}\nrequire has_extension(s, {name}) == 1\naccept'
            c=Compiler(Program(encode(src)))
            c.build()
            self.assertGreater(analyze(c)['max_instructions'],100)
            with self.assertRaises(ValueError):compile_program(encode(src.replace(flag,'mut')))

    def test_second_cpi(self):
        p=(ROOT/'protocols/swap.root').read_text()
        self.assertEqual(compile_program(encode(p))[1].count('sol_invoke_signed_c'),2)
        for q in (p.replace('u8(3)','u8(4)',1),p.replace('invoke(spl, [write(outbound)','require amount > 0\ninvoke(spl, [write(outbound)'),p.replace('accept',p.splitlines()[-2]+'\naccept')):
            with self.assertRaises(ValueError):compile_program(encode(q))

    def test_protocol_artifacts(self):
        for p in (ROOT/'protocols').glob('*.root'):
            self.assertEqual(compile_program(encode(p.read_text()))[0],p.with_suffix('.so').read_bytes())
