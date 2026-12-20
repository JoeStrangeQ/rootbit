import io
import json
import unittest
from pathlib import Path
from rb import ir
from rb.compiler import Compiler
from rb.language import Program
from rb.lsp import serve
from rb.play import compile_text

class Tools(unittest.TestCase):
    def test_proof(self):
        source=Path('examples/v11/proof.root').read_text()
        for opt in (True,False):
            def build(text):
                return Compiler(Program(ir.encode(text)),opt).build()[0]
            self.assertEqual(build(source),build(source.replace('prove amount * 997 <= 997000000','')))
            for bad in [source.replace('997000000','996999999'),source.replace('require amount <= 1000000',''),
                        source.replace('amount * 997','amount / 0'),source.replace('amount * 997','unknown')]:
                with self.assertRaises(ValueError):build(bad)

    def test_abi(self):
        result=compile_text(Path('integrated/swap.root').read_text())
        abi=result['interface']
        self.assertEqual(abi['instructionBytes'],24)
        self.assertEqual(abi['accounts'][6]['address'],'TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA')
        self.assertEqual(abi['accounts'][1]['fields'][0]['offset'],0)
        self.assertEqual(abi['pdas'][0]['account'],'s')

    def test_lsp(self):
        incoming=io.BytesIO()
        outgoing=io.BytesIO()
        def send(method,params,i=None):
            msg=dict(jsonrpc='2.0',method=method,params=params)
            if i is not None:msg['id']=i
            raw=json.dumps(msg).encode()
            incoming.write(f'Content-Length: {len(raw)}\r\n\r\n'.encode()+raw)
        doc={'uri':'file:///swap.root'}
        send('initialize',{},1)
        send('textDocument/didOpen',{'textDocument':dict(doc,text='program swap\naccount pay token\naccept')})
        send('textDocument/didChange',dict(textDocument=doc,contentChanges=[dict(text='program swap\naccount pay token\npay.')]))
        send('textDocument/completion',dict(textDocument=doc,position=dict(line=2,character=4)),2)
        send('shutdown',{},3)
        send('exit',{})
        incoming.seek(0)
        serve(incoming,outgoing)
        outgoing.seek(0)
        def read():
            length=int(outgoing.readline().split(b':')[1])
            outgoing.readline()
            return json.loads(outgoing.read(length))
        self.assertEqual(read()['id'],1)
        self.assertEqual(read()['params']['diagnostics'],[])
        self.assertTrue(read()['params']['diagnostics'])
        self.assertIn({'label':'balance'},read()['result'])
        self.assertIsNone(read()['result'])

    def test_checked_supply(self):
        src=Path('examples/v11/mint_to_checked.root').read_text()
        with self.assertRaises(ValueError):compile_text(src.replace('mut mint2022','mint2022'))
        with self.assertRaises(ValueError):compile_text(src.replace('mut token2022','mut token'))
