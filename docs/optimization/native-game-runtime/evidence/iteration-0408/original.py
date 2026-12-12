"""Run supplied ENGINE animation catalog filtering, sizing and indexing with controlled symbol references."""
from pathlib import Path
src=Path('docs/optimization/native-game-runtime/evidence/iteration-0404/sizes.py').read_text(encoding="utf-8")
exec(src.split('def trace(')[0])
from unicorn.x86_const import UC_X86_REG_EDI as DI
work=work.parent/'iteration-0408'
def string(p):
    return bytes(m.mem_read(p,64)).split(b'\0')[0].decode('ascii')
assert string(0x556468)=='com_animCheck' and string(0x55b190)=='0'
assert [string(get(0x568838+4*n)) for n in range(3)]==['loopsync','nonloopsync','complete']
assert get(0x13f9dac)==0
def call(ip,*args,until=end):
    put(stack,end,*args)
    m.reg_write(SP,stack)
    try:m.emu_start(ip,until,count=500000)
    except Exception:
        print(hex(m.reg_read(IP)),hex(m.reg_read(SP)))
        raise
    assert m.reg_read(IP)==until,hex(m.reg_read(IP))
    return m.reg_read(AX)
def sym(name):
    name=name.lower()
    if name not in ids:
        i=len(ids)*10+10
        ids[name]=i
        m.mem_write(strings+i*8+4,name.encode()+b'\0')
    return ids[name]
def trace(cpu,ip,n,_):
    global cursor
    p=m.reg_read(SP)
    x=get(p+4)
    out=0
    if ip==0x43f840:
        assert x==0x8d82bc
        word=''
        while cursor<len(tokens):
            word=tokens[cursor]
            cursor+=1
            if word or not get(p+8):break
        else:put(x,0)
        m.mem_write(buf,word.encode()+b'\0')
        out=buf
    elif ip==0x51b1cd:out=int(chr(x&255).isalnum())
    elif ip==0x52ab6f:out=int(string(x)!=string(get(p+8)))
    elif ip in (0x45d340,0x45cfa0):out=sym(string(x))
    elif ip==0x45d530:pass
    elif ip==0x4254b0:
        if get(p)==0x455486:out=0x70019000
    elif ip==alloc:
        sizes.append(x)
        out=definition
    elif ip==0x455170:
        labels[x]=m.reg_read(DI)&65535
    else:raise ValueError((hex(ip),hex(get(p)),cursor))
    m.reg_write(AX,out)
    m.reg_write(IP,get(p))
    m.reg_write(SP,p+4)
for ip in (0x43f840,0x51b1cd,0x52ab6f,0x45d340,0x45cfa0,0x45d530,0x4254b0,alloc,0x455170,0x454680,0x45c460,0x42e660,0x46a9f0):
    m.hook_add(UC_HOOK_CODE,trace,begin=ip,end=ip)
strings,buf=0x70000000,0x70013000
slots=b''.join(struct.pack('<HH',n,0) for n in range(65536))
values=b''.join(struct.pack('<III',max(n-1,0),0,(n+1)&65535) for n in range(65536))
def pool():
    index=(call(0x45e8b0)-0x9a8e68)//12
    put(0x9a8e68+12*index,0,0x6f)
    return index
results={}
def run(label,lines,used,expected,check=0):
    global tokens,cursor,ids,labels,sizes
    ids={};labels={};sizes=[]
    m.mem_write(0x968e68,slots);m.mem_write(0x9a8e68,values)
    m.mem_write(strings,bytes(0x9000));m.mem_write(definition,bytes(4096))
    put(0x8d8bf8,strings);put(0x13f9dac,check)
    put(0x56d078,0x70012080);put(0x8d82bc,1)
    root=pool();refs=pool()
    tokens=[];cursor=0
    for line in lines:
        for token in line.split():
            tokens.append(token)
            if token[0].isalpha() and token not in ['loopsync','complete','nonloopsync']:sym(token)
        tokens.append('')
    ordinals={k:j+1 for j,k in enumerate(ids.values())}
    for idx in used:
        key=list(ids.values())[idx-1]
        assert call(0x45dfa0,refs,key)&65535
    assert call(0x4548c0,root,refs,1,0,0)&255==1
    put(0x8d88cc,root)
    m.reg_write(SI,0)
    call(0x455a77,*([0]*8+[alloc]),until=0x455add)
    count=get(definition+4)
    assert sizes==[8+count*8]
    put(stack+128,145,definition)
    assert call(0x44a2f0,stack+128)==count
    assert call(0x455270,root,refs,definition,1,0,0,0,0)==count
    order=[ordinals.get(labels[j],next((k for k in ('void','void_loop') if ids.get(k)==labels[j]),None)) for j in range(1,count)]
    parents=[get(definition+8+8*j)>>16 for j in range(count)]
    print(label,count,order,parents)
    assert order==expected and None not in order
    results[label]=dict(declared=len(ordinals),used=used,animCheck=check,order=order,parents=parents,count=count)
with zipfile.ZipFile(Path(sys.argv[1])/'main/pak5.pk3') as z:
    for name,pin in assets.items():
        if not name.endswith('.atr'):continue
        raw=z.read(name)
        assert hashlib.sha256(raw).hexdigest()==pin['sha256']
        lines=[l.split(b'//')[0].strip().decode() for l in raw.splitlines()]
        lines=[l for l in lines if l]
        n=len(lines)
        assert n==pin['flat_rows']
        run(name,lines,[1,n] if n>1 else [1],[n,1] if n>1 else [1])
        if n==15:
            run('empty',lines,[],['void'])
            run('single',lines,[3],[3])
            run('check',lines,[],list(range(n,0,-1)),1)
nested=['a','{','b','c','}','d','e','{','f','g','}']
run('branches',nested,[2,3,4,7],[5,4,1,7,3,2])
run('empty branch',nested,[1],[1,'void'])
run('empty sync',['a : loopsync','{','b','c','}'],[1],[1,'void_loop'])
run('complete',['a : complete','{','b','c','}'],[1],[1,3,2])
run('unused complete',['a : complete','{','b','c','}'],[2],[1,2])
lines=['anim%d'%n for n in range(35)]
for n in (31,32):run('bound%d'%n,lines,list(range(1,n+1)),list(range(n,0,-1)))
report=dict(engine=ref['ENGINE_SHA256'],controlled='Tokens, interned strings, symbol references, asset lookup, definition allocation and patch callback. No clip decode or full GSC compile.',cases=results)
(work/'ORIGINAL.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
