"""Rootbit stdio language server. No filesystem reads for editor buffers."""
import json
import re
import sys
from .compiler import Compiler
from .ir import encode
from .language import Program, META, TOKEN_FIELDS

KEYWORDS = 'match case type fn muldiv muldiv_up muldiv_strict pow_scaled program error checked enum struct use as return input account callee pda require prove invariant ensures let var if else end invoke accept signer mut owned token token2022 mint2022 clockvar transfer_checked transfer_fee_checked'.split()

def completions(text, prefix):
    match = re.search(r'(\w+(?:\.\w+)*)\.\w*$', prefix)
    if match:
        parts = match[1].split('.')
        root = parts.pop(0)
        types, fields, members = {}, set(), {}
        for row in text.splitlines():
            words = row.split('#')[0].split()
            if words[:1]==['checked']:words=words[1:]
            if words[:2]==['enum',root]:return sorted(words[2:])
            if len(words)<2:continue
            if words[0]=='struct':
                name,_,param=words[1].rstrip('>').partition('<')
                types[name]=(param,words[2:])
            if words[:2]==['account',root]:
                fields.update(META)
                if {'token','token2022'} & set(words):fields.update(TOKEN_FIELDS)
                if 'clockvar' in words:fields.update(['slot','unix_timestamp'])
                if 'mint2022' in words:fields.update(['supply','decimals'])
                members=dict(w.split(':',1) for w in words[2:] if ':' in w)
            if words[0]=='input':
                for w in words[1:]:
                    if w.startswith(root+':'):members['']=w.split(':',1)[1]
        for key in ['']+parts:
            if key:fields.clear()
            if key not in members:
                if key:return []
                continue
            name,_,arg=members[key].rstrip('>').partition('<')
            param,items=types.get(name,('',[]))
            members={}
            for item in items:
                field,_,kind=item.partition(':')
                members[field]=arg if kind==param else kind
        return sorted(fields | set(members))
    return sorted(set(KEYWORDS + re.findall(r'^\s*(?:account|callee|let|var|fn|error|struct|enum|checked enum|type)\s+(\w+)',text,re.M)
                      +re.findall(r'\b(\w+)\s*:',text)))

def diagnostics(text):
    try:
        if len(text)>65536: raise ValueError('editor source limit exceeded')
        Compiler(Program(encode(text))).build()
        return []
    except Exception as exc:
        m=re.search(r'line (\d+)',str(exc))
        line=max(0,min(text.count('\n'),int(m[1])-1 if m else 0))
        point=dict(line=line,character=0)
        return [dict(range=dict(start=point,end=point),severity=1,source='rootbit',message=str(exc))]

def serve(inp=None,out=None):
    inp=inp or sys.stdin.buffer
    out=out or sys.stdout.buffer
    docs={}
    def send(**msg):
        body=json.dumps(dict(jsonrpc='2.0',**msg)).encode()
        out.write(f'Content-Length: {len(body)}\r\n\r\n'.encode()+body)
        out.flush()
    while True:
        length=None
        while True:
            h=inp.readline(8192)
            if not h: return
            if not h.strip():break
            if h.lower().startswith(b'content-length:'):length=int(h.split(b':',1)[1])
        if length is None or not 0<length<=2**22:return
        msg=json.loads(inp.read(length))
        method=msg.get('method')
        p=msg.get('params') or {}
        doc=p.get('textDocument',{})
        uri=doc.get('uri')
        result=None
        if method=='initialize':
            result={'capabilities':{'textDocumentSync':1,'completionProvider':{'triggerCharacters':['.']}}}
        elif method=='exit':return
        elif method in ('textDocument/didOpen','textDocument/didChange','textDocument/didClose'):
            if method.endswith('didClose'):
                docs.pop(uri,None)
                issues=[]
            else:
                docs[uri]=doc['text'] if 'text' in doc else p['contentChanges'][-1]['text']
                issues=diagnostics(docs[uri])
            send(method='textDocument/publishDiagnostics',params=dict(uri=uri,version=doc.get('version'),diagnostics=issues))
        elif method=='textDocument/completion':
            text=docs.get(uri,'')
            pos=p['position']
            lines=text.split('\n')
            line=lines[pos['line']] if 0<=pos['line']<len(lines) else ''
            prefix=line.encode('utf-16-le')[:2*pos['character']].decode('utf-16-le','ignore')
            result=[{'label':k} for k in completions(text,prefix)]
        elif method!='shutdown' and 'id' in msg:
            send(id=msg['id'],error=dict(code=-32601,message='Unsupported method'))
            continue
        if 'id' in msg:send(id=msg['id'],result=result)
