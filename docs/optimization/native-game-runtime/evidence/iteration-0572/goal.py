from pathlib import Path
src=(Path(__file__).parent/'original.py').read_text('utf-8-sig')
assert src.count('get(sp+4)==fov and')==1
exec(src.split('observer=ent(144)')[0].replace('get(sp+4)==fov and','get(sp+4)==wanted and'))
observer=ent(144)
raw=bytearray();total=Counter()
for k in range(768):
    inputs=setup(k)
    now,counter,block,threshold,fov,limit,fog=inputs[:7]
    relation=(k//8)%4
    goal=(k//4)%2
    wanted=0 if relation else fov
    m.mem_write(actor,bytes(0x1300));m.mem_write(pool,bytes(0x60*36))
    for p in (observer,player):m.mem_write(p,bytes(712))
    put(0x202db238,pool);put(0x202db258,now);put(0x202dc11c,fog)
    put(actor,observer,pool);put(actor+0xf0,counter);put(actor+0x7d4,threshold,fov,limit)
    put(pool,observer,1);put(opponent,player,2)
    for i in range(2,36):put(pool+i*0x60+0x5c,0xffffffff)
    if goal:put(pool+8,player)
    if relation&1:put(pool+0x34,opponent)
    if relation&2:put(actor+0x10f8,opponent)
    put(opponent+0x54,13,0x3456ab71)
    w16(observer+6,144);put(observer+0xe0,*inputs[7:10]);put(observer+0x108,actor,pool)
    put(player+0xe0,*inputs[10:13]);put(player+0x104,client,0,opponent)
    put(client+0xc0,inputs[13]);put(client+0xb4,inputs[14]);put(client+0x40,inputs[15])
    matrix=[0]*16;matrix[4:7]=inputs[19:22];matrix[12:15]=inputs[16:19]
    row=actor+0x7f8+64
    initrow=[0x21343000+i for i in range(16)];initrow[2]=0
    put(row,*initrow)
    initial=[0x22465000+i for i in range(5)]
    put(actor+0x7e4,*initial)
    fp();events=[];actual=[]
    go(0x2006aa70,actor)
    placed=int('query'in events)
    result=vec(row,16)
    changed=(counter+placed)&0xffffffff
    assert get(actor+0xf0)==changed
    visible=int(bool(placed and not block));passed=int(visible>=fl(threshold))
    expected=initial[:]
    if goal:
        expected[0]=(initial[0]&0xffffff00)|passed
        expected[1]=bits(float(visible));expected[2]=now
        if passed:expected[3]=now
    assert vec(actor+0x7e4,5)==expected,(k,events,vec(actor+0x7e4,5),expected)
    proof=inputs+actual+[placed,changed]+result+[relation,goal]+expected
    assert len(proof)==56
    raw+=struct.pack('<56I',*proof)
    total.update(rows=1,query=placed,success=visible,visible=passed,goal=goal,bypass=int(fov!=wanted),
       blocked=placed-visible,wrap=int(changed<counter),rejected=1-placed)
summary=dict(counts=total,vectors=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
print(summary)
for key,data in [('goal.bin',raw),('GOAL.json',(json.dumps(summary,indent=1)+'\n').encode())]:
    dest=w/key
    if not dest.exists():dest.write_bytes(data)
    assert dest.read_bytes()==data
