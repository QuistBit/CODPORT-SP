"""Lifecycle observations on supplied local binaries with controlled surroundings."""
from pathlib import Path
import sys,json,hashlib
from unicorn.x86_const import UC_X86_REG_EBX as BX
work436=Path('build/native-game-runtime/iteration-0436')
prev_evidence=Path('docs/optimization/native-game-runtime/evidence/iteration-0435')
pins=json.loads((prev_evidence/'WORLD.json').read_bytes())
for k,arg in zip(('game','engine'),sys.argv[1:3]):
    assert hashlib.sha256(Path(arg).read_bytes()).hexdigest()==pins[k]
exec((prev_evidence/'world.py').read_text(encoding="utf-8-sig").split('for target in (0,2,7):')[0])
getters=(prev_evidence/'methods.py').read_text(encoding='utf-8-sig').split('body2=r"""')[1].split('if player and argc>=3:')[0].replace('put(child+0x134,0x8000)','')
setup=setup.replace('if get(args)==66:', 'if get(args)==70:\n            return ret()\n        if get(args)==66:')
scope=dict(target=2,record=0,kind='tag',implicit=1,math=math,BX=BX)
sys.argv=inputs+['joined']
for code in (fixture,prefix,setup,getters):exec(code,scope)
sys.argv=inputs
body3=r"""
events=[];worlds=[];samples=bytearray()
time=0x202db258
put(time,150)
assert get(0x200a54e8)==0x20127420
def string(addr):
    return bytes(m.mem_read(addr,48)).split(b'\0')[0]
assert string(get(0x200a54ec))==b'bg_viewheight_standing'
assert string(0x20096798)==b'noclip' and string(0x20096794)==b'ufo'
default_height=int(string(get(0x200a54f0)))
assert default_height==60
put(0x2012742c,default_height)
put(0x202db220,client)
put(0x202db250,1)
put(child+0x118,1)
put(child+0x10c,aux)
put(aux,child)
put(aux+0x48,get(time))
put(client+0x7440,100)
put(0x20125650,aux+0x100)
put(aux+0x100,aux+0x140)
put(aux+0x140+0x70,0)
put(0x200e9a90,0x70016500)
def controls(cpu,ip,n,_):
    if ip==0x200454b7:
        worlds.append(read(reg(SP)+0x24,12))
        return
    events.append(ip)
    if ip==0x20014180:
        floats(get(reg(SP)+4),initial[:3])
        floats(reg(SP)+4+0x20,initial[3:])
        return ret()
    if ip in (0x20012a60,0x20045490,0x20012b4c,0x20014c77,0x2001f844,0x20012bf6):
        return
    if ip==0x70016500:
        if get(reg(SP)+4)==link+8:retired.append(1)
        return ret()
    return ret(0)
for k in (0x200454b7,0x20014180,0x70016500,0x200142f0,0x200129c0,0x200018c0,0x2003eb40,
          0x200714a0,0x2001da60,0x2001d730,0x20011990,0x20001a10,0x2004b710,
          0x20055950,0x2003f1e0,0x2001a7f0,0x20012a60,0x20045490,0x20012b4c,
          0x20014c77,0x2001f844,0x20012bf6):
    m.hook_add(UC_HOOK_CODE,controls,begin=k,end=k)
def spawn():
    calls.clear();events.clear()
    put(child+0x134,0x1234)
    floats(client+0x74bc,coeff+coeff)
    floats(client+0x364,coeff)
    m.reg_write(BX,child)
    run(0x20014900)
    assert get(child+0x134)==0xc000 and read(client+0x14)==initial[:3]
    assert get(client+0x7440)==100 and get(client+0xe4)==100
    assert read(client+0x74bc,6)==(0,)*6 and read(client+0x364)==(0,)*3
    assert get(client+0xbc)==get(0x2012742c) and read(client+0xc0,1)[0]==get(client+0xbc)
    assert events.count(0x20012a60)==1 and events.count(0x20045490)==0
    assert events.index(0x20014c77)<events.index(0x20012a60)<events.index(0x20012bf6)
    assert calls==[70,66,66],calls
    return dict(flags=get(child+0x134),height=get(client+0xbc),calls=list(calls),
                endframe=events.count(0x20012a60),updates=events.count(0x20045490),cleared=True)
def segment(start,stop):
    put(stack,end)
    m.reg_write(SP,stack)
    try:m.emu_start(start,stop,count=500000)
    except Exception:
        print(hex(reg(IP)),calls,steps,[hex(k) for k in events])
        raise
    assert reg(IP)==stop
def mode(h,a,b):
    put(client+0xe4,h&0xffffffff)
    put(client+0x7444,a,b)
    m.reg_write(SI,client);m.reg_write(BX,child)
    segment(0x20012514,0x20012569)
    return get(client+4)
rows=[]
def tail(label,live,h,a,b,after):
    worlds.clear()
    before=mode(h,a,b)
    assert before==(2 if a else 3 if b else (0 if h>0 else 4)+live)
    put(client+0xe4,after&0xffffffff)
    put(child+0x1d8,100)
    calls.clear();events.clear()
    prev=read(client+0x74bc);acc=read(client+0x364)
    segment(0x2001f81d,0x2001f859)
    assert events.count(0x20012a60)==1 and events.index(0x2001a7f0)<events.index(0x2001f844)<events.index(0x20012a60)
    update=int(live and not a and not b)
    assert events.count(0x20045490)==calls.count(66)==update
    result=get(client+4)
    assert result==(before if a or b or not live else 1 if after>0 else 5)
    assert get(client+0xe4)==100
    if not update:
        assert prev==read(client+0x74bc) and acc==read(client+0x364)
    assert len(worlds)==update
    matrix=worlds[0] if update else (0,)*12
    values=(live,h,a,b,after,before,result,update)+read(client+0xc0,1)+matrix+read(client+0x14)+read(client+0x74bc,6)+read(client+0x364)
    samples.extend(struct.pack("<33f",*values))
    rows.append(dict(case=label,linked=live,health_input=h,health_tail=after,flags=[a,b],
                     input_mode=before,tail_mode=result,calls=list(calls),updates=update,
                     history_changed=prev!=read(client+0x74bc),accum_changed=acc!=read(client+0x364)))
first=spawn()
print(first)
player=0;argc=2
run(0x20031560,slot(child))
assert get(child+0x294)==link
floats(ent+0xe0,parents[1])
tail('normal',1,100,0,0,100)
assert rows[-1]['history_changed'] and not rows[-1]['accum_changed']
assert read(client+0xc0,1)==(60,)
assert read(client+0x14)==read(child+0xe0)
floats(client+0xc0,[39.5])
p0=read(client+0x14)
tail('height',1,100,0,0,100)
assert max(map(abs,p0))<4096 and read(client+0x14)!=p0 and not rows[-1]['history_changed']
floats(ent+0xe0,parents[3])
for case in [(1,0),(0,1),(1,1)]:
    tail('special',1,100,*case,0)
tail('loss',1,100,0,0,0)
tail('recover',1,-5,0,0,1)
tail('zero',1,0,0,0,0)
def detach():
    saved_view=read(client+0x74bc,6),read(client+0x364)
    retired.clear()
    run(0x20031910,slot(child))
    assert not get(child+0x294) and retired==[1,2]
    assert saved_view==(read(client+0x74bc,6),read(client+0x364))
    old=get(client+4)
    assert old in (1,5)
    events.clear();calls.clear()
    segment(0x2001f81d,0x2001f859)
    assert get(client+4)==old-1 and not calls and not events.count(0x20045490)
    return [old,get(client+4)]
unlinks=[detach()]
tail('free',0,1,0,0,0)
tail('free_dead',0,0,0,0,1)
player=1;argc=3
m.mem_write(link,bytes(112))
run(0x20031780,slot(child))
assert get(child+0x294)==link
floats(ent+0xe0,parents[0])
tail('scaled',1,100,0,0,100)
assert rows[-1]['accum_changed']
unlinks.append(detach())
assert read(client+0x74c8)==coeff and read(client+0x364)!=(0,)*3
player=0;argc=2
m.mem_write(link,bytes(112))
run(0x20031560,slot(child))
assert get(child+0x294)==link and read(client+0x74c8)==coeff
floats(ent+0xe0,parents[1])
tail('ordinary_rebind',1,100,0,0,100)
assert rows[-1]['accum_changed']
unlinks.append(detach())
second=spawn()
assert second==first and get(0x2012742c)==60
put(child+0x118,0)
events.clear();calls.clear()
segment(0x2001f81d,0x2001f859)
assert not events and not calls
receipt=dict(initialization=[first,second],tail=rows,unlink_modes=unlinks,vacant_endframe=0)
"""
exec(body3,scope)
receipt=scope['receipt']
samples=scope['samples']
receipt['private']=dict(bytes=len(samples),sha256=hashlib.sha256(samples).hexdigest())
(work436/'samples.bin').write_bytes(samples)
receipt.update({k:pins[k] for k in ('game','engine')})
(work436/'ORIGINAL.json').write_bytes((json.dumps(receipt,indent=2)+'\n').encode())
print('PASS',len(receipt['tail']),receipt['unlink_modes'])
