from pathlib import Path
w=Path('build/native-game-runtime/iteration-0455')
exec((w/'original.py').read_text(encoding="utf-8-sig").split('raw=(w/')[0])
dest=MEM+0x40000
rows=[]
for count,index in [(0,0),(2,-1),(2,0),(2,1),(2,2),(65,1),(65,2)]:
    put(0x142fe18,count)
    cpu.mem_write(dest,bytes([0x55])*44)
    put(STACK,AFTER+16);put(STACK+4,dest)
    cpu.reg_write(AX,index&0xffffffff)
    invoke(0x401050,AFTER+16)
    code=cpu.reg_read(AX)
    assert code in (0,1)
    expected=cpu.mem_read(0x142f318+(index&63)*44,44) if code else bytes([0x55])*44
    assert cpu.mem_read(dest,44)==expected
    rows.append([count,index,code])
print(rows)
(w/'ring.json').write_bytes((json.dumps(rows)+'\n').encode())
