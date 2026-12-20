import hashlib
import io
import json
import unittest
from pathlib import Path

from rb import ir,lsp
from rb.compiler import Compiler
from rb.language import Program


class Global(unittest.TestCase):
    def test_identity(self):
        c=Compiler(Program(ir.encode(Path('compare/full.root').read_text())))
        c.global_alloc=c.adaptive=c.compact_errors=c.paired=c.live_alloc=True
        binary=c.build()[0]
        digest=hashlib.sha256(binary).hexdigest()
        self.assertIn(digest+'  bin/rootbit/full.so',Path('compare/global.sha256').read_text().splitlines())
        for arm in json.loads(Path('compare/global-proof.json').read_text())['arms']:
            self.assertEqual(arm['elf_sha256'],digest)
            self.assertEqual(arm['status'],'proved')

    def test_templates(self):
        for name in ('vault','escrow'):
            source=Path('rb/templates/'+name+'.root').read_text()
            reference=Path('examples/'+name+'.root').read_text()
            self.assertFalse(lsp.diagnostics(source))
            self.assertEqual(ir.encode(source),ir.encode(reference))
            self.assertEqual(Compiler(Program(ir.encode(source))).build()[0],
                             Compiler(Program(ir.encode(reference))).build()[0])
            with self.assertRaises(ValueError):
                ir.encode(source.replace('state, '+name+',','state, '+('x'*33)+','))

    def test_navigation(self):
        text='program count\naccount state mut owned total:u64\nstate.total = state.total + 1\naccept'
        self.assertIn('authority_pda',lsp.completions(text,'solana.'))
        self.assertEqual(lsp.definition(text,'file:///a',dict(line=2,character=7))[0]['range']['start'],
                         dict(line=1,character=24))
        self.assertEqual(lsp.definition(text,'file:///a',dict(line=2,character=2))[0]['range']['start'],
                         dict(line=1,character=8))

    def test_lsp(self):
        data=io.BytesIO()
        uri='file:///a'
        for n,method in enumerate(['initialize','textDocument/didOpen','textDocument/documentSymbol',
                                   'textDocument/definition','exit']):
            msg=json.dumps(dict(id=n,method=method,params=dict(textDocument=dict(uri=uri,
                text='program count\ninput n:u64\nrequire n > 0\naccept'),position=dict(line=2,character=8)))).encode()
            data.write(f'Content-Length: {len(msg)}\r\n\r\n'.encode()+msg)
        data.seek(0)
        out=io.BytesIO()
        lsp.serve(data,out)
        out.seek(0)
        received={}
        while header:=out.readline():
            out.readline()
            packet=json.loads(out.read(int(header.split()[1])))
            if 'id' in packet:received[packet['id']]=packet['result']
        self.assertTrue(received[0]['capabilities']['definitionProvider'])
        self.assertEqual(received[2][1]['name'],'n')
        self.assertEqual(received[3][0]['range']['start']['line'],1)

    def test_dirty_state_and_invalid_selectors(self):
        from rb import dev
        c=Compiler(Program(ir.encode(Path('compare/full.root').read_text())))
        c.global_alloc=c.adaptive=c.compact_errors=c.paired=c.live_alloc=True
        binary=c.build()[0]
        names=['status','p','q','r','s','t']
        accounts={'out':dict.fromkeys(names,(1<<64)-1)}
        for row in Path('tests/v30_vectors.csv').read_text().splitlines():
            _,op,*values=map(int,row.split(','))
            inputs=dict(zip('abcdefghi',values[:9]),op=op)
            expected={'out.'+k:v for k,v in zip(names,values[9:])}
            dev.simulate(c,binary,dict(inputs=inputs,accounts=accounts,status=0,expect=expected))
        for op in (0,15,64,1<<32,(1<<64)-1):
            inputs['op']=op
            dev.simulate(c,binary,dict(inputs=inputs,accounts=accounts,status=1))
