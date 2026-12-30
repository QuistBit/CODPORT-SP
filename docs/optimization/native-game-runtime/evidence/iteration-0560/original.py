"""Exercise the native string getters on the same captured Actor attributes."""
from pathlib import Path
import hashlib,json,sys
basefile=Path('docs/optimization/native-game-runtime/evidence/iteration-0559/original.py')
preserved=basefile.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(preserved).hexdigest()==json.loads((basefile.parent/'MANIFEST.json').read_bytes())['files']['original.py']['sha256']
exec(preserved.decode('utf-8-sig').replace('iteration-0559','iteration-0560'))
assert get(0x200e999c)==0x46a7a0
for index,label,off in [(34,'export',0x280),(35,'script_noteworthy',0x282)]:
    address=0x2008a200+index*16
    assert textat(get(address))==label and [get(address+i)for i in(4,8,12)]==[off,4,0]
def capture_string(cpu,pc,n,d):
    assert pc==0x46a7a0;seen.append(arg(1)&65535)
    esp=reg(SP);m.reg_write(PC,get(esp));m.reg_write(SP,esp+4)
m.hook_add(UC_HOOK_CODE,capture_string,begin=0x46a7a0,end=0x46a7a0)
entities=env['entities'];sp=env['sp']
actor_text=[(j,i,int(e.get('spawnflags')or'0')&1,e.get("export"),e.get("script_noteworthy"))for j in range(len(sp))for i,e in enumerate(entities(j))if e.get('classname','').startswith('actor_')]
assert len(actor_text)==2117
tokens={text:i+1 for i,text in enumerate(sorted(set(value for rec in actor_text for value in rec[3:]if value is not None)))}
assert '' not in tokens
raw_data=bytearray();transcript=[]
for j,i,typed,ex,note in actor_text:
    slot=142 if typed else 143
    addr=ent(slot)
    m.mem_write(addr,bytes([0x5d])*712);w16(addr+6,slot);put(addr+0x118,1)
    w16(addr+0x280,tokens.get(ex,0));w16(addr+0x282,tokens.get(note,0))
    before=rd(addr,712)
    for index,key in [(34,ex),(35,note)]:
        m.reg_write(AX,index);m.reg_write(CX,slot)
        values=call(0x20041a50)
        assert values==([tokens[key]] if key is not None else []) and rd(addr,712)==before
        transcript.append((index,values))
    f=(ex or '').encode('ascii');t=(note or '').encode('ascii')
    assert len(f)<=3 and len(t)<=23
    raw_data+=struct.pack('<BBH4s24s',typed,j,i,f,t)
assert Counter((x[2],x[4]is not None) for x in actor_text if x[0]==12)=={(1,False):86,(1,True):6,(0,False):1}
report_text=dict(game=report['game'],maps=len(sp),entities=len(actor_text),pairs=pack(actor_text),read=pack(transcript),calls=len(transcript),
    private=pin(raw_data),tokens=len(tokens),sums=[[sum(x[2]==kind and x[col]is not None for x in actor_text) for col in (3,4)] for kind in (0,1)],
    scope='GAME rows 34 and 35. Controlled nonzero WORD per distinct string or zero, captured at AddString. No interning, writes, AI state or delivery assumed.')
env['keep']('text.bin',bytes(raw_data))
env['keep']('TEXT.json',(json.dumps(report_text,indent=2,sort_keys=True)+'\n').encode())
print(report_text['calls'],report_text['sums'],pin((w/'TEXT.json').read_bytes()))
