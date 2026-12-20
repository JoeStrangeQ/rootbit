import unittest
from pathlib import Path
from rb import ir,lsp
from rb.language import Program
from rb.verify import verify_settlement,VerificationError


class Tools27(unittest.TestCase):
    def test_nested_completion(self):
        src=Path('examples/v26/orders.root').read_text()
        self.assertIn('bid',lsp.completions(src,'book.'))
        self.assertEqual(lsp.completions(src,'book.bid.'),['amount'])
        self.assertEqual(lsp.completions(src,'case Side.'),['Buy','Sell'])
        self.assertIn('Side',lsp.completions(src,'case '))

    def test_settlement(self):
        src=Path('integrated/swap.root').read_text()
        legs=[('e','c','a','n'),('d','f','s','q')]
        p=Program(ir.encode(src))
        self.assertEqual(verify_settlement(p,legs)['status'],'proved')
        with self.assertRaisesRegex(ValueError,'route mismatch'):
            verify_settlement(p,legs[::-1])
        with self.assertRaises(VerificationError):
            verify_settlement(Program(ir.encode(src.replace('require e.authority == a.key',''))),legs)

    def test_unsaved_diagnostics(self):
        import io,json
        incoming,outgoing=io.BytesIO(),io.BytesIO()
        for version,text in [(3,'program p\nunknown'),(4,'program p\naccept')]:
            params=dict(textDocument=dict(uri='untitled:new',version=version),
                        contentChanges=[dict(text=text)])
            raw=json.dumps(dict(method='textDocument/didChange',params=params)).encode()
            incoming.write(f'Content-Length: {len(raw)}\r\n\r\n'.encode()+raw)
        incoming.seek(0)
        lsp.serve(incoming,outgoing)
        outgoing.seek(0)
        for version in (3,4):
            size=int(outgoing.readline().split(b':')[1])
            outgoing.readline()
            params=json.loads(outgoing.read(size))['params']
            self.assertEqual(version,params['version'])
            self.assertEqual(bool(params['diagnostics']),version==3)
