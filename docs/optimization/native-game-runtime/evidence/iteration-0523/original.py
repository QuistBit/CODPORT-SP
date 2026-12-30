from pathlib import Path
import hashlib,json
ev=Path('docs/optimization/native-game-runtime/evidence')
source=ev/'iteration-0517/original.py'
src=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
exec(src.decode().split('\nrows=[]')[0])
w=Path('build/native-game-runtime/iteration-0523')
from unicorn.x86_const import UC_X86_REG_EBP as BP
for i,name,record,entry in [(2,'startfiring',0x2008a9a0,0x20033290),(3,'stopfiring',0x2008a9a8,0x20033300),
                           (7,'isfiringturret',0x2008aab0,0x20032200),(11,'maketurretunusable',0x2008a9e8,0x200337c0),
                           (12,'maketurretusable',0x2008a9e0,0x20033750)]:
    tag,pc=vec(record,2)
    assert rd(tag,24).split(b'\0')[0].decode('ascii')==name and entry==pc
    methods[i]=[name,pc]
assert rd(0x200238a3,3)==b'\xc7\x47\x08' and get(0x200238a6)==0x1003
events=[]
def observe(uc,pc,n,u):
    if pc==0x20022f80:events.append('next');ret(1)
    if pc==0x20020a20:events.append('event')
for pc in [0x20022f80,0x20020a20]:m.hook_add(UC_HOOK_CODE,observe,begin=pc,end=pc)
def check(k,argument=0,invalid='',extra=0):
    global calls,stores,errors,reply
    calls=[];stores=[];errors=[];reply=[]
    for j in range(len(strings)):w16(pool+(16+j*4)*8,50)
    # The number is not itself the script object's lifetime.
    receiver={'receiver':147,'class':0x10091}.get(invalid,145)
    if invalid=='nonobject':put(ent(145)+0x114,0)
    if k==1:put(var,16+argument*4,1)
    else:put(var,777,5)
    put(0xa6cf90,var);put(0xa6cef8,int(k==1)+extra);put(0xa6cfd4,0);put(0xa6cf94,0);put(0xa6cfd8,0)
    put(0xa68e68,var+0x400);put(var+8,0,0);put(var-8,777,5)
    before=state();s=get(obj+4);private=rd(obj,160);body=rd(ent(145),712);events.clear()
    go(methods[k][1],receiver)
    assert not events and get(obj+4)==s and rd(ent(145),712)==body
    a=before[1];b={1:(a&~3)|modes[argument],2:a|4,3:a&~4,7:a,11:a&~0x1000,12:a|0x1000}[k]
    if invalid:
        assert errors==['receiver' if invalid=='class' else 'method'] and not stores,(invalid,errors)
        b=a
    elif k==7:
        assert not errors and not stores and calls==['46A560']
        top=get(0xa6cf90)
        assert get(top+4)==5 and get(top)==int(s!=0),(s,get(top),get(top+4))
        reply=[get(top)]
    else:
        assert not errors and len(stores)==1 and stores[0][1:]==[8,b],(k,stores,calls)
        assert calls==(['469EB0'] if k==1 else [])
    assert rd(obj,160)==private[:8]+struct.pack('<I',b)+private[12:]
    assert state()==[before[0],b,*before[2:]]
    return dict(method=k,argument=argument,receiver=receiver,occupied=get(ent(145)+0xf8) if get(ent(145)+0xf8)!=2047 else -1,
        state=s,before=before,after=state(),invalid=invalid,extra=extra,calls=calls,stores=stores,errors=errors,result=reply)
def setup(word,s,occupied=-1):
    install(-1,occupied,word&3,146,147,17050)
    put(obj,1,s,word)
rows=[];chains=[];consumers=[]
for s in (0,1,2):
    for j,word in enumerate([0x1003,0x102,0x5cc,0xfffd1fbd]):
        setup(word,s,144 if j%2 else -1)
        first=len(rows)
        for k,value in [(7,0),(2,0),(2,0),(1,j),(7,0),(11,0),(11,0),(1,(j+1)%4),(3,0),(3,0),(7,0),(12,0),(12,0)]:
            rows.append(check(k,value,extra=int((len(rows)-first)%3==1)))
        chains.append([first,len(rows)])
for k in (2,3,7,11,12):
    for bad in ('receiver','nonobject','class'):
        setup(0x1003,0)
        rows.append(check(k,invalid=bad))
    setup(0x1003,0);rows.append(check(k,extra=1))
for k in (2,3,11,12):
    for occupied in (-1,144):
        for word in (0x03,0x1007):
            setup(word,1,occupied)
            prior=check(k);flags=prior['after'][1]
            # State consumer reads bit 2 and forwards it to the shared update.
            put(obj+0x54,0x42c80000)
            m.reg_write(SP,stack);put(stack,end);m.reg_write(SI,obj);m.reg_write(BP,ent(145))
            m.emu_start(0x200224dc,0x20021940,count=85)
            assert m.reg_read(PC)==0x20021940 and m.reg_read(AX)==ent(145) and m.reg_read(CX)==ent(146)
            request=arg(1);assert request==((flags>>2)&1)
            # Only the later geometry predicate is stubbed for this decision.
            p=actor+0x9000;put(ent(0)+0x104,p);put(p+0x34,0);put(p+0x54,0)
            m.mem_write(ent(145)+0x129,b'\x01');events.clear()
            m.reg_write(AX,ent(0));m.reg_write(CX,ent(145))
            go(0x20023190)
            allowed=m.reg_read(AX)
            assert allowed==int(bool(flags&0x1000) and occupied<0)
            assert events==(['next'] if allowed else [])
            consumers.append(dict(initial=word,method=k,flags=flags,occupied=occupied,request=request,eligible=allowed))
summary=dict(methods=len(rows),errors=sum(bool(x['errors']) for x in rows),stores=sum(len(x['stores']) for x in rows),
             effective=sum(x['before']!=x['after'] for x in rows),reads=sum(bool(x['result']) for x in rows),
             chains=len(chains),consumers=len(consumers))
print(summary)
save('ORIGINAL.json',dict(game=sha(game),engine=sha(image),api=sha(api),methods=methods,strings=strings,summary=summary,rows=rows,chains=chains,consumers=consumers,
    controlled=['object class, slot, state and occupancy, target and active owner','string IDs and VM parameters',
                'later controller starts within branch at 200224DC through 20021940 entry only',
                'player context and positive geometry at 20022F80 only for 20023190 predicate']))
