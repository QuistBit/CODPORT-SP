"""E0473. Original GSC compiler and VM slices with explicit cut points and controlled Actor inputs."""
from pathlib import Path
import json,sys,hashlib
from unicorn.x86_const import UC_X86_REG_ECX as CX
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
ev=Path('docs/optimization/native-game-runtime/evidence')
out=Path('build/native-game-runtime/iteration-0471')
def pinned(n,f):
    p=ev/('iteration-%04d'%n)/f
    d=p.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(d).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]['sha256']
    return d
exec(pinned(463,'original.py').decode().split('results=[]')[0])
import zipfile,re
base=json.loads(pinned(469,'REFERENCE.json'))
assets=Path(sys.argv[3]).parent/'main'
def asset(key):
    for arc in ['pak5.pk3','pak4.pk3','pak3.pk3','pak2.pk3','pak1.pk3','pak0.pk3']:
        with zipfile.ZipFile(assets/arc) as z:
            if key in z.namelist():
                data=z.read(key)
                if key in base['resources']:assert base['resources'][key]['input']['sha256']==sha(data)
                return data
    raise ValueError(key)
def token(s):
    buf=rd(get(0x8d8bf8),0x80000)
    p=buf.find(s.encode()+b'\0')
    while p>=0 and p%8!=4:p=buf.find(s.encode()+b'\0',p+1)
    assert p>0,s
    t=(p-4)//8
    assert name(t)==s
    return t
def canonical(s):
    k=get(get(0x8d8ab8)+token(s)*2)&65535
    assert k,s
    return k
def obj():
    p=run(0x45e8b0)
    put(p,0,0x6e)
    return (p-0x9a8e68)//12
def makevar(owner,key):
    idx=run(0x45dfa0,owner,key)&65535
    v=0x9a8e68+12*(get(0x968e68+4*idx)&65535)
    assert not get(v+4)&31
    return v
# Capture the existing compiler's products without changing parser or linker code.
boundaries={}
oldfull=full
def full(root):
    global parsed,refs
    t=oldfull(root)
    _,_,edges,refs=t
    parsed={k:[edges[h] for _,h in body(root,k)] for k in t[1]}
    key='pain' if 'specialpain' in t[1] else 'death'
    data=asset('animscripts/'+key+'.gsc')
    sites=[]
    for f,k,line in ([('main',11,46),('specialpain',0,294)] if key=='pain' else [('main',13,68)]):
        h=body(root,f)[k][1];p=get(h+4)
        assert get(h)==21 and get(p)==20 and get(get(p+4))==28
        assert data[:get(p+16)].count(b'\n')+1==line
        q=get(get(get(p+8)+4)+4)
        target=[name(x) for x in vec(q+4,2 if get(q)==17 else 1)]
        assert target==(['playhitanimation'] if key=='pain' else ['animscripts\\pain','playhitanimation']),target
        off=edges[h]
        assert t[0][off:off+2]==bytes([10,44])
        assert get(heap+off+2)==(heap+t[1]['playhitanimation'] if key=='pain' else 0)
        sites.append(dict(function=f,line=line,target=target,opcode_at=off+1))
    signature=dict(source=sha(data),size=len(data),functions=t[1],code_size=len(t[0]),thread_sites=sites)
    assert boundaries.setdefault(key,signature)==signature
    return t
inputs={r['label']:r for r in base['cases']}
cases=[]
def cut(label,key,at,stop,sample,fields=None,local=None,frame=False,argument=None):
    data=asset('animscripts/'+key+'.gsc')
    code,nodes=seed(data,0)
    state=inputs[sample]['state']
    ent,a=actor_state(123,state['health']&0xffffffff)
    for offset in (0x9c,0xa0,0x68,0x6c):put(0x200e9900+offset,get(0x8d88d0+offset))
    cid=obj()
    put(0x968e54,source+0x290000);put(get(0x968e54),cid)
    assert get(0x8d8900)==0x20041ca0
    keys=['damagetaken','damagedir','damageyaw','damagelocation']
    for i,k in enumerate(keys,14):
        if k=='damagedir' and key=='pain':continue
        row=0x20089760+20*i
        assert rd(get(row),32).split(b'\0')[0].decode()==k
        v=makevar(cid,canonical(k)+0x800000)
        put(v,(0x8000+i)<<16,get(v+4)|5)
    put(a+0x21c,state['amount'],state['yaw'],*state['direction'],token('head'))
    if state['health']<=0:put(a+0x2a4,0)
    e=run(0x45fd60,144,0)&65535
    def store(owner,values):
        for k,s in (values or {}).items():
            v=makevar(owner,canonical(k))
            put(v,token(s) if type(s)==str else s,get(v+4)|(1 if type(s)==str else 5))
    store(e,fields)
    if frame:
        thread=run(0x45e8b0)
        tid=(thread-0x9a8e68)//12
        put(thread,(e<<16)|1,0x6c)
        store(tid,local)
        fp=stack-0x3000
        sp=get(0xa6cf90)
        put(sp,0,6)
        put(0xa6cfc8,1);put(0xa6cf98,2)
        sentinel=sp
        if argument!=None:
            sp+=8
            put(sp,argument,5)
        put(fp+8,sp,heap+at,tid,0,sentinel)
        m.reg_write(BP,fp);m.reg_write(SP,fp-0x500);m.reg_write(SI,sp)
    trace=[];native=[];threads=[];stages={}
    def read(p):
        assert arg(1)==0 and arg(2)==144 and 0x800e<=arg(3)<=0x8011
        native.append(dict(at=trace[-1],field=keys[arg(3)-0x800e]))
    def step(p):
        current=m.reg_read(BP);off=get(current+12)-heap;t=get(current+16)&65535
        op=code[off];top=get(current+8)
        if native and 'value' not in native[-1]:
            value,kind=vec(top,2)
            v=vec(value,3) if kind==3 else name(value) if kind==1 else value
            native[-1].update(value=v,kind=kind)
            assert [kind,v]==inputs[sample]['fields'][native[-1]['field']]
        trace.append(off)
        if op==0x2c:threads.append([off,get(heap+off+1)-heap if get(heap+off+1) else None,get(heap+off+5)])
        if off in stop or op==0:
            stages['at']=off
            if off==2620:
                assert op==0x26 and get(top+4)==5 and get(top)==state['yaw']
                assert t!=stages['tid'] and get(0x9a8e68+t*12)>>16==e
            if op==1:
                assert get(top+4)==5
                stages['result']=get(top)
            if op==14:stages['clip']=refs[off+1]
            m.emu_stop()
        if 'tid' not in stages:stages['tid']=t
    hook(0x463887,step)
    hook(0x20041ca0,read)
    try:
        if frame:m.emu_start(0x463887,end,count=50000)
        else:
            m.reg_write(SP,stack);put(stack,end,144,0,at,0)
            m.emu_start(0x4693f0,end,count=50000)
        assert stages.get('at') in stop
    except Exception:
        print(label,trace[-10:],hex(m.reg_read(PC)))
        raise
    print(label,stages['at'],stages.get('clip'),len(native))
    cases.append(dict(label=label,module=key,caller='frame' if frame else 'engine',sample=sample,locals=local,fields=fields,
        op_offsets=trace,native=native,threads=threads,clip=stages.get('clip'),argument=argument,result=stages.get('result')))
def map_sites():
    data=asset('maps/pathfinder.gsc')
    lines=data.splitlines(keepends=True)
    windows=[]
    for start,last in [(1330,1446),(1992,2066),(2194,2310)]:
        section=b''.join(lines[start-1:last])
        root=parse(section,0);m.mem_map(0,0x1000)
        for _,h in walk(get(get(root+4))):
            n=get(h)
            if not n or get(n)!=66:continue
            k=name(get(n+4))
            if k not in ['chessspecialdeath','windowguyautomaticdeath','enemy_waves','windowguysequence']:continue
            for _,x in body(root,k):
                p=get(x+4)
                if get(x)==21 and get(p) in (19,20):
                    line=start+section[:get(p+(12 if get(p)==19 else 16))].count(b'\n')
                    if line in [1338,2009,2034,2037,2262]:
                        q=get(p+(4 if get(p)==19 else 8))
                        value=get(get(q+4)+4)
                        assert get(value)==16
                        windows.append([k,line,get(q),name(get(value+4))])
    assert [r[1:] for r in windows]==[[1338,22,'dodamage'],[2009,22,'dodamage'],[2034,26,'windowguydeath'],[2037,26,'windowguyautomaticdeath'],[2262,26,'windowguysequence']]
    assert lines[1422].lstrip().startswith(b'//')
    assert b'wait (25)' in lines[2007] and b'endon ("death")' in lines[2006]
    found=[];corpus={}
    for arc in sorted(assets.glob('pak*.pk3')):
        with zipfile.ZipFile(arc) as z:
            for key in z.namelist():
                if key.lower().endswith('.gsc'):
                    d=z.read(key)
                    corpus[arc.name+'/'+key]=sha(d)
                    for x in re.finditer(rb'(?i)chessspecialdeath|windowguyautomaticdeath|windowguysequence',d):
                        found.append([arc.name,key,x.group().decode(),d[:x.start()].count(b'\n')+1])
    assert [r[-1] for r in found]==[1330,1423,2005,2021,2037,2262]
    return dict(parsed_windows=[[1330,1446],[1992,2066],[2194,2310]],statements=windows,
        lexical=found,script_count=len(corpus),corpus=sha(json.dumps(corpus,sort_keys=True).encode()),script=sha(data))
cut('cover','pain',182,[2620],'same_hurt',{'anim_painspecial':'cover_left'})
cut('switch','pain',2290,[2514],'same_hurt',local={'anim_special':'cover_left'},frame=True)
cut('continue','pain',209,[217],'same_hurt',frame=True,argument=cases[-1]['result'])
cut('normal','pain',231,[2620],'next')
cut('ordinary','pain',182,[217],'next',{'anim_painspecial':'none'})
cut('death','death',146,[319],'field',local={'anim_special':'mg42'},frame=True)
cut('cross','death',337,[338],'field')
cut('skip','pain',50,[76,78],'same_hurt',{'playpainanim':0})
cut('target','pain',139,[2516],'same_hurt',{'targetname':'mg42guy'})
cut('switch_stand','pain',2290,[2516],'same_hurt',fields={'anim_pose':'stand'},local={'anim_special':'mg42'},frame=True)
cut('flag','death',146,[161],'field',fields={'deathanim':1},local={'anim_special':'none'},frame=True)
cut('special','death',146,[3981],'field',fields={'anim_pose':'crouch'},local={'anim_special':'cover_left'},frame=True)
cut('unset','death',146,[319],'field',local={'anim_special':'none'},frame=True)
cut('yaw0','death',2350,[2424,2506,2542],'align0',local={'rand':25},frame=True)
cut('yaw90','death',2350,[2424,2506,2542],'align4',local={'rand':25},frame=True)
cut('yaw180','death',2350,[2424,2506,2542],'negative',local={'rand':25},frame=True)
cut('mid','death',2350,[2424,2506,2542],'negative',local={'rand':45},frame=True)
cut('high','death',2350,[2424,2506,2542],'negative',local={'rand':90},frame=True)
cut('nohat','death',4396,[4709],'field')
cut('hat','death',4396,[4411],'field',fields={'hatmodel':1})
cut('helmet','death',4514,[4518],'field')
cut('side','death',4630,[4634],'align4')
rows={c['label']:c for c in cases}
assert rows['switch']['result']==0 and rows['continue']['argument']==0
assert rows['normal']['threads']==[[232,2614,0]] and rows['cover']['threads']==[[2280,2614,0]]
assert rows['cross']['threads']==[[338,None,0]]
for k in ['cover','normal']:assert rows[k]['native'][0]['field']=='damageyaw'
for k in ['helmet','side']:assert rows[k]['native'][0]['field']=='damagedir'
for k,n in [('yaw0',4),('yaw90',4),('yaw180',1),('mid',1),('high',0)]:
    assert [r['field'] for r in rows[k]['native']]==['damagelocation']+['damageyaw']*n
assert rows['yaw0']['clip']==rows['yaw90']['clip']==rows['high']['clip']=='stand_death_headchest_topple'
assert rows['yaw180']['clip']=='stand_death_frontspin' and rows['mid']['clip']=='stand_death_head_collapse'
assert all(not inputs[k]['calls'][-1]['direction_supplied'] for k in ('field','align0','align4','negative','same_hurt'))
assert rows['special']['clip']!='root'
assert all(sha(data)==base[k] for k,data in [('fixed_engine',image),('prior_engine',prior),('game',game)])
receipt=dict(game=sha(game),fixed_engine=sha(image),prior_engine=sha(prior),windows=map_sites(),modules=boundaries,cases=cases)
(out/'REFERENCE.json').write_bytes((json.dumps(receipt,indent=1)+'\n').encode())
print('PASS',len(cases),sum(len(c['native']) for c in cases),receipt['windows']['script_count'])
