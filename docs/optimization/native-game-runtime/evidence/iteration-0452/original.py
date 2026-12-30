from pathlib import Path
work452=Path('build/native-game-runtime/iteration-0452')
ev=Path('docs/optimization/native-game-runtime/evidence')
src=(ev/'iteration-0450/provider.py').read_text(encoding="utf-8-sig")
exec(src.split('TRAP=END')[0])
root=0x14bd768
child=U+0x8000
scratch=U+0x8100
slots=0x14f5c54
cent=U+0x1000
TRAP=END+256
AFTER=END+272
out=U+0x100
a,lo,hi,b=[U+k for k in (0x200,0x210,0x220,0x230)]
put(0x200a4834,TRAP);put(0x300657e8,TRAP)
put(0x152bc58,E);put(0x152bc5c,0x2c8)
put(0x14bd73c,scratch)
cpu.mem_write(root,bytes(0x28))
put(root+0x20,child);put(root+0x24,child)
floats(root+0x10,100)
def event(_,ip,size,unused):
    global active
    sp=cpu.reg_read(SP)
    def arg(k):return word(sp+4*k)
    def ret():
        cpu.reg_write(IP,arg(0));cpu.reg_write(SP,sp+4)
    if ip==TRAP:
        svc=arg(1)
        assert svc in (41,42,36,43) if client else svc==51,svc
        events.append(['svc',svc])
        put(sp-8,AFTER);put(sp-4,sp+4)
        cpu.reg_write(SP,sp-8)
        cpu.reg_write(IP,0x401a50 if client else 0x44a2f0)
    elif ip==AFTER:
        cpu.reg_write(IP,arg(1));cpu.reg_write(SP,sp+8)
    elif ip==0x41cd60:
        assert arg(6)==mask and arg(7)==1
        events.append(['world',arg(6)])
        p=arg(1)
        cpu.mem_write(p,bytes(48));floats(p,world)
        floats(p+4,*vec(b))
        ret()
    elif ip==0x44dff0:
        active=(cpu.reg_read(AX)-slots)//0x6c
        events.append(['visit',active])
    elif ip==0x3001e988:
        active=word(cpu.reg_read(DI)+6)&65535
        events.append(['visit',active])
    elif ip==0x412c50:
        # The client calls the two-vector service. Record provenance,
        # never persist an address as a content classification.
        if client:assert arg(1)==hi
        events.append(['shape',active,'high-vector' if client else arg(1),arg(2),vec(cpu.reg_read(CX)),vec(cpu.reg_read(AX))])
    elif ip==0x41d3b0:
        assert arg(5)==mask and arg(7)==1
        assert word(scratch)==(hi if client else events[-1][2])
        events.append(['transform',active,arg(4),arg(5)])
        p=arg(1)
        cpu.mem_write(p,bytes(48))
        frac,al,st=responses[active]
        floats(p,frac)
        cpu.mem_write(p+46,bytes([al,st]))
        ret()
for ip in (TRAP,AFTER,0x41cd60,0x44dff0,0x3001e988,0x412c50,0x41d3b0):
    cpu.hook_add(u.UC_HOOK_CODE,event,begin=ip,end=ip)
def run(is_client,targets,query=0x2810011,skip=7,owner=2047,world_hit=1,sector=None):
    global events,mask,client,world,responses
    events=[];client=is_client;mask=query;world=world_hit
    cpu.mem_write(E,bytes(0x10000));cpu.mem_write(cent,bytes(0x5000))
    cpu.mem_write(scratch,bytes(64))
    put(0x30074814,len(targets))
    put(root+0xc,0xffffffff if sector is None else sector)
    put(root+0x14,0)
    if skip!=2047:put(E+0x2c8*skip+0xf8,owner)
    responses={}
    for i,(slot,typ,contents,parent,cap,f,al,st) in enumerate(targets):
        responses[slot]=f,al,st
        node=slots+slot*0x6c
        if not i:put(root+0x14,node)
        else:put(last+4,node)
        last=node
        put(node+4,0)
        ent=E+slot*0x2c8
        put(ent+6,slot);put(ent+0xa0,cap*0x200)
        put(ent+0xc4,contents);put(ent+0xf8,parent)
        floats(ent+0xac,-15,-15,0,15,15,72)
        floats(ent+0xe0,11,22,33)
        c=cent+i*0x400
        put(0x30074818+i*4,c)
        put(c,typ);put(c+6,slot);put(c+0x10,cap*0x10)
        put(c+0x80,15|(104<<16))
        floats(c+0x150,11,22,33)
    floats(a,11,22,33);floats(b,11,22,43)
    floats(lo,-15,-15,0);floats(hi,15,15,50)
    cpu.mem_write(out,bytes(48))
    for j,value in enumerate([END,out,a,lo,hi,b,skip,mask]):put(STACK+j*4,value)
    for reg,val in ((SP,STACK),(CW,0x27f),(TAG,0xffff)):cpu.reg_write(reg,val)
    try:cpu.emu_start(0x3001ec30 if client else 0x20042b00,END,count=120000)
    except Exception:
        print(hex(cpu.reg_read(IP)),events)
        raise
    assert cpu.reg_read(IP)==END and cpu.reg_read(SP)==STACK+4
    return dict(events=events,hit=[vec(out)[0],word(out+40)&65535,*cpu.mem_read(out+46,2)])

def t(slot=8,typ=11,contents=0x4000,parent=2047,cap=1,f=.5,al=0,st=0):
    return [slot,typ,contents,parent,cap,f,al,st]
rows=[]
def check(name,targets,server,prediction,**kwargs):
    def one(client,expected):
        result=run(client,targets,**kwargs)
        events=result['events']
        assert [x[1] for x in events if x[0]=='transform']==expected,(name,client,result)
        by_slot={x[0]:x for x in targets}
        for e in events:
            if e[0]=='shape':
                assert e[3]==by_slot[e[1]][4]
                assert e[4:]==[[-15,-15,0],[15,15,72]]
                if not client:assert e[2]==by_slot[e[1]][2]
            if e[0]=='transform':
                assert e[2]==511-by_slot[e[1]][4] and e[3]==kwargs.get('query',0x2810011)
        return result
    a=one(0,server);b=one(1,prediction)
    print(name,a['hit'],b['hit'])
    rows.append(dict(name=name,targets=targets,inputs=kwargs,server=a,client=b))
types=[(1,0x2000000),(11,0x4000),(13,0x4000000),(0,1),(2,1)]
for which,mask in [('support',0x810011),('fit',0x2810011),('full',0x281c011),('corpse',0x4000000)]:
    group=[t(8+j,typ,contents,cap=j%2,f=(7-j)/8) for j,(typ,contents) in enumerate(types)]
    admitted=[x[0] for x in group if x[2]&mask]
    check(which,group,admitted,admitted,query=mask)
check('skip',[t(7,1,0x2000000),t(8,1,0x2000000)],[8],[8])
check('owned',[t(8,1,0x2000000,parent=7)],[],[8])
check('sibling',[t(8,1,0x2000000,parent=6)],[],[8],owner=6)
check('parent',[t(6,1,0x2000000)],[6],[6],owner=6)
check('no_skip',[t(8,1,0x2000000)],[8],[8],skip=2047)
check('native_actor',[t()],[],[])
check('coarse_body',[t(contents=0x2000000)],[8],[])
check('sector_miss',[t(8,1,0x2000000)],[],[8],sector=0x4000)
check('equal_world',[t(8,1,0x2000000,st=1)],[8],[8],world_hit=.5)
check('sticky_start',[t(8,1,0x2000000,st=1),t(9,0,1,f=.25)],[8,9],[8,9])
check('allsolid',[t(8,1,0x2000000,f=0,al=1,st=1),t(9,0,1,f=.25)],[8,9],[8])
check('world_zero',[t(8,1,0x2000000)],[],[8],world_hit=0)
check('inline_bit',[t(8,0,0x10)],[8],[],query=0x10)
check('worldbit',[t(8,0,0x800000)],[8],[],query=0x800000)
(work452/'original.json').write_bytes((json.dumps(rows,separators=(',',':'))+'\n').encode())
