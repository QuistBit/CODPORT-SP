"""Paired input actions and CGAME stance correction with controlled Cvar service."""
from pathlib import Path
target=Path('build/native-game-runtime/iteration-0446')
src=Path('docs/optimization/native-game-runtime/evidence/iteration-0441/original.py').read_text(encoding="utf-8-sig")
exec(src.split('def invoke(')[0])
import json
from unicorn.x86_const import UC_X86_REG_EDI as DI
def string(a):return bytes(cpu.mem_read(a,32)).split(b'\0')[0].decode('ascii')
end=MEM+0xfc000
saved=MEM+0xf0000
cmd=saved+256
put(0x1423c48,saved)
put(0x1423c50,saved+128)
put(0x885db8,1)
def invoke(start,stop):
    put(STACK,end)
    cpu.reg_write(SP,STACK)
    cpu.reg_write(FCW,0x27f)
    cpu.reg_write(FTAG,0xffff)
    try:cpu.emu_start(start,stop,count=9000)
    except Exception:
        print(hex(cpu.reg_read(IP)))
        raise
    assert cpu.reg_read(IP)==stop,hex(cpu.reg_read(IP))
def setter(_,pc,size,info):
    sp=cpu.reg_read(SP)
    name=string(word(sp+4))
    value=int(string(word(sp+8)))
    assert name in ('cl_stance','cl_stanceTemp') and 0<=value<=2
    put(saved+(128 if name=='cl_stanceTemp' else 0)+32,value)
    cpu.reg_write(IP,word(sp))
    cpu.reg_write(SP,sp+4)
cpu.hook_add(UC_HOOK_CODE,setter,begin=0x431cf0,end=0x431cf0)
def atoi(_,pc,size,info):
    sp=cpu.reg_read(SP)
    assert string(word(sp+4))==''
    cpu.reg_write(AX,0)
    cpu.reg_write(IP,word(sp))
    cpu.reg_write(SP,sp+4)
cpu.hook_add(UC_HOOK_CODE,atoi,begin=0x51a945,end=0x51a945)
handlers={}
for a in [0x40b44f,0x40b45e,0x40b46d,0x40b47c,0x40b677,0x40b686,0x40b6b6,0x40b6c5,0x40b6d4,0x40b6e3,0x40b6f2,0x40b701]:
    handlers[string(word(a+6))]=word(a+1)
def issue(action):
    if type(action)==int:
        temp=word(saved+160)
        put(0x3010276c,temp)
        cpu.reg_write(DI,action)
        invoke(0x30016c63,0x300174c2 if temp else 0x30016cd2)
        if not temp:
            sp=cpu.reg_read(SP)
            assert word(sp)==9 and word(sp+4)==0x300d9080 and string(word(0x30065ee4))=='cl_stance'
            put(saved+32,int(string(word(sp+8))))
    else:invoke(handlers[action],end)
    put(cmd+4,0xc200)
    cpu.reg_write(SI,cmd)
    invoke(0x40a660,0x40a6d9)
    bits=word(cmd+4)
    assert bits in (0,0x4000,0x8000,0x4200,0x8200)
    assert bool(bits&0x200)==bool(word(saved+160))
    return [action,word(saved+32),word(saved+160),bits,word(0x86cea8)]
actions=['lowerstance','lowerstance','lowerstance','raisestance','+movedown','goprone','toggleprone','+prone','raisestance',140,'-prone',142,'-movedown',142,'+moveup','-moveup','+moveup','-moveup','+moveup','-moveup','+prone','+movedown','gocrouch','togglecrouch',141,'-movedown','-prone','goprone',140,'gocrouch',141,'toggleprone','togglecrouch','togglecrouch','+prone','+moveup','-moveup','-prone']
for a in [0x86ce98,0x86ceb0,0x86cec8,0x86d030]:cpu.mem_write(a,bytes(24))
put(saved+32,0);put(saved+160,0)
rows=[issue(action) for action in actions]
print(rows)
(target/'input.json').write_bytes((json.dumps(dict(engine=reference['ENGINE_SHA256'],cgame=CG_SHA,handlers=handlers,rows=rows),indent=2)+'\n').encode())
