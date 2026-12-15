from pathlib import Path
import hashlib,json
ev=Path('docs/optimization/native-game-runtime/evidence')
def previous_file(i,name):
    f=ev/f'iteration-{i:04d}'/name
    data=f.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==json.loads((f.parent/'MANIFEST.json').read_bytes())['files'][name]['sha256']
    return data.decode()
def change(t,a,b):
    assert t.count(a)==1,a
    return t.replace(a,b)
a=previous_file(488,'fixture.py').replace('iteration-0488','iteration-0513').replace('iteration-0487','iteration-0513')
a=change(a,"skip={'g_cod1_entity_host','gsc_session'}","skip={'g_cod1_entity_host','gsc_session','gsc_fixture'}")
a=change(a,"len(objs)==58","len(objs)==57")
a=change(a,'exec(recipe)',"""recipe=change(recipe,'2417,2436','2520,2539')
recipe=change(recipe,'1428,1458','1472,1502')
last="part('g_cod1_gsc_test.c',1472,1502)"
recipe=change(recipe,last,last+"\\npart('g_cod1_gsc_test.c',2540,2546)")
exec(recipe)
old=json.loads(previous_file(488,'parts.json'))
assert [r[3] for r in old]==[r[3] for r in refs[:3]] and len(refs)==4,(old,refs)""")
a=change(a,"put('map.c',",'''src=src.replace('self setanim(a,1,0.2,1);','self setanimknobrestart(a);')
start=src.index('    snprintf(source,')
stop=src.index('    if(wide){',start)
src=src[:start]+(w/'commands.inc').read_text(encoding="utf-8-sig")+src[stop:]
src=change(src,"accepted==invokes&&validations==invokes","accepted==invokes+(fault>=9)&&validations==accepted")
src=change(src,"fault<9;","fault<12;")
put('map.c',''')
a=change(a,'    assert(q->method==GSC_ACTOR_ANIMATION_SET&&q->now_ms==level.time);',
 '''    assert(q->method==(invokes==0&&fault!=1&&fault!=2&&fault!=7?GSC_ACTOR_ANIMATION_SET:GSC_ACTOR_ANIMATION_KNOB_RESTART));
    assert(q->now_ms==level.time&&q->scalar_bits[0]==0x3f800000&&q->scalar_bits[1]==0x3e4ccccd&&q->scalar_bits[2]==0x3f800000);''')
a=change(a,'len(runs)==18','len(runs)==24')
a=change(a,' %N% %V%/gsc_session.c @objects.rsp',' %N% %V%/gsc_session.c %V%/gsc_fixture.c @objects.rsp')
a=change(a,"put('probe.cmd',cmd.encode())",r"""
cmd=change(cmd,'set "N=map.c probe.c"',r'''set "N=map.c probe.c"
if "%~3"=="actor" set "N=%K%\map.obj probe.c"
if "%~3"=="map" set "N=map.c %K%\probe.obj"
if "%~3"=="vm" (
 cl %F% %A% /c %V%/gsc_session.c %V%/gsc_fixture.c > %K%\vm.log 2>&1 || exit /b 1
 popd
 exit /b 0
)''')
cmd=change(cmd,' %N% %V%/gsc_session.c %V%/gsc_fixture.c @objects.rsp',r' %N% %K%\gsc_session.obj %K%\gsc_fixture.obj @objects.rsp')
put('probe.cmd',cmd.encode())
""")
a=change(a,"put('probe.c',body.encode())",r"""
body=change(body,'#define G_Cod1GscPreparedBankCopy','#define G_Cod1GscPreparedActorLeaves ProbeLeaves\n#define G_Cod1GscPreparedBankCopy')
body=change(body,'    assert(cod1LocoResources.count==263&&',r'''    GscActorLeafSelection mask=G_Cod1GscPreparedActorLeaves(&b,v.declared);
    assert(mask.program==v.program&&mask.source==v.source&&mask.declared==2077&&mask.definition);
    unsigned loaded=0;
    for(unsigned n=1;n<C1GA_COUNT;n++){
        if(!(mask.leaves[(n-1)>>5]&(UINT32_C(1)<<((n-1)&31))))continue;
        assert(cod1LocoResources.metadata[n]&&cod1LocoResources.leaf[n].root&&cod1LocoResources.leaf[n].body);
        loaded++;
    }
    printf("retained %u total %u rows %u\\n",mask.count,cod1LocoResources.count,mask.nodes);
    assert(loaded==mask.count&&cod1LocoResources.count>=263&&'''.replace('\\\\n','\\n'))
put('probe.c',body.encode())
""")
a=change(a,"put('vfs.py',unique(previous('vfs.py'),'len(runs)==22','len(runs)==24').encode())",r"""
vfs=previous_file(480,'vfs.py')
vfs=vfs[:vfs.index('assert not chain')]+'''assert not chain and len(runs)==24
def summary(c):
    return dict(reads=len(c),unique=len(set(x[0] for x in c)),bytes=sum(x[2] for x in c),
                sequence=digest(json.dumps(c,separators=(',',':')).encode()))
step=len(runs)//2
assert all(c==runs[(k//step)*step] for k,c in enumerate(runs))
obs=dict(cases=len(runs),profiles=[summary(runs[0]),summary(runs[step])])
'''+vfs[vfs.index("Path(kind+'-clips.json')"):]
put('vfs.py',vfs.encode())
""")
a=change(a,"put('map.c',",r"""
missing=json.loads((w/'INDEX.json').read_bytes())['absent']
exclude='||'.join('row.ordinal=='+str(n) for n in missing)
src=change(src,"if(row.flags&1||","if("+exclude+"||row.flags&1||")
put('map.c',""")
exec(a)
put('REQUESTED.json',previous_file(512,'REQUESTED.json').encode())
comp=previous_file(488,'compare.inc')
comp=change(comp,'failAt[]={0,0,1,3,3,5,4,1,3}','failAt[]={0,0,1,3,3,5,4,1,3,0,0,0}')
comp=change(comp,'assert(invokes==(failAt[fault]?failAt[fault]:5)&&installed==(failAt[fault]?failAt[fault]-1:5));',
'''if(fault>=9)assert(invokes==1&&installed==1);
    else assert(invokes==(failAt[fault]?failAt[fault]:5)&&installed==(failAt[fault]?failAt[fault]-1:5));''')
comp=change(comp,'changed==(fault>1&&fault!=7)','changed==(fault>1&&fault<9&&fault!=7)')
put('compare.inc',comp.encode())
