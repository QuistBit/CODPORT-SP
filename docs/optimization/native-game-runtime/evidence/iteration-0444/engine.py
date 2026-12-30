"""Isolate ENGINE's CRT precision setup. This does not observe a live movement thread."""
from pathlib import Path
target=Path('build/native-game-runtime/iteration-0444')
src=Path('docs/optimization/native-game-runtime/evidence/iteration-0441/original.py').read_text(encoding="utf-8-sig")
exec(src.split('def invoke(')[0])
import json
rows=[]
for before in [0x7f,0x27f,0x37f,0x77f,0xb7f,0xf7f]:
    cpu.reg_write(SP,STACK)
    cpu.reg_write(FCW,before)
    cpu.emu_start(0x528fe1,0x528ff2,count=2000)
    assert cpu.reg_read(IP)==0x528ff2 and cpu.reg_read(SP)==STACK
    after=cpu.reg_read(FCW)
    print(hex(before),hex(after))
    rows.append([before,after])
print(rows)
(target/'engine.json').write_bytes((json.dumps(dict(engine=reference['ENGINE_SHA256'],words=rows),indent=2)+'\n').encode())
