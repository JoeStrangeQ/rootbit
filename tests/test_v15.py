import json,os,subprocess,sys,tempfile,unittest
from importlib.util import find_spec
from pathlib import Path
from rb import ir,client
from rb.language import Program

CLI=str(Path('rootbit.py').resolve())
class Developer(unittest.TestCase):
    def cli(self,*args,folder=None,ok=True):
        r=subprocess.run([sys.executable,CLI,*args],capture_output=True,text=True,cwd=folder)
        self.assertEqual(r.returncode==0,ok,r.stderr+r.stdout)
        return r.stdout

    def test_debugger(self):
        result=self.cli('debug','rb/templates/counter.root','examples/counter_cases.json')
        rows=list(map(json.loads,result.splitlines()))
        self.assertEqual([r['status'] for r in rows],[0,13,3,11])
        for r in rows:
            self.assertEqual(len(r['steps']),sum(r['by_section'].values()))
        self.assertEqual(rows[0]['state']['state.value'],42)

    def test_scaffold_restore(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)/'demo'
            self.cli('template','counter',base)
            self.cli('install','fixed@0.9.0',folder=base)
            pkg=next((base/'vendor').glob('*.root'))
            orig=pkg.read_bytes()
            pkg.unlink()
            self.cli('restore',folder=base)
            self.assertEqual(pkg.read_bytes(),orig)
            self.cli('audit-deps',folder=base)
            pkg.write_bytes(b'# changed')
            self.cli('audit-deps',folder=base,ok=False)

    def test_sdk(self):
        abi=client.interface(Program(ir.encode(Path('integrated/swap.root').read_text())))
        self.assertIn('setBigUint64',client.typed(abi))
        self.assertIn('to_le_bytes',client.typed(abi,True))

    @unittest.skipUnless(find_spec('z3'),'install verify extra')
    def test_custom(self):
        f=Path('examples/v15/custom.root')
        args=['--cpi-spec',f.with_suffix('.json')]
        self.assertIn('ledger.value',self.cli('verify',f,*args))
        self.cli('verify',f,ok=False)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'test.root'
            p.write_text(f.read_text().replace('u8(7)','u8(8)'))
            self.cli('verify',p,*args,ok=False)
            p.write_text(f.read_text().replace('ensures calls() == 1','ensures ledger.value == old(ledger.value)'))
            self.assertIn('counterexample',self.cli('verify',p,*args,ok=False))
