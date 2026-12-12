"""Additional GAME witnesses for the edges of contact reads."""
import sys,textwrap
from pathlib import Path
from types import SimpleNamespace
ev=Path('docs/optimization/native-game-runtime/evidence')
w=Path('build/native-game-runtime/iteration-0401')
args=SimpleNamespace(evidence=ev,game=Path(sys.argv[1]),engine=Path(sys.argv[2]))
src=(ev/'iteration-0389/verify_retail_prediction.py').read_text(encoding="utf-8")
prefix,trial=src.split('def verify(args):\n')
exec(prefix)
exec(textwrap.dedent(trial.split('    results = {}')[0]))
t=Trial()
t.put(actor+0x35c,41)
t.put(actor+0x284,0xdead07ff)
t.put(ent_base+41*0x2c8+0x134,0x4000)
t.cpu.mem_write(actor+0x370,bytes([1,213,3,4]))
assert t.invoke(DEFLECTED)==[['integer',213]]
assert t.invoke(GROUND)==[['string',17]]
assert t.invoke(HIT)==[['string',29]]
t.put(ent_base+41*0x2c8+0x134,0x28000)
assert t.invoke(HIT)==[['string',31]]
rows=[]
for x,y in [(0,0),(1,0),(-1,0),(0,1),(1,1),(-1,1),(-1,-1),(1,-1),(3,4),(-4,-3),(-1,1e-8)]:
    t.vector(actor+0x368,(x,y,0))
    bits=t.invoke(YAW)[0][1]
    rows.append([x,y,bits,struct.unpack('<f',struct.pack('<I',bits))[0]])
print(rows)
assert [r[-1] for r in rows[:8]]==[0,180,0,270,225,315,45,135]
k=struct.unpack('<ddd',t.dwords(0x2009a288,24))
print(k)
with zipfile.ZipFile(args.game.parent/'main/pak5.pk3') as z:
    uses={}
    import re
    for name in z.namelist():
        if not name.lower().endswith('.gsc'):continue
        for line,value in enumerate(z.read(name).splitlines(),1):
            for m in re.finditer(rb'(?i)\b(gethitenttype|gethityaw|isdeflected|getgroundenttype)\s*\(',value):
                uses.setdefault(name,[]).append([line,m[1].decode()])
assert sum(map(len,uses.values()))==4
(w/'CONTACT.json').write_bytes((json.dumps(dict(game=sha(game),engine=sha(engine),deflected=213,ground='none',
    hit=['obstacle','world'],yaw=rows,divisor=k[0],multiplier=k[1],uses=uses),indent=2)+'\n').encode())
