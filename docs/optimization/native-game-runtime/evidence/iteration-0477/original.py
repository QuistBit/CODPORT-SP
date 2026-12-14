"""E0479. Following tick after conversion, with the original GAME dispatcher."""
import hashlib,json
from pathlib import Path
srcdir=Path("docs/optimization/native-game-runtime/evidence/iteration-0476")
raw=(srcdir/'original.py').read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(raw).hexdigest()==json.loads((srcdir/'MANIFEST.json').read_bytes())['files']['original.py']['sha256']
base,prefix=raw.decode().split("exec(src+suffix+setup+'''")
exec(base)
setup=setup.replace('0x12121212','0x31120800')
src=src.replace('0x12121212','0x31120800')
src=src.replace("label=='partial'",'False')
profiles={k:((0,0,0),[(0,0,0)],0,[]) for k in ('shared','server','partial','revisit')}
# Route selected GAME calls to the retail dispatcher with a scratch argument
# array. Keep the caller's return address and cdecl stack cleanup.
src=src.replace("        if op==67:", """        if ('convert_entry' in calls and op in (94,105,146)) or ('advance' in calls and get(0x202db258)==17100 and op in (122,123,146)):
            service_call(op)
            return
        if op==67:""")
src=src.replace("            calls.append('create92')","""            create()
            calls.append('create92')""")
prefix=prefix.replace("        if label=='owned':","        install()\n        if label=='owned':")
prefix=prefix.split("    stop=frame()")[0]
exec(src+suffix+setup+prefix+'''
    tree=0x31120000
    defs=tree+0x100
    tokens=tree+0x300
    incoming=tree+0x800
    obj=0x888020
    def w(p,v):m.mem_write(p,int(v).to_bytes(2,'little'))
    def u(p):return get(p)&65535
    def bank(e):return [u(b+2*e) for b in (0x886f10,0x89fc88)]
    def snap_bank(phase):
        rec['banks'].append(dict(phase=phase,old=bank(40),new=bank(144),
            objects=[int(bool(get(obj+88*j))) for j in (1,2,3)],
            index=[u(tree+8+i*2) for i in range(3)],selected=get(tree+4),
            clock=vec(0xa6d010+3*68+0x28,6),refs=[u(tokens+j*8) for j in (1,2,3)],count=get(0xa6d000),
            regions=[u(tree+8+6+b*10+2*i) for b in (0,1) for i in range(3)]))
    def install():
        rec.update(banks=[],dispatch=[],release=[])
        assert get(0x44b310+4*105)==0x44ad7b and get(0x200a597c)==0x2004e780
        put(record,tree)
        put(tree,defs,1)
        put(defs+4,3,2,1<<16,0,defs+0x50,0,defs+0x50)
        put(defs+0x54,defs+0x60)
        put(defs+0x6c,defs+0x70)
        put(defs+0x70,1)
        rec['tokens']=get(0x8d8bf8)
        for j in (1,2,3):w(tokens+8*j,4)
        w(tree+8,1);w(tree+10,2)
        w(tree+16,2);w(tree+28,3)
        put(0xa6d000,3)
        m.mem_write(0xa6d010,bytes(4*68))
        w(0xa6d010+2*68+4,1)
        for b in (0x886f10,0x89fc88):m.mem_write(b,bytes(4096))
        m.mem_write(obj+88,bytes(3*88))
        shared=label!='server'
        for j,e in ((1,40),(2,144)):
            w(0x886f10+2*e,j)
            if shared:w(0x89fc88+2*e,j)
            put(obj+88*j,tree if j==1 else tree+0x800)
            put(obj+88*j+12,(tree if j==1 else tree+0x800)+14)
        put(tree+0x800,defs,1,3)
        put(0xa6d010+3*68+0x28,bits(.25),bits(.125),4,0,bits(1.),bits(1.),bits(1.))
        put(0x887f10,(3 if shared else 2)*20)
        snap_bank('install')
    def create():
        assert arg(4)==incoming and bank(144)[0]==0
        # Model construction is controlled. Supply the other bank as DObj 3.
        w(0x886f10+2*144,3)
        put(0x887f10,get(0x887f10)|128)
        put(obj+88*3,tree+0x800)
        put(obj+88*3+12,tree+0x800+24)
        snap_bank('create')
    def service_call(op):
        args=[op]
        if op in (122,123):
            assert arg(2)==144 and arg(3)==bits(.05)
            if op==122:assert arg(4)==1
            if op==122 and label=='partial' and 'slice' not in calls:
                calls.append('slice');ret(1);return
            calls.append('step' if op==122 else 'prepare')
            args.extend([144,bits(.05),1])
        if op==94:
            assert arg(2) in (40,144) and arg(3)==0
            args.extend([arg(2),0])
        if op==105:
            assert arg(2)==tree==get(0x202dfcf0) and get(record)==incoming
            args.append(tree)
            put(0x8d8bf8,tokens)
        rec['dispatch'].append([op,arg(2) if op==94 else 0])
        snap_bank(str(op))
        put(tree+0x500,*args)
        put(m.reg_read(SP)+4,tree+0x500)
        m.reg_write(PC,0x44a2f0)
    def watch(pc):
        if pc==0x44ad83:put(0x8d8bf8,rec.pop('tokens'))
        if pc==0x47dbba:rec['release'].append((m.reg_read(SI)-0xa6d010)//68)
        if pc==0x2004e780:calls.append('think13')
        if pc==0x2001cbc0:calls.append('trajectory')
        if pc==0x20045670:calls.append('linked')
    from unicorn.x86_const import UC_X86_REG_ESI as SI
    for pc in (0x44ad83,0x47dbba,0x2004e780,0x2001cbc0,0x20045670):hook(pc,watch)
    stop=frame()
    assert stop==end and get(0x202dc160)==7 and get(ent+0x1a4)==17100
    snap_bank('after')
    # Remove observer and player fixtures from the following tick. Their
    # allocated sentinels have no animation model. Leave subject unchanged.
    for k in (0,141,142,143):m.mem_write(pool+712*k+0x118,bytes(1))
    calls.clear()
    run(0x2001f090)
    assert get(0x202db258)==17100
    stop=frame()
    assert stop==end and get(0x202dc160)==7
    if label=='revisit':
        m.reg_write(AX,ent)
        run(0x2001ef10)
    snap_bank('next')
    assert get(record)==incoming and get(incoming)==defs and get(tree)==defs
    assert u(incoming+8)==3
    assert not get(ent+0x108) and not get(ent+0x10c)
    results.append(dict(label=label,calls=list(calls),dispatch=rec['dispatch'],release=rec['release'],
        banks=rec['banks'],deadline=get(ent+0x1a4),flag=get(ent+0x294),frame=get(ent+0x140),
        kind=get(ent)&255,trajectory=get(ent+0x14),handler=get(ent+0x1a8),pose=vec(record+8,6)))
    print(label,calls,get(ent+0x1a4))
''')
for key in profiles:trial(key)
out=Path('build/native-game-runtime/iteration-0477')
(out/'REFERENCE.json').write_bytes((json.dumps(dict(game=sha(game),fixed_engine=sha(image),prior_engine=sha(prior),cases=results),indent=1)+'\n').encode())
