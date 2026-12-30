"""Run supplied CGAME's stance event switch through the external setter boundary."""
from pathlib import Path
src=Path('docs/optimization/native-game-runtime/evidence/iteration-0442/original.py').read_text(encoding="utf-8-sig")
exec(src.split('for both,expected')[0])
w=Path('build/native-game-runtime/iteration-0444')
def name(a):return bytes(cpu.mem_read(a,32)).split(b'\0')[0].decode('ascii')
assert [(word(a),name(word(a+4)),name(word(a+8))) for a in [0x30065ee0,0x30065ef0]]==[
    (0x300d9080,'cl_stance','0'),(0x30102760,'cl_stanceTemp','0')]
assert [vec(p)[0] for p in (0x30059cbc,0x30059cb0,0x30059cb8)]==[0,1,.5]
rows=[]
for temp in [0,1,2,-1]:
    for event in [140,141,142]:
        put(0x3010276c,temp)
        cpu.reg_write(DI,event)
        cpu.reg_write(SP,STACK)
        cpu.emu_start(0x30016c63,0x300174c2 if temp else 0x30016cd2,count=25)
        pc=cpu.reg_read(IP)
        if temp:
            assert pc==0x300174c2
            rows.append([event,temp,None])
        else:
            assert pc==0x30016cd2,hex(pc)
            sp=cpu.reg_read(SP)
            assert word(sp)==9 and word(sp+4)==word(0x30065ee0)
            value=name(word(sp+8))
            assert value==str(event-140)
            rows.append([event,temp,value])
(w/'consumer.json').write_bytes((json.dumps(dict(cgame=pins['cgame'],events=rows),indent=2)+'\n').encode())
print(rows)
