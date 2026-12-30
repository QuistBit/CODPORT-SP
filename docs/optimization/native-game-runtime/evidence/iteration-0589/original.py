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
w=Path('build/native-game-runtime/iteration-0589')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))

# Original GAME operations and ENGINE channel, refresh and allocation order.
# Parse sound metadata locally. No media or native module is part of the output.
import csv,zipfile
with zipfile.ZipFile(Path(sys.argv[3])/'pak1.pk3') as z:
    table=z.read('soundaliases/iw_sound.csv')
assert sha(table)=='5fc788128d85ac7199b9e80462d09259d580d6d0b0063326c46eb993b8ce4c3b'
rows=list(csv.reader(table.decode('latin1').splitlines()))
target=[rows[i-1] for i in [2044,2055]]
assert [(r[9],r[10],r[12]) for r in target]==[('','streamed','looping'),('voice','streamed','looping')]
assert [textat(p) for p in (get(0x56da1c),get(0x56da1c+12))]==['auto','voice']
assert get(0x42bcb0+4*10)==0x42bc39 and textat(get(0x56d9d8+4*11))=='channel'
name=heap+0x814000
alias=heap+0x818000
origin=alias+0x100
other=alias+0x200
put(0x885e98,name)
def channel(value):
    m.mem_write(name,value.encode()+b'\0')
    m.mem_write(stack,bytes(0x6000))
    put(stack+0x18,1)
    put(stack+0x73c,11)
    put(stack+0xb3c+0x10e0,0xfefefefe)
    m.reg_write(SP,stack);m.reg_write(BP,0);m.reg_write(DX,0);m.reg_write(SI,name)
    m.emu_start(0x42d9a0,0x42da1c,count=20000)
    assert reg(PC)==0x42da1c and reg(SP)==stack,hex(reg(PC))
    assert rd(stack+0x28+11,1)==bytes([int(bool(value))])
    return get(stack+0xb3c+0x10e0)
values=[channel(v)for v in [target[0][9],target[1][9],'auto','VOICE','Auto','item','body']]
assert values==[0,3,0,3,0,4,5]
service=get(0x200a4834)
assert get(0x200e994c)==0x469f50
slot=412
owner=ent(slot)
m.mem_write(name,b'test_sound\0')
stream=0x8d4c58
handle=0x8d56b0+32*4
close=heap+0x800000
adjust=close+16
put(0x533338,close);put(0x533330,adjust)
put(0x8d4428,1);put(0x8d443c,bits(1));put(0x8d4518,0,0,0)
put(0x8d5834,0,0,1)
def called(pop):
    return_address=arg(0)
    m.reg_write(AX,1);m.reg_write(SP,reg(SP)+4+4*pop);m.reg_write(PC,return_address)
def check(mach,pc,n,d):
    if pc==0x469f50:
        assert arg(1)==0;events.append('string0');return ret(name)
    if pc==service:
        assert arg(1)==76 and arg(2)==name;events.append('exists');return ret(1)
    if pc==0x200447d0:
        assert reg(SI)==name;events.append('index');return ret(idx)
    if pc==0x443010:events.append('lookup')
    if pc==0x442580:
        assert arg(1)==slot and arg(2)==ch and ch;events.append('replace')
    if pc==close:
        assert arg(1)==77;events.append('close');called(1);return
    if pc==adjust:
        assert arg(1)==77;events.append('refresh');called(2);return
    if pc==0x51b5ec:events.append('draw');return ret(1234)
    if pc==0x442fc0:events.append('create');return ret(1)
m.hook_add(UC_HOOK_CODE,check)
for idx,flags,argc in product([1,17,255],[0,1,32,0xffffffff],[1,2]):
    put(owner+0xa0,flags);put(owner,0xabcd00ef);events=[]
    put(0xa6cef8,argc)
    go(0x20032b10,slot)
    assert events==['string0','exists','index']
    assert get(owner+0xa0)==(flags&~1)|32 and get(owner)==0xabcd00ef|(idx<<8)
    go(0x20032b90,slot)
    assert get(owner+0xa0)==(flags&~1)|32 and get(owner)==0xabcd00ef
counts=Counter()
sequences=Counter()
def sound(ch,dist,limit,prior,channel0,same,looping,local):
    global events
    put(origin,bits(dist),0,0)
    for p in (alias,other):
        put(p,name if p==alias or same else name+32)
        put(p+0x14,bits(.75),bits(.75),bits(1),bits(1),bits(5),bits(limit),ch if p==alias else channel0,2,1 if p==alias else looping)
    put(stream,slot if local else slot+1,channel0)
    put(stream+20,22050,bits(1))
    put(stream+28,other,other);put(stream+52,1)
    put(handle,77 if prior else 0)
    m.reg_write(AX,origin);m.reg_write(CX,alias)
    events=[]
    fp()
    go(0x443440,alias,0,slot,0,0)
    assert reg(AX) in (0,1)
    return list(events),reg(AX),get(handle)
for ch,dist,limit,prior,channel0,same,looping,local in product(
        [0,3],[0,949.875,950,950.125,1250,1250.125],[950,1250],[0,1],[0,3],[0,1],[0,1],[0,1]):
    actions,result,left=sound(ch,dist,limit,prior,channel0,same,looping,local)
    refresh=prior and local and looping and same
    retire=False
    if dist>limit:
        expected=[];code=0
    elif refresh:
        expected=['lookup','refresh'];code=0
    else:
        retire=bool(prior and local and ch and ch==channel0)
        expected=['lookup']+(['replace'] if ch else [])+(['close'] if retire else [])+['draw','draw','create']
        code=1
    assert (actions,result,left)==(expected,code,77 if prior and not retire else 0),(ch,dist,limit,prior,channel0,same,looping,local,actions,result,left)
    sequences[' '.join(actions) or 'outside']+=1
    counts.update(actions)
payload=dict(game=sha(Path(sys.argv[1]).read_bytes()),engine=sha(Path(sys.argv[2]).read_bytes()),
             script_calls=48,channel_values=values,fields=7,table=sha(table),
             combinations=sum(sequences.values()),counts=counts,ordered=sequences,
             scope='Original GAME handlers, ENGINE channel and stream dispatch. Controlled alias query, index, RNG, backend handle and open. No audio device.')
print(payload['counts'],payload['ordered'])
raw=(json.dumps(payload,indent=2,sort_keys=True)+'\n').encode()
out=w/'ORIGINAL.json'
if not out.exists():out.write_bytes(raw)
assert out.read_bytes()==raw
print(sha(raw))
