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
a=previous_file(488,'fixture.py').replace('iteration-0488','iteration-0512').replace('iteration-0487','iteration-0512')
a=change(a,"skip={'g_cod1_entity_host','gsc_session'}","skip={'g_cod1_entity_host','gsc_session','gsc_fixture'}")
a=change(a,"len(objs)==58","len(objs)==57")
a=change(a,'exec(recipe)',"""recipe=change(recipe,'2417,2436','2520,2539')
recipe=change(recipe,'1428,1458','1472,1502')
exec(recipe)
old=json.loads(previous_file(488,'parts.json'))
assert [r[3] for r in old]==[r[3] for r in refs],(old,refs)""")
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
exec(a)
comp=previous_file(488,'compare.inc')
comp=change(comp,'failAt[]={0,0,1,3,3,5,4,1,3}','failAt[]={0,0,1,3,3,5,4,1,3,0,0,0}')
comp=change(comp,'assert(invokes==(failAt[fault]?failAt[fault]:5)&&installed==(failAt[fault]?failAt[fault]-1:5));',
'''if(fault>=9)assert(invokes==1&&installed==1);
    else assert(invokes==(failAt[fault]?failAt[fault]:5)&&installed==(failAt[fault]?failAt[fault]-1:5));''')
comp=change(comp,'changed==(fault>1&&fault!=7)','changed==(fault>1&&fault<9&&fault!=7)')
put('compare.inc',comp.encode())
