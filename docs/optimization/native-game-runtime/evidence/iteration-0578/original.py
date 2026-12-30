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
w=Path('build/native-game-runtime/iteration-0578')
def reg(i):return m.reg_read(i)
def floats(a):return list(struct.unpack('<fff',rd(a,12)))

from unicorn.x86_const import UC_X86_REG_EBX as BX
from random import Random
# Isolated calls. Synthetic engine string IDs, configstrings, model resources,
# script argument returns and error boundaries. No game files are modified.
meth={'setmodel':(0x2008a958,0x20032c70),'attach':(0x2008a898,0x20031210),
      'detach':(0x2008a8a0,0x200312c0),'detachall':(0x2008a8a8,0x200313e0)}
for name,(at,pc) in meth.items():assert textat(get(at))==name and get(at+4)==pc
service=get(0x200a4834)
assert [get(k) for k in (0x200e994c,0x200e9974,0x200e9a90,0x200e9aa0,0x200e9aa8,0x200e9aac,0x200e9a04,0x200e99ec)]==[0x469f50,0x46a550,0x45d5b0,0x45ccc0,0x45d3e0,0x45cf30,0x45fd60,0x46a960]
slot=540;owner=ent(slot);tree=heap+0x80000
label=intern('script_model')
strings2={}
def ptr(s):
    if s not in strings2:
        strings2[s]=heap+0xa0000+len(strings2)*256
        m.mem_write(strings2[s],s.encode()+b'\0')
    return strings2[s]
models=['']+[f'xmodel/test_{k:02d}' for k in range(1,13)]
tags=['','tag_a','tag_b','tag_c']
def modelref(i):return heap+0xb0000+i*128
for i in range(1,len(models)):put(0x200bdc78+i*4,modelref(i))
def row():
    return [[rd(owner+0x2a0+i,1)[0],us(owner+0x2a8+2*i)] for i in range(7)]
def start(base,entries,selected):
    m.mem_write(owner,bytes(712))
    w16(owner+6,slot);w16(owner+0x12e,label)
    m.mem_write(owner+0x12d,bytes([base]));put(owner+0x2c0,tree if selected else 0)
    for i,(number,tag) in enumerate(entries):
        m.mem_write(owner+0x2a0+i,bytes([number]))
        w16(owner+0x2a8+2*i,tag+1)
def observe(cpu,pc,n,d):
    if pc==service:
        op=arg(1)
        if op==47:return ret(ptr(models[arg(2)-31]))
        if op==66:
            assert arg(2)==owner;events.append('link');return ret()
        if op==94:
            assert arg(2)==slot and arg(3)==0;events.append('release');return ret()
        if op==92:
            assert arg(5)==slot and arg(6)==0x10
            assert arg(4)==get(owner+0x2c0)
            parts=[]
            for j in range(arg(3)):
                at=arg(2)+12*j
                mid=(-us(at+8))&65535
                assert 0<mid<len(models) and get(at)==modelref(mid)
                parts.append([mid,tags.index(textat(get(at+4)))+1 if j else 0])
                if not j:assert not get(at+4)
            rebuilt.append(parts);events.append('compose');return ret()
        raise AssertionError(op)
    if pc==0x469f50:
        i=arg(1)
        assert i<len(operands);events.append('arg'+str(i));return ret(ptr(operands[i]))
    if pc==0x46a550:return ret(len(operands))
    if pc==0x45d5b0:
        pos=arg(1)
        assert 0<=pos-owner-0x2a8<=12 and not arg(2)
        cleared.append((pos-owner-0x2a8)//2);w16(pos,0);return ret()
    if pc==0x45ccc0:return ret(ptr(tags[(arg(1)&65535)-1]))
    if pc in (0x45d3e0,0x45cf30):
        k=tags.index(textat(arg(1)).lower())+1
        if pc==0x45d3e0:events.append('retain')
        return ret(k)
    if pc==0x45fd60:
        assert arg(1)==slot and arg(2)==0
        return ret(0x10)
    if pc==0x20044600:
        events.append('resolve');return ret(models.index(textat(reg(DI)).lower()))
    if pc==0x20081ebf:return ret(int(textat(arg(1)).lower()!=textat(arg(2)).lower()))
    if pc==0x2001e5e0:return ret()
    if pc==0x2004ad70:return ret(ptr('failure'))
    if pc==0x46a960:
        events.append('error');m.reg_write(PC,end);m.emu_stop();return
    if pc==0x200450c0:
        assert reg(AX)==owner and arg(1)==int(bool(rd(owner+0x12d,1)[0]))
        events.append('links'+str(arg(1)))
for address in (service,0x469f50,0x46a550,0x45d5b0,0x45ccc0,0x45d3e0,0x45cf30,0x45fd60,
                0x20044600,0x20081ebf,0x2001e5e0,0x2004ad70,0x46a960,0x200450c0):
    m.hook_add(UC_HOOK_CODE,observe,begin=address,end=address)
def execute(name,items):
    global events,rebuilt,cleared,operands
    events=[];rebuilt=[];cleared=[];operands=items
    fp();go(meth[name][1],slot)
    return dict(order=events,descriptors=rebuilt,cleared=cleared)
# Pack only synthetic indices and observations, including the state at a script error.
data=bytearray();counts=Counter()
for base_id,selected,length,style in product(range(2),range(2),range(8),range(4)):
    entries=[(i+2,[0,(i+2)%4,3,i%4][style]) for i in range(length)]
    if style==3:entries=[(2+i//4,i%4) for i in range(length)]
    actions=[('detachall',0,None),('setmodel',10,None),('attach',11,None),
             ('attach',11,0),('attach',11,3),('detach',11,3),('detach',11,None)]
    if length:actions+=[('attach',entries[0][0],(entries[0][1]+2)%4)]
    for mid,tid in entries:
        for verb in ('attach','detach'):
            actions.append((verb,mid,tid))
            if not tid:actions.append((verb,mid,None))
    for j,(op,mid,tid) in enumerate(actions):
        start(base_id,entries,selected);before=row()
        tag=tid or 0
        upper=(j+length+selected+base_id)%2
        args=[] if op=='detachall' else [models[mid]]
        if tid!=None:args.append(tags[tid])
        if upper and op in ('attach','detach') and (mid,tag) in entries:args[0]=args[0].upper()
        if upper and tid!=None:args[1]=args[1].upper()
        if j%3==0:args+=['ignored']*(3 if op=='detachall' else int(len(args)>1))
        obs=execute(op,args)
        expected=entries[:];primary=base_id;failure='';changes=True;resolved=False;clears=[]
        calls=[] if op=='detachall' else ['arg0']+['arg1']*(tid!=None)
        if op=='detachall':expected=[];clears=list(range(7))
        elif op=='setmodel':primary=mid;calls+=['resolve'];resolved=True
        elif (mid,tag) in entries:
            clears=[entries.index((mid,tag))];expected.remove((mid,tag))
            if op=='attach':failure='duplicate'
        elif op=='detach':failure='missing';changes=False
        elif length==7:failure='full';changes=False
        else:expected.append((mid,tag));calls+=['resolve','retain'];resolved=True
        parts=[[a,b+1] for a,b in expected]
        descriptors=[]
        if changes:
            calls+=['release']
            if primary:calls+=['compose'];descriptors=[[[primary,0]]+parts]
            calls+=['links'+str(int(bool(primary)))]
            if op=='setmodel':calls+=['link']
        if failure:calls+=['error'];counts[failure]+=1
        assert obs==dict(order=calls,descriptors=descriptors,cleared=clears),(obs,calls,entries,args,op)
        assert row()==parts+[[0,0]]*(7-len(parts))
        assert get(owner+0x2c0)==(tree if selected else 0) and rd(owner+0x12d,1)[0]==primary
        counts[op]+=1;counts['rows']+=1;counts['refresh']+=changes
        counts['first_blank']+=int(not base_id and not length and op=='detachall')
        counts['no_primary_refresh']+=int(changes and not primary)
        counts['resolved']+=resolved;counts['compose']+=len(descriptors)
        counts['selected_tree']+=selected
        code=[base_id,selected,list(meth).index(op),mid,tag,len(args),
              int(bool(args and args[0].isupper())),int(bool(tid and upper)),
              primary,int(not failure),int(changes),int(resolved)]+sum(before,[])+sum(row(),[])
        assert len(code)==40
        data+=bytes(code)
summary=dict(game=sha(game),engine=sha(image),counts=counts,
    note='Supplied local GAME. Controlled engine string/model services and observations at DObj calls, link refresh entry and script error. Synthetic inputs only.',
    vectors=dict(size=40,bytes=len(data),sha256=sha(data)))
print(summary)
for key,blob in [('parts.bin',data),('ORIGINAL.json',(json.dumps(summary,indent=1)+'\n').encode())]:
    dest=w/key
    if not dest.exists():dest.write_bytes(blob)
    assert dest.read_bytes()==blob
