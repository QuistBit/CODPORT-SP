"""E0467. Supplied GAME, synthetic Actor cases and the deferred branch inside Think."""
from pathlib import Path
import hashlib,json,sys
from unicorn.x86_const import UC_X86_REG_EDI as DI, UC_X86_REG_EBX as BX
ev=Path('docs/optimization/native-game-runtime/evidence')
p=ev/'iteration-0461/original.py'
src=p.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][p.name]['sha256']
source=src.decode().split('    cases.append(r)')[0]+'    cases.append(r)\n'
source=source.replace('table=load_table()',"""table=prior('iteration-0461','REFERENCE.json')['table']""")
exec(source)
out=Path('build/native-game-runtime/iteration-0465')
assert hashlib.sha256(raw).hexdigest()==prior('iteration-0461','REFERENCE.json')['game']
row=[u(image,0x899f4+i*4) for i in range(5)]
assert row[1:]==[0xcc,0,0,0] and z(row[0])=='allowdeath'
def callsite(pc):
    assert image[pc-0x20000000]==232
    return pc+5+struct.unpack_from('<i',image,pc+1-0x20000000)[0]
assert callsite(0x2001e38f)==0x200182f0
assert callsite(0x2004e73b)==0x20018800
original_service=service
late=False
def service(m,pc,size,user):
    if late and pc==0x20018800:
        s=m.reg_read(SP)
        assert [get(s+4*k) for k in range(10)]==[0x2004e740,ent,0,0,0,ent+0xe0,health+1,0,0,2]
        flow.append('deferred_apply')
        return
    if late and pc==0x2004e950:
        flow.append('deferred_handler')
        return
    return original_service(m,pc,size,user)
observed=[]
def compare(name,protect,after,life,at,allow=0,live=0):
    global late,health
    late=False
    run(name,300,current=2,pending=protect,life=life,allow=allow)
    initial=r['prevented']
    assert initial==int(not allow and any(x in (9,11) for x in protect))
    start=len(flow);before=len(events)
    if allow:
        assert not initial and r['after'][0]==-999 and r['after'][1]==1200
        observed.append(dict(name=name,initial=initial,allow=allow,take=1200))
        return
    assert initial==1 and r['after'][0]==1
    assert before==int(life>1)
    if before:assert events[0][1][1]==['amount',life-1]
    # The next decision is sampled directly, without simulating intervening AI.
    ints(actor+0xa4,*after);ints(actor+0xbc,len(after)-1);ints(actor+0xcc,live)
    ints(ent+0x1d8,at);health=at
    m.reg_write(BX,actor);m.reg_write(DI,ent);m.reg_write(SP,stack)
    late=True
    m.emu_start(0x2004e6e8,0x2004e743,count=30000)
    assert m.reg_read(IP)==0x2004e743 and m.reg_read(SP)==stack
    later=flow[start:]
    data=[(e[0],e[1],e[2][0]) for e in events[before:]]
    if any(x in (9,11) for x in after):
        assert not later and not data and state()[0]==health
    else:
        assert later.count('deferred_apply')==1 and 'deferred_handler' in later
        assert data==[('damage',[['entity',2046],['amount',4*(health+1)]],health-4*(health+1)),
                      ('death',[['entity',2046]],max(-999,health-4*(health+1)))]
    assert field(0xd0)==1
    observed.append(dict(name=name,initial=initial,allow=allow,first=life-1,after=list(after),live=live,
                         health=health,events=data,flow=later,flag=field(0xd0),end=state()))
compare('base9',(9,),(9,),1,1)
compare('middle11',(2,11,7),(2,11,7),100,1)
compare('changed9',(2,11),(2,9),100,1,live=1)
compare('changed11',(2,9),(11,),100,17,live=1)
compare('released9',(2,9),(2,),100,1)
compare('released11',(2,11),(2,),1,25)
compare('allow_after',(9,),(2,),1,100,live=-1)
compare('allow_negative',(2,9),(2,),100,1,allow=-1)
compare('allow_nonbool',(2,11),(2,),100,1,allow=2)
print([(c['name'],c.get('flow'),c.get('end')) for c in observed])
(out/'REFERENCE.json').write_bytes((json.dumps(dict(game=hashlib.sha256(raw).hexdigest(),row=row,
      table_call='2001e38f',entry='2004e6e8',stop='2004e743',cases=observed),indent=2)+'\n').encode())
