from pathlib import Path
import hashlib,json
ev=Path('docs/optimization/native-game-runtime/evidence')
source=ev/'iteration-0517/original.py'
src=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
exec(src.decode().split('\nrows=[]')[0])
w=Path('build/native-game-runtime/iteration-0525')

from unicorn.x86_const import UC_X86_REG_EBP as BP
name,fn=vec(0x2008a9d8,2)
assert (rd(name,14),fn)==(b'setturretteam\x00',0x20033680) and get(0x200e994c)==0x469f50
tls=actor+0x20000;locale=tls+0x4000
put(tls+0x64,locale);put(0x2009f0bc,locale);put(locale+20,0)
def more(uc,pc,n,u):
    if pc==0x20076ccd:ret(tls)
    elif pc in (0x469f50,0x200336b9,0x20081d40):calls.append('%X'%pc)
for pc in (0x20076ccd,0x469f50,0x200336b9,0x20081d40):m.hook_add(UC_HOOK_CODE,more,begin=pc,end=pc)
def entry(label,kind=1,n=1,used=1,receiver=145,prior=3):
    global calls,stores,errors,reply
    calls=[];stores=[];errors=[];reply=[]
    install(-1,144,3,146,147)
    if not used:put(ent(145)+0x114,0)
    put(obj+0x7c,prior)
    if kind==1:
        w16(pool+80*8,50);m.mem_write(pool+80*8+4,label.encode()+b'\0')
    put(var,80 if kind in (1,2) else 0,kind)
    if kind==2:w16(pool+80*8,50);m.mem_write(pool+80*8+4,b'axis\0')
    put(0xa6cf90,var);put(0xa6cef8,n);put(0xa6cfd4,0);put(0xa6cf94,0);put(0xa6cfd8,0)
    put(0xa68e68,var+0x400);put(var+8,0,0);put(var-8,777,5)
    body=rd(ent(145),712);record=rd(obj,160);stores=[]
    go(fn,receiver)
    assert rd(ent(145),712)==body
    assert rd(obj,124)==record[:124] and rd(obj+128,32)==record[128:]
    return label,calls,stores,errors,get(obj+0x7c)

from unicorn.x86_const import UC_X86_REG_EBX as BX
# Execute the actual constructor prefix ending immediately before unrelated
# body writes. The zero initializer is the input from the preceding block.
stores=[];calls=[];errors=[];reply=[]
m.reg_write(DI,obj);m.reg_write(BX,0)
m.emu_start(0x200238a3,0x200238bc,count=32)
assert m.reg_read(PC)==0x200238bc
initial=[get(obj+k)for k in (8,4,0x78,0x7c)]
assert initial==[4099,0,4294967295,3]
assert [s[1] for s in stores]==[8,4,120,124]
rows=[]
def run(label,prior=3,n=1,kind=1,used=1,receiver=145):
    _,trace,mods,reason,after=entry(label,kind,n,used,receiver,prior)
    assert trace[:2]==['469F50','469EB0']
    key=label.lower()
    outcome=1 if key=='axis' else 2 if key=='allies' else 0
    failed=('value' if kind in (0,2) or not n else 'receiver' if receiver>=2048 else
        'method' if not used or receiver!=145 or not outcome else '')
    attempts=0 if failed in ('value','receiver') or not used or receiver!=145 else 1 if outcome==1 else 2
    assert trace[2:]==([] if failed in ('value','receiver') else ['200336B9']+['20081D40']*attempts)
    assert (reason,mods,after)==(([failed],[],prior) if failed else ([],[[3+attempts,124,outcome]],outcome))
    rows.append(dict(text=label,tag=kind,argc=n,prior=prior,after=after,used=used,receiver=receiver,
        error=failed,order=trace,stores=mods))
from itertools import product
for label in ['axis','allies']:
    for k,chars in enumerate(product(*[(c,c.upper())for c in label])):
        run(''.join(chars),k%3+1,1+(k%2))
for k in ('','unknown','allied','neutral','none','axis ',' Axis','xaxis','alliEs1','x'*64):
    run(k)
for k in (0,2):run('axis',kind=k)
run('axis',n=0)
for k in ('axis','neutral'):
    run(k,used=0);run(k,receiver=147);run(k,receiver=0x10091)
run('axis',kind=0,receiver=0x10091)
run('axis',n=0,used=0)
# A numeric getter uses native formatting. Intercept the formatter only,
# with a given digit string, and retain the actual conversion and error.
def num(uc,pc,n,u):
    calls.append('%X'%pc);w16(pool+120*8,50);m.mem_write(pool+120*8+4,b'0\0');ret(120)
for addr in (0x45d6a0,0x45d620):m.hook_add(UC_HOOK_CODE,num,begin=addr,end=addr)
numbers=[]
for k in (4,5):
    _,trace,mods,reason,after=entry('',kind=k)
    assert reason==['method'] and trace==['469F50','469EB0',('45D620' if k==4 else '45D6A0'),'200336B9','20081D40','20081D40']
    assert after==3 and not mods and get(var+4)==1 and u16(var)==120
    numbers.append(dict(tag=k,order=trace,error=reason[0],stored=False))

from unicorn.x86_const import UC_X86_REG_EAX as R_AX
from unicorn import UC_HOOK_MEM_READ
arena=actor+0x10000
def edge(uc,pc,n,u):
    if pc==0x20073d90:mask.append(m.reg_read(SI))
    if pc==0x20073dd0:mask.append(m.reg_read(DI))
    if pc==0x200219c0:
        slot=arg(1)
        hits.append((slot-arena-0x2000)//712)
        put(arg(2),0x3f800000)
        ret(visible)
for pc in [0x20073d90,0x20073dd0,0x200219c0]:
    m.hook_add(UC_HOOK_CODE,edge,begin=pc,end=pc)
def reads(uc,ty,address,size,value,u):
    if (address-arena)%96==92:walk.append((address-arena)//96)
m.hook_add(UC_HOOK_MEM_READ,reads,begin=arena,end=arena+36*96-1)
def cursor(team,start,hide=0,busy=0,empty=0,keep=0):
    global mask,hits,walk,visible,stores
    # The command and the controller execute on the same record.
    if team!=3:
        result=entry(('','aXiS','aLLies')[team],prior=2 if team==1 else 1)
        assert not result[3] and result[4]==team
    else:
        install(-1,144,3,146,147)
        put(obj+0x7c,3)
    put(0x202db238,arena)
    teams=[0,1,2,1,2,2,1,2,0]
    for j in range(36):
        put(arena+96*j,arena+0x2000+712*j,teams[j%9])
        put(arena+96*j+48,busy)
        put(arena+96*j+92,0xffffffff if j in (0,1,4,8) or empty else j)
    if keep:
        put(ent(147)+0x10c,arena+96*3);put(obj+36,17050-keep)
    put(obj+0x78,start&0xffffffff)
    mask=[];hits=[];walk=[];stores=[];visible=int(not hide)
    go(0x20021b20,ent(145))
    found=m.reg_read(R_AX)
    index=get(obj+0x78);slot=(found-arena)//96 if found else -1
    return mask,hits,walk,stores,slot,index if index!=0xffffffff else -1

observations=[]
for team in (1,2,3):
    for start in (-1,1,2,3,7,33,34,35):
        for hide,busy,empty,keep in ((0,0,0,0),(1,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,4000)):
            bits,checks,visited,writes,got,after=cursor(team,start,hide,busy,empty,keep)
            if keep:
                assert not bits and not checks and not visited and not writes and got==3 and after==start
            else:
                wanted=(0,2,1,0)[team]
                assert bits==[1<<wanted]
                selected=-1
                expected=[]
                for j in range(start+1,36):
                    expected.append(j)
                    if not empty and j not in (0,1,4,8) and (0,1,2,1,2,2,1,2,0)[j%9]==wanted:
                        selected=j;break
                assert visited==expected and after==selected
                assert got==(-1 if hide or busy else selected)
                assert checks==([] if selected<0 or busy else [selected])
                assert len(writes)==1 and writes[0][1:]==[120,after&0xffffffff]
            observations.append(dict(team=team,start=start,refuse=hide,busy=busy,empty=empty,keep=keep,
                mask=bits,positions=visited,checks=checks,chosen=got,after=after))
summary=dict(methods=len(rows),writes=sum(len(x['stores']) for x in rows),changed=sum(x['prior']!=x['after'] for x in rows),
    errors=sum(bool(x['error']) for x in rows),digits=len(numbers),consumers=len(observations),
    visits=sum(len(x['positions']) for x in observations),gates=sum(len(x['checks']) for x in observations),
    current=sum(bool(x['keep']) for x in observations))
out=dict(game=sha(game),engine=sha(image),api=sha(api),initial=initial,rows=rows,numbers=numbers,
    observations=observations,summary=summary,controlled=['local CRT thread and default C locale, numeric formatting and error output',
      'owner links and script parameters, current time, default constructor prefix with EBX zero',
      '36 sentient allocation signs and teams, +30 blocker, controlled response at GAME 200219C0'])
print(summary)
save('ORIGINAL.json',out)
