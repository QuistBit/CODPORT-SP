from pathlib import Path
w=Path('build/native-game-runtime/iteration-0455')
d=Path('docs/optimization/native-game-runtime/evidence')
src=(d/'iteration-0441/original.py').read_text(encoding="utf-8-sig")
exec(src.split('tape=')[0]+src[src.index('visits=[]'):src.index('def get(dest,number)')])
w=Path('build/native-game-runtime/iteration-0455')
H=0x300657c0
def mat():return list(struct.unpack('<9f',cpu.mem_read(H,36)))
init=word(H+36)
print(mat(),init,[struct.unpack('<f',cpu.mem_read(v,4))[0] for v in (0x30059d40,0x30059d58,0x55b67c)],struct.unpack('<d',cpu.mem_read(0x30059d10,8)))
assert init==1 and mat()==[1,0,0,0,1,0,0,0,1]
initial=bytes(cpu.mem_read(H,40))
raw=(w/'wire-plain/out.bin').read_bytes()
assert len(raw)==37*304
def load_pair(at,stamp,ps,flags):
    cpu.mem_write(at,bytes(PS_SIZE+8))
    put(at+4,stamp)
    dest=at+8
    put(dest,1000);put(dest+4,ps[0]);put(dest+8,ps[1])
    floats(dest+20,*ps[2:5]);floats(dest+32,*ps[5:8])
    floats(dest+0x364,*ps[8:11]);floats(dest+0xb0,*ps[11:14])
    for n,k in enumerate(ps[14:]):put(dest+0x48+n*4,k)
    put(dest+0x70,flags)
def fields():
    return [word(PS+4),word(PS+8),*vec(PS+20),*vec(PS+32),*vec(PS+0x364),*vec(PS+0xb0),*[word(PS+0x48+4*j) for j in range(3)]]
def stop(_,pc,size,unused):cpu.emu_stop()
for a in (0x3001f438,0x3001f4f7):cpu.hook_add(UC_HOOK_CODE,stop,begin=a,end=a)
dest=MEM+0x40000
rows=[]
for k in range(37):
    off=304*k
    ta,t,mask,latest,reset=struct.unpack_from('<5i',raw,off)
    if reset:
        cpu.mem_write(H,initial);put(0x3012566c,0)
        cpu.mem_write(PS,bytes(PS_SIZE));floats(OUT,71,72,73)
    load_pair(A,ta,struct.unpack_from('<2i12f3i',raw,off+20),0)
    load_pair(B,1050,struct.unpack_from('<2i12f3i',raw,off+88),mask)
    floats(ERR,0,0,0);put(ERR-4,0)
    for seen in [visits,submitted,motion,reads]:seen.clear()
    put(0x3011e0a4,t);put(0x142fe18,latest*2)
    cpu.reg_write(SP,STACK);cpu.reg_write(FCW,0x27f);cpu.reg_write(FTAG,0xffff)
    cpu.emu_start(0x3001ef8f,0,count=260000)
    assert cpu.reg_read(IP) in (0x3001f438,0x3001f4f7)
    assert len(motion)==latest and len(reads)==(67 if latest else 1)
    before=fields()
    invoke(0x30025f17,0x30025f68)
    assert len(submitted)==visits.count(0x403dba)
    assert vec(0x30125774)==vec(PS+0xb0)
    cpu.reg_write(SI,dest)
    invoke(0x40ae90,0x40aeeb)
    row=[*before,len(submitted),1-word(H+36),*mat(),*vec(PS+0xb0),*vec(OUT),*[word(dest+8+j*4) for j in range(3)]]
    rows.append(row)
    port=list(struct.unpack_from('<2i12f5i15f3i',raw,off+156))
    bad=[(j,port[j],r) for j,r in enumerate(row) if port[j]!=r]
    if bad:print(k,bad[:12])
result=dict(engine=reference['ENGINE_SHA256'],cgame=CG_SHA,unicorn=unicorn.__version__,rows=rows)
(w/'original.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
