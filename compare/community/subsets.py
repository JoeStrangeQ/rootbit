"""Produce restricted builds without changing any finance formulas."""
from pathlib import Path
import sys

def split(source):
    lines=source.splitlines()
    def between(start,stop):
        i=lines.index(start)
        j=lines.index(stop,i+1)
        assert lines[j-1]=='else'
        return lines[i:j-1]
    header=lines[:11]
    assert header[3:5]==['require op >= 1','require op <= 14']
    def make(lo,hi,body):
        prefix=header[:3]+[f'require op >= {lo}', f'require op <= {hi}']+header[5:]
        return '\n'.join(prefix+body+['accept',''])
    wallet=between('if op == 1','if op == 2')
    claim=between('if op == 2','if op <= 4')
    priority=between('if op == 13','if op == 1')
    tail=lines[lines.index('if op == 9'):-1]
    assert tail[-12:]==['end']*12
    return {'wide':make(1,2,wallet+['else']+claim[1:]+['end']),
            'six':make(9,14,priority+['else']+tail[:-7])}

if __name__=='__main__':
    for group,src in split(Path('compare/full.root').read_text()).items():
        (Path(sys.argv[1])/f'{group}.root').write_text(src)
