"""Retail paired movement from E0444 with stance, bounds and event observations."""
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0444')
driver=Path('docs/optimization/native-game-runtime/evidence/iteration-0442/original.py')
source=driver.read_text(encoding="utf-8-sig").split('for both,expected')[0]
exec(source)
for va in (0x2012766c,0x20127aec,0x300d0b4c,0x300d0fcc):put(va,400)
def hit(_,pc,size,user):
    hits.append(pc)
    if pc in (0x30019190,0x2001e580):
        cpu.emu_stop()
for ip in (0x30019190,0x2001e580,0x30004c80,0x200054e0,0x30001970,0x20001890):
    cpu.hook_add(u.UC_HOOK_CODE,hit,begin=ip,end=ip)
def trace_site(_,pc,size,user):
    sp=cpu.reg_read(SP)-4 # E0444 collision hook has returned
    assert route[-1][0]=='angles'
    assert vec(word(sp+12))==[-6]*3 and vec(word(sp+16))==[6]*3
    assert word(sp+28)==0x810011
    angle_calls.append(word(sp))
for ip in (G+0x42b00,END+128):
    cpu.hook_add(u.UC_HOOK_CODE,trace_site,begin=ip,end=ip)
def observe_step(base,mode,old,want,blocked,held=False):
    global hits,fraction,angle_calls
    angle_calls=[]
    hits=[];fraction=1
    init(mode)
    put(M+0x114,END+128)
    floats(P+0x30c,-15,-15,0,15,15,70)
    for i,k in enumerate([11,40,60,8]):put(P+0x324+i*4,k)
    height=[60,40,11][old]
    floats(P+0xc0,height);put(P+0xbc,height);put(P+0xc8,height)
    flags=([0,2,1][old])|(blocked<<17)|(0x4000 if held else 0)
    controls=[0,0x8000,0x4000][want]
    result=[]
    trace_hits.clear()
    for j in range(1,15):
        try:out,seen=step(base,1000+j*50,buttons=controls,flags=flags)
        except AssertionError:
            if hits==[0x30019190 if base==C else 0x2001e580]:return 'drop'
            raise
        flags=out['flags']
        controls=word(M+8)&0xc000
        seq=word(P+0x74)
        assert out['origin']==[11,22,33] and out['velocity']==[7,-8,9]
        assert [x for x,v in seen][-3:]==['bounds','timer','adjacent']
        expected=([0x20002d2d,0x20002f00] if base==G else [0x3000280e,0x300028e1]) if old==2 and mode==1 and not held else []
        assert angle_calls==expected
        assert seq in (0,1) and len(trace_hits)==len(expected)
        assert vec(M+0xe8)==[-15,-15,0] and vec(M+0xf4)[:2]==[15,15]
        assert out['time']==1000+j*50 and out['timer']==max(0,70-j*50) and out['ground']==2047
        result.append(dict(stance=flags&3,desired=word(P+0xbc),eye=vec(P+0xc0)[0],start=word(P+0xc4),
            target=word(P+0xc8),down=word(P+0xcc),lo=vec(M+0xe8),hi=vec(M+0xf4),buttons=controls,
            events=[word(P+0x78+4*(n&3)) for n in range(seq)],traces=len(trace_hits)))
    return result
rows=[]
for mode in (1,5):
    for old in (0,1,2):
        for want in (0,1,2):
            for blocked in (range(8) if mode==1 else [0]):
                for held in (0,1):
                    case=[mode,old,want,blocked,held]
                    a=observe_step(G,*case)
                    b=observe_step(C,*case)
                    assert a==b,(case,a,b)
                    rows.append(dict(case=case,steps=a))
def compact(steps):
    if steps=='drop':return None
    return [[s['stance'],s['desired'],struct.pack('<f',s['eye']).hex(),s['start'],s['target'],s['down'],
        int(s['hi'][2]),s['buttons'],(s['events'] or [0])[0],s['traces']] for s in steps]
series=[]
matrix=[]
for r in rows:
    a=compact(r['steps'])
    if a not in series:series.append(a)
    matrix.append(r['case']+[series.index(a)])
summary=dict(cases=len(rows),errors=sum(r['steps']=='drop' for r in rows),series=len(series),
             steps=sum(len(r['steps']) for r in rows if r['steps']!='drop'),
             angle_traces=sum(r['steps'][-1]['traces'] for r in rows if r['steps']!='drop'),
             corrections=sum(bool(r['steps'][-1]['events']) for r in rows if r['steps']!='drop'))
print(summary)
out=dict(game=pins['game'],cgame=pins['cgame'],driver_lf=hashlib.sha256(driver.read_bytes().replace(b'\r\n',b'\n')).hexdigest(),
         summary=summary,matrix=matrix,series=series)
(w/'original.json').write_bytes((json.dumps(out,separators=(',',':'))+'\n').encode())
