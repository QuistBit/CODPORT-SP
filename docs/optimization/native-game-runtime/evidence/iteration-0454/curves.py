from pathlib import Path
src=Path('docs/optimization/native-game-runtime/evidence/iteration-0450/provider.py').read_text(encoding="utf-8-sig")
exec(src.split('TRAP=END')[0])
from unicorn.x86_const import UC_X86_REG_EBP as BP
out=Path('build/native-game-runtime/iteration-0454')
def test(ip,ret,tables):
    raw=bytearray()
    for table in tables:
        for pct in range(101):
            put(STACK,ret)
            put(M,P)
            for reg,val in [(SP,STACK),(CW,0x27f),(TAG,0xffff),(DI,table),(BX,U),(AX,pct),(BP,M)]:
                cpu.reg_write(reg,val)
            cpu.emu_start(ip,ret+9,count=512)
            assert cpu.reg_read(IP)==ret+9 and cpu.reg_read(SP)==STACK+4
            assert word(U)==0
            raw+=cpu.mem_read(P+0xc0,4)
    return raw
a=test(0x20005330,0x20005654,[0x200a6f60,0x200a6fd0,0x200a7040,0x200a70c4,0x200a70e8])
b=test(0x30004ad0,0x30004df4,[0x30066fe8,0x30067058,0x300670c8,0x3006714c,0x30067170])
assert a==b
print([struct.unpack_from('<2f',a,404*k) for k in range(5)])
print(hashlib.sha256(a).hexdigest())
(out/'curves.bin').write_bytes(a)
