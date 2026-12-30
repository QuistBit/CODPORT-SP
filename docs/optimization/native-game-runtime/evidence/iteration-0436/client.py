"""Observe the local original client view consumer, with controlled predicted fields."""
import sys
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0436')
helper=Path('docs/optimization/evidence/client-audit/prediction/verify.py').read_text(encoding="utf-8-sig")
exec(helper.split('def run(')[0])
cpu=Uc(UC_ARCH_X86,UC_MODE_32)
cg=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(cg).hexdigest()==CG_SHA
import textwrap
exec(textwrap.dedent(helper[helper.index('    pe, ='):helper.index('    cpu.mem_map(0x400000')]))
cpu.mem_map(MEM,0x100000)
exec(textwrap.dedent(helper[helper.index('    def word('):helper.index('    def vec(')]))
def vec(a):return struct.unpack('<3f',cpu.mem_read(a,12))
def dist(a,b):return max(abs((x-y+180)%360-180) for x,y in zip(a,b))
def trace(cpu,ip,n,_):
    if ip==TRAP:
        sp=cpu.reg_read(SP)
        assert word(sp+4)==251
        traps.append(vec(word(sp+8)))
    else:
        visits.append(hex(ip))
cpu.mem_write(TRAP,b'\xc3')
put(0x300657e8,TRAP)
cpu.reg_write(FCW,0x027f)
cpu.reg_write(FTAG,0xffff)
for ip in (TRAP,0x300259f0,0x30025ac3,0x30025c18):
    cpu.hook_add(UC_HOOK_CODE,trace,begin=ip,end=ip)
tape=(w/'samples.bin').read_bytes()
assert hashlib.sha256(tape).hexdigest()==json.loads((w/'ORIGINAL.json').read_bytes())['private']['sha256']
cases=[row[-3:] for row in struct.iter_unpack('<33f',tape)]
x,y=cases[-2:]
assert x!=y and x!=(0,0,0)
rows=[]
def observe(label,mode,mask,angles):
    global traps,visits
    traps=[];visits=[]
    put(PS+4,mode);put(PS+0x70,mask)
    floats(PS+0x364,*angles)
    before=vec(PS+0xb0)
    cpu.reg_write(SP,STACK)
    try:cpu.emu_start(0x30025f17,0x30025f68,count=80000)
    except Exception:
        print(hex(cpu.reg_read(IP)),visits)
        raise
    assert cpu.reg_read(IP)==0x30025f68 and cpu.reg_read(SP)==STACK
    enabled=mode==1 and not (mask&0x2c000)
    assert len(traps)==int(enabled)
    assert visits==['0x300259f0','0x30025ac3' if enabled else '0x30025c18']
    after=vec(PS+0xb0)
    assert vec(0x30125774)==after and vec(PS+0x364)==angles
    if not enabled:assert after==before
    if enabled:
        for i,k in enumerate([256,512,1024]):
            expected=(after[i] if i<2 else before[i])-k*360/65536
            assert abs(traps[0][i]-expected)<0.0001
    rows.append(dict(case=label,mode=mode,mask=mask,trap251=len(traps),
                     yaw_pitch_changed=dist(before[:2],after[:2])>.0001,
                     roll_changed=abs(before[2]-after[2])>.0001))
floats(PS+0xb0,11,-22,3)
for i,n in enumerate([256,512,1024]):put(PS+0x48+4*i,n)
assert word(0x300657e4)==1
observe('free',0,0,x)
observe('first',1,0,x)
observe('move',1,0,y)
observe('held',1,0,y)
observe('dead',5,0,x)
for mask in [0x4000,0x8000,0x20000]:
    observe('mask',1,mask,y)
observe('resume',1,0,y)
observe('next',1,0,x)
assert not rows[1]['yaw_pitch_changed']
assert rows[2]['yaw_pitch_changed'] and not rows[3]['yaw_pitch_changed']
assert not rows[8]['yaw_pitch_changed'] and rows[9]['yaw_pitch_changed']
receipt=dict(cgame=CG_SHA,rows=rows)
(w/'CLIENT.json').write_bytes((json.dumps(receipt,indent=2)+'\n').encode())
print('PASS',len(rows),sum(r['trap251'] for r in rows))
