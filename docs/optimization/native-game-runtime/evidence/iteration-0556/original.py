from pathlib import Path
import hashlib,sys,json,struct
d=Path('docs/optimization/native-game-runtime/evidence')
source=d/'iteration-0534/original.py'
src=source.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(src).hexdigest()==json.loads((source.parent/'MANIFEST.json').read_bytes())['files'][source.name]['sha256']
exec(src.decode().split('def signal(')[0])
go(0x20078b38)
assert get(0x2009f598)==0x2007f279
m.mem_map(0,4096);put(0,0xffffffff)
from unicorn import UC_HOOK_CODE
from itertools import product
from collections import Counter
w=Path('build/native-game-runtime/iteration-0556')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))

from unicorn.x86_const import UC_X86_REG_ESI as SI
tab=heap+0x800000
def crt_tls(cpu,pc,n,tls):
    sp=reg(SP);m.reg_write(AX,tls);m.reg_write(PC,get(sp));m.reg_write(SP,sp+4)
for a,loc,tls in ((0x51f7a9,0x563404,tab+0x20000),(0x20076ccd,0x2009f0bc,tab+0x21000)):
    assert get(loc) and get(get(loc)+20)==0
    put(tls+0x64,get(loc))
    m.hook_add(UC_HOOK_CODE,crt_tls,user_data=tls,begin=a,end=a)

keybuf=tab+0x10000
valbuf=keybuf+0x2000
m.mem_write(keybuf,b'model\0')
assert textat(get(0x2008a5d0))=='script_brushmodel' and get(0x2008a5d4)==0x200397b0
assert get(0x200410c4+12*4)==0x20041097
assert textat(get(0x2008a220))=='model' and get(0x2008a224)==0x12d and get(0x2008a228)==12
assert get(0x20041c60+12*4)==0x20041c42
enginecall=get(0x200a4834)
add=get(0x200e9994)
addint=get(0x200e997c)
assert add==0x46a700 and addint==0x46a580
assert textat(get(0x2008a230))=='spawnflags'
assert [get(0x2008a230+i)for i in (4,8,12)]==[0x130,0,0x20040e80]
buf=tab+0x30000
def trap(emu,pc,size,user):
    sp=reg(SP)
    x=0
    if pc==enginecall:
        op=arg(1)
        if op==47:
            assert arg(2)==31+expected_index
            result.append(arg(2))
            x=buf
        else:
            assert arg(2)==obj and op in (49,66)
            result.append(op)
    elif pc==addint:
        result.append(arg(1))
    elif pc==add:
        assert arg(1)==buf
        result.append(textat(buf))
    else:raise ValueError(hex(pc))
    emu.reg_write(AX,x);emu.reg_write(PC,get(sp));emu.reg_write(SP,sp+4)
for pc in [enginecall,add,addint]:m.hook_add(UC_HOOK_CODE,trap,begin=pc,end=pc)
def case(slot,model,index,flags):
    global obj,result,expected_index
    obj=ent(slot);result=[];expected_index=index
    m.mem_write(obj,bytes(712));w16(obj+6,slot);put(obj+0x118,1)
    m.mem_write(keybuf,b'spawnflags\0')
    m.mem_write(valbuf,str(flags).encode()+b'\0')
    fp();put(stack,end,keybuf);m.reg_write(SP,stack);m.reg_write(AX,valbuf);m.reg_write(BX,obj)
    m.emu_start(0x20040f70,end,count=100000)
    assert reg(PC)==end and get(obj+0x130)==flags&0xffffffff
    m.mem_write(keybuf,b'model\0')
    m.mem_write(obj+0x12c,bytes([237,index,41,20]))
    m.mem_write(valbuf,('*%d'%model).encode()+b'\0')
    fp();put(stack,end,keybuf);m.reg_write(SP,stack);m.reg_write(AX,valbuf);m.reg_write(BX,obj)
    m.emu_start(0x20040f70,end,count=100000)
    assert reg(PC)==end and us(obj+12)==model and rd(obj+0x12d,1)[0]==index
    put(stack,end,obj);m.reg_write(SP,stack)
    try:m.emu_start(0x200397b0,end,count=100000)
    except Exception:print(hex(reg(PC)),result);raise
    assert reg(PC)==end and us(obj+12)==model and rd(obj+0x12d,1)[0]==index
    assert result==[49,66]
    assert get(obj+0xc4)==1 and (get(obj+0x134)&0x3000)==(0x3000 if flags&1 else 0)
    text='X%d'%index if index else ''
    m.mem_write(buf,text.encode()+b'\0');before=rd(obj,712)
    m.reg_write(SP,stack);put(stack,end);m.reg_write(AX,2);m.reg_write(CX,slot)
    m.emu_start(0x20041a50,end,count=1000)
    assert reg(PC)==end and reg(SP)==stack+4 and rd(obj,712)==before and result==[49,66,31+index,text]
    m.reg_write(SP,stack);put(stack,end);m.reg_write(AX,3);m.reg_write(CX,slot)
    m.emu_start(0x20041a50,end,count=1000)
    assert reg(PC)==end and reg(SP)==stack+4 and rd(obj,712)==before and result==[49,66,31+index,text,flags&0xffffffff]
    return [slot,model,index,flags]+result

import runpy,zipfile,collections
source=d/'iteration-0036/campaign_census.py'
def digest(b):return hashlib.sha256(b).hexdigest()
prior=json.loads((source.parent/'campaign-module-metadata.json').read_bytes())
assert prior['generator_sha256']==digest(source.read_bytes().replace(b'\r\n',b'\n'))
parse=runpy.run_path(str(source))['entities']
sp=sorted((r for r in prior['BSP_members']if r['map_category']!='mp-path'),key=lambda r:r['fs_key'])
def entities(j):
    rec=sp[j];l=rec['entity_lump']
    with zipfile.ZipFile(Path(sys.argv[3])/rec['archive']) as z:blob=z.read(rec['member'])
    assert digest(blob)==rec['sha256']
    raw=blob[l['offset']:l['offset']+l['bytes']]
    assert digest(raw)==l['sha256']
    for pairs in parse(raw):
        fields={}
        for k,v in pairs:fields.setdefault(k.lower(),v)
        yield fields
from collections import Counter
flags=Counter()
data=[]
for j in range(len(sp)):
    for i,e in enumerate(entities(j)):
        if e.get('classname')!='script_brushmodel': continue
        model=e['model'];assert model.startswith('*')and model[1:].isdigit()
        flag=int(e.get("spawnflags","0"));flags[flag]+=1
        data.append((j,i,int(model[1:]),flag))
print(len(data),len(set(k[0]for k in data)),max(k[2]for k in data),flags)

assert len(sp)==33 and len(data)==1066 and len(set(k[0]for k in data))==25 and flags=={0:922,1:144}
assert max(k[2]for k in data)==393
summaries=[];traces=[]
for j,i,model,flags in data:
    slot=128+len(traces)%800
    traces.append(case(slot,model,0,flags))
    summaries.append((j,i,model,flags))
assert sum(1 for j,*_ in summaries if j==12)==74
controls=[]
for slot,model,index,flags in product((144,941),(1,255,256,393,509),(0,1,152,255),(0,1,2,3,-2147483648,2147483647)):
    controls.append(case(slot,model,index,flags))
def pack(rows):return digest(json.dumps(rows,separators=(',',':')).encode())
blob=b''.join(struct.pack('<II',model,flags)for j,i,model,flags in data)
report=dict(game=digest(game),engine=digest(image),records=len(data),maps=len(set(r[0]for r in data)),largest=393,flagged=144,
    inline_field=12,model_byte=301,spawnflags=304,field_getter_ids=[2,3],pathfinder=74,authored=pack(traces),extra=len(controls),
    controls=pack(controls),private_pairs=digest(blob),samples=controls[::53],
    scope='Real GAME model and flags parse, brush constructor and getters. Two engine traps observe brush binding and link. Configstring replies are controlled. Independent +12d controls set a byte before inline parsing.')
def keep(name,data):
    p=w/name
    if not p.exists():p.write_bytes(data)
    assert p.read_bytes()==data
keep("private.bin",blob);keep("ORIGINAL.json",(json.dumps(report,indent=2,sort_keys=True)+'\n').encode())
print(digest((w/'ORIGINAL.json').read_bytes()))
