from pathlib import Path
w=Path('build/native-game-runtime/iteration-0454')
src=Path('docs/optimization/native-game-runtime/evidence/iteration-0451/original.py')
exec(src.read_text(encoding="utf-8-sig").split('def run(module,')[0])
w=Path('build/native-game-runtime/iteration-0454')
def paired(module,scenario):
    global recording,slices,axes
    recording=False
    axes=(0,0,0)
    setup(module,5 if scenario==2 else 1)
    for va in (0x201270cc,0x300d05ac):put(va,85)
    for va in (0x20126a8c,0x300cff6c):put(va,1)
    put(P,16950)
    for i in range(3):put(P+0x48+4*i,0)
    floats(P+0x364,0,0,0)
    floats(P+0xb0,0,0,0)
    floats(P+32,0,0,0)
    floats(P+0x40,0)
    put(P+0x74,0)
    height={0:60,2:8,4:40}[scenario]
    put(P+0xbc,height);floats(P+0xc0,51 if scenario==2 else height)
    put(P+0xc4,0);put(P+0xc8,height);put(P+0xcc,0)
    recording=True
    slices=[]
    for j in range(2):
        put(P+16,20)
        flags=0x200|(2 if not j and scenario==4 else 0)
        if j and scenario==4:floats(P+0x364,14,53.999996185302734,-8)
        out,route=step(module,17000+j*50,angles=(0,0,0),flags=flags,fixed=0 if j else 8)
        assert not calls and out['time']==17000+j*50
        assert [x for x,v in route].count('adjacent')==(1 if j else 7)
    assert [r['time'] for r in slices]==[16958,16966,16974,16982,16990,16998,17000,17050]
    assert [r['timer'] for r in slices]==[12,4,0,0,0,0,0,0]
    assert all(not r['adjacent'] and not r['events'] and r['axes']==[0,0,0] for r in slices)
    return [[r['time'],r['timer'],*r['eye']] for r in slices]
result={}
for case in (0,2,4):
    a=paired(G,case);b=paired(C,case)
    print(case,a[-2:])
    assert a==b
    result[str(case)]=a
(w/'reference.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
