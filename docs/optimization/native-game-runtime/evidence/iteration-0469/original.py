"""E0471. Enter from the original scheduler through a compiled synthetic script."""
from pathlib import Path
import json,sys,hashlib
from unicorn.x86_const import UC_X86_REG_ECX as CX
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
ev=Path('docs/optimization/native-game-runtime/evidence')
out=Path('build/native-game-runtime/iteration-0469')
def pinned(n,f):
    p=ev/('iteration-%04d'%n)/f
    d=p.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(d).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]['sha256']
    return d
exec(pinned(463,'original.py').decode().split('results=[]')[0])
reference=json.loads(pinned(461,'REFERENCE.json'))
assert sha(game)==reference['game']
output=[]
def exercise(label,point='(4,6,8)',amount=12,fill=5.,prefix='',active=2,dev=0,shift=0):
    global stack
    src=('watch(){self waittill("damage",n,w);x=n;} '
         'gone(){self waittill("death",w);x=1;} '
         'label(){self waittill("head");} '
         'fire(){'+prefix+'self dodamage('+str(amount)+','+point+');x=7;}').encode()
    code,nodes=seed(src,dev)
    def token(key):
        start=nodes[key]+2
        return int.from_bytes(code[start:start+2],'little')
    tok=token('watch');death=token('gone')
    assert name(tok)=='damage' and name(death)=='death'
    ent,actor=actor_state(tok,100)
    put(0x202e0596,death)
    loc=token('label')
    assert name(loc)=='head'
    put(0x200a935c,loc)
    for offset in (0x9c,0xa0):put(0x200e9900+offset,get(0x8d88d0+offset))
    put(actor+8,active);put(actor+0xa4,9 if label=='bound9' else active)
    put(actor+0x220,17,0x3f800000,0x40000000,0x40400000)
    put(ent+0x168,1,2,3);put(ent+0x228,4,5,6)
    for k in ('watch','gone'):
        run(0x469560,run(0x4693f0,144,0,nodes[k],0)&65535)
    writes={};api=[];calls=[];touch=[];stores=[];phase='call'
    def onwrite(m,kind,a,size,v,_):
        for i in range(size):writes[a+i]=m.reg_read(PC)
    def onfield(m,kind,a,size,v,who):
        touch.append([who,hex(m.reg_read(PC)),hex(a-(ent if who=='entity' else actor)),size,kind])
    def edge(p):
        if p==0x20032f50:
            dest=m.reg_read(SP)-108
            calls.append(dict(dest=dest,entry=get(dest),offset=dest-stack))
        elif p==0x20018800:
            c=calls[-1];a=c['dest']
            assert a==m.reg_read(SP)-24
            c['direction_supplied']=bool(arg(4))
            c['initialized_by']=[hex(writes.get(a+i,0)) for i in range(12)]
            c['input']=vec(a,3)
        elif p==0x468640:
            api.append(name(arg(3)&65535))
        elif p==0x463887:
            fp=m.reg_read(BP);off=get(fp+12)-heap
            if code[off]==0x21:
                sp=get(fp+8)
                if get(sp+4)==5:stores.append([phase,get(sp)])
        else:
            c=calls[-1];a=c['dest']
            assert arg(6 if p==0x2004e860 else 7)==a
            c['handler']=hex(p);c['cells']=vec(a,3)
            c['handler_writers']=[hex(writes.get(a+i,0)) for i in range(12)]
    for p in (0x20032f50,0x20018800,0x468640,0x2004e860,0x2004e950,0x463887):hook(p,edge)
    m.mem_write(stack-0x4000,struct.pack('<f',fill)*4096)
    m.hook_add(UC_HOOK_MEM_WRITE,onwrite,begin=stack-0x4000,end=stack-1)
    for base,a,b,k in ((actor,0x21c,0x231,'actor'),(ent,0x168,0x173,'entity'),(ent,0x228,0x233,'entity')):
        m.hook_add(UC_HOOK_MEM_WRITE|UC_HOOK_MEM_READ,onfield,k,begin=base+a,end=base+b)
    stack+=shift
    tid=run(0x4693f0,144,0,nodes['fire'],0)&65535
    run(0x469560,tid)
    stack-=shift
    phase='restore'
    run(0x4695b0)
    assert not get(0xa6cfc8) and get(0xa6cf90)==0xa68e70 and not get(0xa6cfd4)
    for c in calls:c.pop('dest')
    state=dict(health=struct.unpack('<i',rd(ent+0x1d8,4))[0],amount=get(actor+0x21c),yaw=get(actor+0x220),
        direction=vec(actor+0x224,3),entity_point=vec(ent+0x168,3),entity_direction=vec(ent+0x228,3),
        pending=vec(actor+0xa4,1+get(actor+0xbc)),commands=vec(actor+0x38,2*get(actor+0xa0)))
    before_get=len(touch)
    fields={}
    for i,k in enumerate(['damagetaken','damagedir','damageyaw','damagelocation'],14):
        ptr=0x20089760+20*i
        assert rd(get(ptr),24).split(b'\0')[0].decode()==k
        if active==6 and k=='damagelocation':continue
        sp=get(0xa6cf90)
        m.reg_write(AX,i);m.reg_write(CX,actor)
        run(0x2005c6b0)
        assert get(0xa6cf90)==sp+8
        v,typ=vec(sp+8,2)
        fields[k]=[typ,vec(v,3) if typ==3 else name(v) if typ==1 else v]
    assert fields['damagetaken']==[5,state['amount']] and fields['damageyaw']==[5,state['yaw']]
    assert fields['damagedir']==[3,state['direction']]
    assert active==6 or fields['damagelocation']==[1,'head']
    assert [a[2] for a in touch[before_get:]]==['0x21c','0x224','0x228','0x22c','0x220']+([] if active==6 else ['0x230'])
    assert calls[-1]['cells']==state['direction'] or active==6
    assert all(c['cells']==c['input'] and c['initialized_by']==c['handler_writers'] for c in calls if not c['direction_supplied'])
    print(label,state['health'],state['yaw'],api)
    output.append(dict(label=label,shift=shift,src=sha(src),fill=fill,calls=calls,api=api,stores=stores,access=touch[:before_get],getters=touch[before_get:],fields=fields,state=state))
exercise('field',point='self.v',amount='self.n+50',prefix='self.v=(4,6,8);self.n=100;')
exercise('next',point='(1,2,8)',prefix='self dodamage(1,(4,6,8));')
exercise('active6',point='(4,6,8)',amount=150,active=6)
for i in range(0,16,4):exercise('align'+str(i),amount=150,shift=i)
exercise('negative',amount=150,fill=-5.)
exercise('fraction',amount=12.25)
exercise('point_zero',point='(0,0,0)')
exercise('prior',point='(4,6,8)',amount=12,prefix='self dodamage(1,(1,2,8));')
exercise('local',point='p',amount='h+50',prefix='p=(4,6,8);h=100;')
exercise('same_hurt')
exercise('bound9',amount=150)
exercise('field_dev',point='self.v',amount='self.n+50',prefix='self.v=(4,6,8);self.n=100;',dev=1)
d={c['label']:c for c in output}
assert len(output)==len(d)==15
assert d['bound9']['state']['pending']==[9,7] and d['bound9']['state']['health']==1 and d['bound9']['api']==['damage']
for k in ('field','local','field_dev','negative','align0','align4','align8','align12'):
    c=d[k]
    assert c['api']==['damage','death'] and c['stores'][-3:]==[['call',7],['restore',1],['restore',600]]
    assert (c['state']['health'],c['state']['amount'],c['state']['commands'])==(-500,600,[1,6])
    assert c['state']['entity_point']==[1,2,3] and c['state']['entity_direction']==[4,5,6]
assert [d['align'+str(i)]['state']['yaw'] for i in range(0,16,4)]==[0,90,45,45]
assert d['negative']['state']['yaw']==180 and d['fraction']['state']['direction'][1]==0x3e800000
assert d['prior']['calls'][1]['initialized_by'][::4]==['0x2000e2c7','0x20084187','0x2000e2da']
assert d['next']['state']['yaw']==53 and d['active6']['state']['yaw']==17
for k in ('prior','same_hurt','fraction'):
    assert d[k]['state']['entity_point']==d[k]['state']['entity_direction']==[0,0,0]
assert d['point_zero']['calls'][0]['direction_supplied'] and d['point_zero']['state']['entity_direction']==d['point_zero']['state']['direction']
import zipfile,re
def resources():
    root=Path(sys.argv[3]).parent/'main'
    found={}
    for archive in ('pak4.pk3','pak5.pk3'):
        with zipfile.ZipFile(root/archive) as z:
            for file in ('maps/pathfinder.gsc','animscripts/death.gsc','animscripts/pain.gsc'):
                if file not in z.namelist():continue
                assert file not in found
                data=z.read(file)
                lines=data.decode('latin1').splitlines()
                uses={}
                for i,line in enumerate(lines,1):
                    for key in re.findall(r'\bself\s*\.\s*(damage(?:yaw|taken|location|dir))\b',line.lower().split('//')[0]):
                        uses.setdefault(key,[]).append(i)
                found[file]=dict(archive=archive,input=dict(bytes=len(data),sha256=sha(data)),lexical=uses)
                if file=='maps/pathfinder.gsc':
                    assert found[file]['input']==json.loads(pinned(460,'SITES.json'))['scripts'][file]['input']
                    for n,key in ((1338,'spawn'),(2009,'windowguy')):
                        assert re.sub(r'\s','',lines[n-1]).lower()==key+'dodamage('+key+'.health+50,'+key+'.origin);'
    assert 361 in found['animscripts/pain.gsc']['lexical']['damageyaw']
    assert 264 in found['animscripts/death.gsc']['lexical']['damageyaw']
    assert found['animscripts/death.gsc']['lexical']['damagedir']==[484,492]
    return found
receipt=dict(game=sha(game),fixed_engine=sha(image),prior_engine=sha(prior),resources=resources(),
             cases=output,access_columns=['owner','pc','offset','bytes','uc_access'])
(out/'REFERENCE.json').write_bytes((json.dumps(receipt,indent=1)+'\n').encode())
print('PASS',len(output))
