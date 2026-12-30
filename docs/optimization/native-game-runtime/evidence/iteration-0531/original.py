from pathlib import Path
import hashlib,json
ev=Path('docs/optimization/native-game-runtime/evidence')
source=ev/'iteration-0512/original.py'
src=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
exec(src.decode().split('events={')[0])
w=Path('build/native-game-runtime/iteration-0531')
method=get(0x2008aa4c)
assert method==0x200375a0 and rd(get(0x2008aa48),12)==b'getanimtime\0'
assert get(0x55b584)==0 and get(0x200e99f4)==0x46aa40
assert [get(0x44b310+i*4)for i in [0x6a,0x75]]==[0x44ad8a,0x44af46]
events={0x20044860:'tree',0x469bb0:'anim',0x44ad8a:'can',0x47e0e0:'timed',0x44af46:'get',0x47cb30:'phase',0x46a5a0:'push'}
faults={0x20036c0e:'missing tree',0x469c0d:'wrong tree',0x469c40:'wrong type',0x469c82:'missing arg',0x46a960:'no tree',0x46aa40:'untimed',0x46aa90:'receiver',0x440940:'value',0x462ec0:'value'}
def watch(cpu,pc,length,data):
    p=m.reg_read(SP)
    if p<heap:return
    if pc==dispatch:
        assert arg(1) in (0x6a,0x75)
        row['calls'].append(vec(p+4,3))
        put(p-8,finish,p+4);m.reg_write(SP,p-8);m.reg_write(PC,0x44a2f0)
    elif pc==finish:
        m.reg_write(SP,p+4);ret(m.reg_read(AX))
    elif pc in faults:
        row['error']=faults[pc];row['fault']=vec(p+4,2) if pc==0x46aa40 else []
        m.reg_write(PC,end)
    else:
        row['order'].append(events[pc])
for pc in [dispatch,finish,*events,*faults]:m.hook_add(UC_HOOK_CODE,watch,begin=pc,end=pc)
def case(typ=11,n=3,live=1,phase=0x3e800000,k=1,receiver=144,kind=11,title=17,tree=TREE,reverse=False,flags=None,bank=1):
    global row
    r=init(reverse)
    key=r.order[n]
    put(0xa8f648,bank)
    put(0x8d84c8+4*(bank*128+17),DEFS)
    put(0x8d84c8+4*(bank*128+18),DEFS+0x100)
    put(entity,typ);w16(entity+6,slot)
    put(0x202dfcf0+3*4,tree if typ==11 else 0)
    put(0x202dfd70+7*32,tree if typ==13 else 0,slot)
    put(entity+0x2c0,tree if typ not in (11,13) else 0)
    put(0xa6cf90,var);put(0xa6cef8,k);put(0xa6cfd4,0);put(0xa6cf94,0);put(0xa6cfd8,0);put(0xa68e68,var+0x1000)
    put(var,(title<<16)|key,kind,0,0)
    put(var-16,4,5,8,5)
    w16(TREE+8+2*key,live)
    if flags!=None:w16(DEFS+12+key*8,flags)
    if live:
        w16(POOL+68*live,key)
        put(POOL+68*live+12,0x3f200000)
        put(POOL+68*live+40,phase)
    row=dict(type=typ,node=n,bank=bank,index=key,children=u16(DEFS+8+key*8),flags=u16(DEFS+12+key*8),args=k,live=live,order=[],calls=[],error=None)
    def stamp():return sha(rd(TREE,0x4000)+rd(POOL-16,68*40))
    before=stamp()
    go(method,receiver)
    assert stamp()==before
    if not row['error']:
        dest=get(0xa6cf90)
        assert get(dest+4)==4 and get(0xa6cef8)==0 and get(0xa6cfd4)==1 and dest==var+8*(1-k)
        row['value']=get(dest)
    return row

def validate(a):
    assert a['order'][:4]==['tree','anim','can','timed']
    assert a['calls'][0]==[106,17,a['index']]
    if a['children'] and not a['flags']&3:
        assert a['error']=='untimed'and a['fault']==[0,0x20091494] and len(a['calls'])==1 and len(a['order'])==4
        return
    assert a['order'][4:]==['get','phase','push']and a['calls'][1:]==[[117,TREE,a['index']]]and not a['error']
    assert a['value']==(a['input'] if a['bank'] else 0x3f200000)if a['live'] else a['value']==0
rows=[]
def sample(phase=0x3e800000,**args):
    a=case(phase=phase,**args)
    a['input']=phase
    validate(a);rows.append(a)
for rev,k,n,(slotid,phase)in itertools.product((False,True),(1,3),range(10),enumerate((0,0,0x3f000000,0x3f800000))):
    sample(phase=phase,n=n,k=k,live=slotid,reverse=rev)
for flag in (0,1,2,3,4,5,6,7,8,0x80,0xff):
    for live in (0,7):sample(n=1,k=2,flags=flag,live=live)
for b in (0,1):
    for n in (1,9):
        for ph in (0,0x80000000,1,0x3effffff,0x3f000000,0x3f000001,0x3f7fffff,0x3f800000):
            sample(phase=ph,bank=b,n=n,live=19)
for typ in (13,3):
    for n in (0,1,4,6):
        for live in (0,2):sample(typ=typ,n=n,live=live)
bad=[]
for typ in (11,13,3):
    for control,problem in [(dict(tree=0),'missing tree'),(dict(k=0),'missing arg'),(dict(kind=5),'wrong type'),
                           (dict(title=18),'wrong tree'),(dict(receiver=2048),'receiver')]:
        a=case(typ=typ,**control)
        assert not a['calls'] and a['error']==problem
        bad.append(a)
summary=dict(rows=len(rows),errors=len(bad),untimed=sum(t['error']!=None for t in rows),
    live=sum(bool(t['live']) and 'value'in t for t in rows),absent=sum(not t['live']and 'value'in t for t in rows),
    client=sum(not t['bank']for t in rows),branch=sum(t['children']!=0 and 'value'in t for t in rows),
    extra=sum(t['args']>1 for t in rows),phase_reads=sum('phase'in t['order']for t in rows))
print(summary)
out=dict(game=sha(game),engine=sha(image),api=sha(api),method=method,fixture=sha(fixture),rows=rows,bad=bad,counts=summary,
    scope='Controlled entities, script bindings, sparse row indices and clock values. Original GAME entity tree choice, ENGINE GetAnim, dispatcher, 47E0E0, 47CB30 and AddFloat. Failures stop on the diagnostic branches. Client context 0 is an isolated control, not a CGAME frame.')
(w/'ORIGINAL.json').write_bytes((json.dumps(out,separators=(',',':'))+'\n').encode())
