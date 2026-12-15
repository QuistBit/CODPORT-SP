from pathlib import Path
import struct,re,zipfile,sys,json,hashlib
import unicorn as u
from unicorn.x86_const import UC_X86_REG_EAX as AX,UC_X86_REG_EBP as BP,UC_X86_REG_EIP as IP,UC_X86_REG_ESP as SP,UC_X86_REG_ECX as CX
w=Path('build/native-game-runtime/iteration-0520')
ev=Path('docs/optimization/native-game-runtime/evidence')
def sha(b):return hashlib.sha256(b).hexdigest()
def earlier(n,f):
    p=ev/f'iteration-{n:04d}'/f
    b=p.read_bytes().replace(b'\r\n',b'\n')
    assert sha(b)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]['sha256']
    return b
def unpack(v):return struct.unpack('<I',v)[0]
bank=json.loads(earlier(519,'BANK.json'))
game=json.loads(earlier(519,'ORIGINAL.json'))
proof=earlier(402,'audit.py').decode().split('def row')[0]
cg='6e51c61f3780654cbaecdef149810ccf3ab665aaeafa5ae75a13f714abc0f29b'
ns={}
exec(proof.replace(game['game'],cg),ns)
mem=bytes(ns['image'])
assert ns['base']==0x30000000
m=u.Uc(u.UC_ARCH_X86,u.UC_MODE_32)
m.mem_map(0x30000000,len(mem));m.mem_write(0x30000000,mem)
m.mem_map(0x71000000,0x200000)
def put(a,*v):m.mem_write(a,b''.join(struct.pack('<I',x&0xffffffff) for x in v))
def rd(a,n):return bytes(m.mem_read(a,n))
def get(a):return unpack(rd(a,4))
def text(p):return rd(p,128).split(b'\0')[0]
def st(p,s):m.mem_write(p,s+b'\0')
assets=Path(sys.argv[2])
files={}
for p in sorted(assets.glob("pak*.pk3")):
    with zipfile.ZipFile(p) as z:
        for i in z.infolist():
            k=i.filename.replace('\\','/').lower()
            if i.is_dir():continue
            if k.startswith(('weapons/sp/','xmodel/viewmodel_hands_')) or k=='maps/_loadout.gsc':files[k]=z.read(i)
raw=files['maps/_loadout.gsc']
assert sha(raw)==game['profile']
choices=re.findall(rb'(?im)^\s*level\.player\s+setviewmodel\s*\(\s*"([^"]+)"',raw)
assert len(choices)==len(set(choices))==4
assert [sha(s) for s in choices]==[game['views'][i]['name'] for i in range(0,48,12)]
names=sorted([p[11:] for p in files if p.startswith('weapons/sp/')],key=str.upper)
assert len(names)==48 and [[sha(n.encode()),len(files['weapons/sp/'+n]),sha(files['weapons/sp/'+n])] for n in names]==bank['definitions']
pairs=[]
for n in names:
    f=files['weapons/sp/'+n].split(b'\\')
    a=dict(zip(map(bytes.lower,f[1::2]),f[2::2]))
    pairs.append((a.get(b'gunmodel',b''),a.get(b'handmodel',b'')))
TRAP=0x71010000
SNAP=0x71020000
CS=0x71030000
DEF=0x71040000
PTR=0x71050000
TOP=0x711f0000
def entry(i):return 0x300d92c0+0x19c*i
def name(i):return entry(i)+0x58
def build(i):
    gun,hand=pairs[i-1]
    p=DEF+i*256
    put(PTR+4*i,p);put(p+16,p+32,p+128)
    st(p+32,gun);st(p+128,hand)
    if gun:
        put(entry(i),0x8100+i)
        st(name(i),b'xmodel/'+hand)
def init():
    put(0x3010b8a4,1);put(0x3010b8ac,SNAP)
    put(0x300657e8,TRAP)
    m.mem_write(TRAP,b'\xc3')
    put(0x300ceb88,len(pairs),PTR)
    for i in range(1,len(pairs)+1):build(i)
    assert text(0x30053ef4)==b'%s%s' and text(0x3005425c)==b'xmodel/'
def hook(m,pc,n,_):
    global index
    if pc==0x300286d0:
        index=m.reg_read(CX);visited.append(index);return
    s=m.reg_read(SP)
    def arg(k):return get(s+4*k+4)
    if pc==0x3003d850:
        assert arg(1)==0x30053ef4 and arg(2)==0x3005425c
        value=text(arg(2))+text(arg(3))
        assert len(value)<64
        st(arg(0),value);m.reg_write(AX,len(value))
        m.reg_write(SP,s+4);m.reg_write(IP,get(s));return
    if pc==0x30028830:changed.append(index);return
    op=arg(0);ops.append(op)
    if op==81:
        assert arg(1)==31+get(SNAP+0xb4)
        value=CS if current is not None else 0
    elif op==177:
        assert arg(1)==get(entry(index))
        value=0x90f0+index
    elif op==165:
        assert arg(1)==2048+index and arg(2)==0
        value=0
    elif op==46:
        assert arg(2)==6
        payload=text(arg(1))
        phase=len(inputs)%3
        assert payload==(current,b'xmodel/'+pairs[index-1][1],b'xmodel/'+pairs[index-1][0])[phase],(index,phase,payload)
        inputs.append(sha(payload));value=phase+1
    elif op==51:
        assert arg(1) in (2,3)
        value=0x5400+arg(1)
    elif op==164:
        assert arg(2)==2 and arg(3)==0x90f0+index and arg(4)==2048+index
        value=0
    elif op==162:
        assert arg(1)==2048+index
        value=0x9200+index
    else:raise AssertionError(op)
    m.reg_write(AX,value)
for p in (TRAP,0x300286d0,0x30028830,0x3003d850):
    m.hook_add(u.UC_HOOK_CODE,hook,begin=p,end=p)
records=[]
def frame(label,slot,resource):
    global current,ops,visited,changed,inputs
    current=resource
    ops=[];visited=[];changed=[];inputs=[]
    put(SNAP+0xb4,slot)
    st(CS,current or b'')
    rows=range(1,len(pairs)+1)
    before=[rd(entry(i),0x19c) for i in rows]
    m.reg_write(SP,TOP)
    m.reg_write(BP,SNAP)
    try:m.emu_start(0x30022261,0x300222a4,count=500000)
    except Exception:print(hex(m.reg_read(IP)));raise
    assert m.reg_read(SP)==TOP and m.reg_read(IP)==0x300222a4
    want=[];updates=[]
    for i,old in zip(rows,before):
        t=old[0x58:0x98].split(b'\0')[0]
        if slot>0 and current and current!=t:
            want.append(i)
            if unpack(old[:4]) and pairs[i-1][0]:updates.append(i)
        if i not in updates:assert rd(entry(i),0x19c)==old
        else:
            assert text(name(i))==current and get(entry(i))==0x9200+i
            after=rd(entry(i),0x19c)
            assert old[4:0x58]==after[4:0x58] and old[0x98:]==after[0x98:]
    assert visited==want and changed==updates
    assert ops==[81]*int(slot>0)+[177,165,46,46,51,46,51,164,162]*len(changed)
    records.append(dict(name=label,slot=slot,choice=sha(current) if current is not None else None,
      visited=visited,changed=changed,ops=len(ops),first=ops[:10],inputs=sha(''.join(inputs).encode())))
init()
for j,part in enumerate(choices):
    k=[1,3,7,255][j]
    idx=12*j+2*j+1
    assert game['views'][idx]['value']==k and game['views'][idx]['name']==sha(part)
    frame('first-'+str(j),k,part)
    frame('again-'+str(j),k,part)
    frame('zero-'+str(j),0,b'')
    frame('after-zero-'+str(j),k,part)
    frame('case-'+str(j),k,part.swapcase())
    frame('unavailable-'+str(j),k,None)
    frame('empty-'+str(j),k,b'')
assert game['views'][-1]['value']==0
put(entry(4),0)
frame('retired',23,choices[2])
build(4)
frame('late',23,choices[2])
frame('late-again',23,choices[2])
frame('non-positive',-1,choices[2])
assert records[-3]['changed']==[4] and records[-2]['changed']==[]
summary=dict(steps=len(records),reads=sum(q['slot']>0 for q in records),visits=sum(len(q['visited']) for q in records),
  changes=sum(len(q['changed']) for q in records),calls=sum(q['ops'] for q in records),
  live=sum(bool(g) for g,h in pairs),definitions=len(pairs),max_key=max(len(n)+13+len(x[7:]) for i,n in enumerate(names) if pairs[i][0] for x in choices))
print(summary)
out=dict(cgame=cg,profile=game['profile'],choices=[dict(label=sha(s),bytes=len(files[s.decode()]),sha=sha(files[s.decode()])) for s in choices],inputs=bank['metadata'],summary=summary,records=records)
(w/'REFERENCE.json').write_bytes((json.dumps(out,indent=2)+'\n').encode())
