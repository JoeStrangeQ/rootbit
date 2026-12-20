"""Lower one checked workload description to native, independently compiled sources."""
import ast
from pathlib import Path
import sys

here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root))
from rb import ir
from rb.language import Program

body=Program(ir.encode((here.parent/'full.root').read_text())).body[:-1]
args='op a b c d e f g h i'.split()
fields='status p q r s t'.split()
symbols={ast.Add:'+',ast.Sub:'-',ast.Mult:'*',ast.Div:'/',ast.Mod:'%',ast.Lt:'<',ast.Gt:'>',ast.Eq:'==',ast.LtE:'<=',ast.GtE:'>='}
ops={'+':'add','-':'sub','*':'mul','/':'div','%':'rem'}

def expr(n,lang):
    sub=lambda x:expr(x,lang)
    if isinstance(n,ast.Constant):return str(n.value)+dict(rs='u64',c='ULL',ts='n',lean='')[lang]
    if isinstance(n,ast.Name):return 'v_'+n.id
    if isinstance(n,ast.Call):
        v=list(map(sub,n.args))
        name=n.func.id
        if lang=='ts':
            if name=='pow_scaled':return 'power('+','.join(v)+')'
            call=('mulDiv' if name=='muldiv' else 'mulDivCeil')+'('+','.join(v)+')'
            return '('+call+'-1n)' if name=='muldiv_strict' else call
        if lang=='lean':
            f=dict(muldiv='mulDiv64',muldiv_up='mulDiv64Ceil',muldiv_strict='strictRatio',pow_scaled='power')[name]
            return '(← '+f+' '+' '.join(v)+')'
        return name+'('+','.join(v)+')'+('?' if lang=='rs' else '')
    if isinstance(n,ast.Compare):
        op=symbols[type(n.ops[0])]
        if lang=='ts' and op=='==':op='==='
        return '('+sub(n.left)+' '+op+' '+sub(n.comparators[0])+')'
    a,b=sub(n.left),sub(n.right)
    op=symbols[type(n.op)]
    if lang=='rs':return f'{a}.checked_{ops[op]}({b})?'
    if lang=='c':return f'{ops[op]}({a},{b})'
    if lang=='lean' and op in '+-*':
        return f'(← checked{ops[op].title()}64 {a} {b})'
    return f'({a} {op} {b})'

def statements(lang):
    indent=1
    lines=[]
    for _,row in body:
        h=row[0]
        if h in ('else','end'):indent-=1
        if h in ('require','if'):
            e=expr(row[1],lang)
            if h=='if':line='if '+e+(' then' if lang=='lean' else ' {')
            else:line=dict(rs=f'if !{e} {{return None;}}',ts=f'require({e},"domain");',c=f'if (!{e}) return 1;',lean='need '+e)[lang]
        elif h in ('else','end'):
            line=('else' if h=='else' else '') if lang=='lean' else ('} else {' if h=='else' else '}')
        else:
            decl=h in ('var','let')
            key='v_'+(row[1] if decl else h)
            if h=='out':key='res_'+row[2]
            prefix=''
            if decl or (h=='out' and indent==1):
                mut=h!='let'
                prefix=dict(rs='let mut ' if mut else 'let ',c='U ',ts='let ' if mut else 'const ',lean='let mut ' if mut else 'let ')[lang]
            e=expr(row[-1],lang)
            if lang=='lean':
                line=prefix+key+(' : UInt64' if prefix else '')+' := '+e
            else:line=prefix+key+(': u64' if lang=='ts' and prefix else '')+' = '+e+';'
        if line:lines.append('  '*indent+line)
        if h in ('if','else'):indent+=1
    assert indent==1
    return '\n'.join(lines)

def rust(folder):
    templ=root/'suite/src/templates'
    code=(here/'ratio.rs').read_text()+'\nfn evaluate('+','.join('v_'+k+':u64' for k in args)+')->Option<[u64;6]>{\n'+statements('rs')+'\nSome(['+','.join('res_'+f for f in fields)+'])\n}\n'
    (folder/'math.rs').write_text(code)
    for imp in ('anchor','rust','pinocchio','quasar'):
        s=(templ/(imp+'.rs')).read_text()
        if imp=='rust':
            s=s[:s.index('    if load')]+'''    if load(0)!=1 || *p.add(10)!=1 || load(88)!=48 || load(10392)!=80{return 1}
    for i in 0..4 {if load(48+8*i)!=load(10480+8*i){return 2}}
    if let Some(words)=evaluate('''+','.join(f'load({10400+i*8})' for i in range(10))+'''){
        for (i,x) in words.iter().enumerate(){p.add(96+8*i).cast::<u64>().write(*x);}
        0
    } else {3}
}
'''
        elif imp=='quasar':
            s=s.replace('pub value:u64',','.join('pub '+k+':u64' for k in fields))
            s=s[:s.index('op:u64')]+','.join(k+':u64' for k in args)+''')->Result<(),ProgramError>{
let ['''+','.join(fields)+']=evaluate('+','.join(args)+''').ok_or(ProgramError::Custom(1))?;
ctx.accounts.cell.set_inner(CellInner{'''+','.join(fields)+'''});
Ok(())
}
}
'''
        else:
            s=s.replace('!=33 || d[0]!=1','!=80').replace('!=16','!=56' if imp=='anchor' else '!=48')
            s=s.replace('pub value:u64','pub value:[u64;6]')
            call='evaluate('+','.join(f'read({i*8})' for i in range(10))+')'
            if imp=='anchor':s=s[:s.index('ctx.cell.value=evaluate')]+'ctx.cell.value='+call+'.ok_or(ProgramError::Custom(2))?;\n    ctx.exit(pid)?; Ok(())\n}\n'
            else:s=s[:s.index('    if state')]+'''    let read=|i:usize|u64::from_le_bytes(d[i..i+8].try_into().unwrap());
    let words='''+call+'''.ok_or(Custom(4))?;
    for (i,x) in words.iter().enumerate(){state[8*i..8*i+8].copy_from_slice(&x.to_le_bytes());}
    Ok(())
}
'''
        (folder/(imp+'.rs')).write_text(s)

if __name__=='__main__':
    dest=Path(sys.argv[1])
    dest.mkdir(parents=True,exist_ok=True)
    rust(dest)
