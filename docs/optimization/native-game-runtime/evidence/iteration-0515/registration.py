from pathlib import Path
w=Path('build/native-game-runtime/iteration-0515')
p=Path(__file__).with_name('original.py')
t=p.read_text(encoding="utf-8-sig").split('def trace(')[0]
exec(t)
expected=json.loads((w/'ORIGINAL.json').read_bytes())
assert [expected[k] for k in ('game','engine','api')]==list(map(sha,(game,image,api)))
tablebase=heap+0x800000
def trace(uc,pc,size,u):
    if pc==0x20076ccd:ret(tls)
    if pc==fictitious:
        event=arg(1);slot=arg(2)-0x35f
        assert 1<=slot<=15
        cell=tablebase+slot*128
        if event==47:
            reads.append(slot);ret(cell)
        elif event==45:
            value=rd(arg(3),128).split(b'\0')[0]
            m.mem_write(cell,value+b'\0')
            writes.append(slot);ret()
        else:raise AssertionError(event)
    if pc==0x2001d080:stop('full')
    if pc==0x46a960:stop('method')
m.hook_add(UC_HOOK_CODE,trace)
def once(name,gate=1):
    global errors,reads,writes
    errors=[];reads=[];writes=[]
    put(0x202db248,gate)
    put(0xa6cf90,var);put(0xa6cef8,1);put(0xa6cfd4,0);put(0xa6cf94,0);put(0xa6cfd8,0)
    put(0xa68e68,var+0x400);put(var,17,1)
    w16(pool+17*8,10);m.mem_write(pool+17*8+4,name.encode()+b'\0')
    go(0x200354b0)
    return dict(name=name,gate=gate,reads=reads,writes=writes,errors=errors)
def group(names):
    m.mem_write(tablebase,bytes(16*128))
    return [once(n)for n in names]
a=group(['first','Effect','EFFECT'])
b=group(['first']+['name%d'%i for i in range(2,15)]+['Effect','EFFECT'])
c=[once('full'),once(''),once('first',0)]
assert [sum(len(x['reads'])for x in t)for t in [a,b]]==[5,135]
assert [sum(len(x['writes'])for x in t)for t in [a,b]]==[2,15]
assert c[0]['errors']==['full'] and len(c[0]['reads'])==15 and not c[0]['writes']
assert not c[1]['errors'] and not c[1]['reads'] and not c[1]['writes']
assert c[2]['errors']==['method'] and not c[2]['reads']
save('REGISTRATION.json',dict(game=sha(game),entry='200354B0',register='20044760',ordinary=a,last=b,controls=c,
      controlled=['initialization flag','script string','C locale TLS','configstring store','terminal diagnostics']))
print('5+2', '135+15',len(c))
