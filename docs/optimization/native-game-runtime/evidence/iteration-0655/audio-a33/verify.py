"""Static verification only. No target is executed."""
from prepare import *
import struct,re

def symbols(p):
    text=p.read_text(errors='replace')
    syms={}
    for name in 'Com_Quit_f SV_Shutdown CL_ShutdownCGame CL_Shutdown Com_Shutdown FS_Shutdown Sys_Quit'.split():
        va,=re.findall(r'\s_'+name+r'\s+([0-9a-fA-F]{8})\s+f\s+',text)
        syms[name]=int(va,16)
    return syms

def calls(p,s,extra):
    b=p.read_bytes()
    u=lambda i:struct.unpack_from('<I',b,i)[0]
    w=lambda i:struct.unpack_from('<H',b,i)[0]
    pe=u(60)
    assert b[:2]==b'MZ' and b[pe:pe+4]==b'PE\0\0' and w(pe+4)==0x14c
    assert w(pe+24)==0x10b and not w(pe+22)&0x2000
    assert b.count(b's_e0331Pcm')==1 and b.count(b'[E0331 PCM]')==2
    table=pe+24+w(pe+20)
    start=s['Com_Quit_f']
    rva=start-u(pe+52)
    pos,=[u(i+20)+rva-u(i+12) for i in range(table,table+40*w(pe+6),40)
          if u(i+12)<=rva<u(i+12)+u(i+16) and u(i+36)&0x20000000]
    # Exact MSVC layout of this pair. Conditional error branch skips to Sys_Quit.
    d=5 if extra else 0
    assert b[pos:pos+2]==b'\x83\x3d' and b[pos+6:pos+10]==bytes([0,0x75,30+d,0x68])
    trace={'SV_Shutdown':14,'CL_Shutdown':19+d,'Com_Shutdown':24+d,'FS_Shutdown':31+d,'Sys_Quit':39+d}
    if extra:trace['CL_ShutdownCGame']=19
    # push 1 follows the Com_Shutdown call, then stack cleanup after FS_Shutdown.
    assert b[pos+29+d:pos+31+d]==b'\x6a\x01' and b[pos+36+d:pos+39+d]==b'\x83\xc4\x08'
    for k,i in trace.items():
        assert b[pos+i]==(0xe9 if k=='Sys_Quit' else 0xe8)
        assert start+i+5+struct.unpack_from('<i',b,pos+i+1)[0]==s[k],k
    return dict(addresses=s,offsets=trace,exe=pin(p))

def full(root,w,kit):
    plan33=plan(root,w,kit,'compiled')
    logs=kit.parent/'logs'
    old=w/'build/worker/a23/set01'
    c=w/'build/worker/a31/set01'
    i=root/'build/native-game-runtime/iteration-0653'
    route={}
    for m,keys in [('wolf','win32/win_wndproc.c win32/win_main.c client/cl_main.c client/cl_cgame.c server/sv_main.c server/sv_init.c server/sv_game.c qcommon/vm.c qcommon/common.c qcommon/cmd.c qcommon/files.c qcommon/cod1_log_win.inc'),('cgame','cgame/cg_main.c cgame/cg_syscalls.c')]:
        src=read(i/(m+'-inputs.json'))
        for k in keys.split():
            route[k]=pin(i/'candidate-src/src'/k)
            assert src['src/'+k]==route[k]
    k='src/cgame/cg_cod1_turret_actor.inc'
    route[k]=pin(c/'inputs'/k)
    assert route[k]==read(here.parent/'audio-a30/RESULT.json')['bindings']['cgame'][k]['effective']
    cgame=pin(c/'bin/cgamex86.dll')
    assert cgame==read(here.parent/'audio-a31/RESULT.json')['dll']
    ops=read(logs/'operations.json')
    assert sorted(ops)==['cl','compiled','link','prepare']
    for k,t in ops.items():
        log=logs/(k+'.log')
        assert t['rc']==0 and pin(log)==t['log']
        if k in ('prepare','compiled'):assert read(log)==plan33
        cp=read(w/'build/worker/checkpoint-history'/t['record'])['last_operation']
        assert cp['exit_code']==0 and cp['name']=='A33 '+k and cp['logs'][0]['sha256']==pin(log)['sha256']
    files={k:pin(kit/k) for k in ['obj/common.obj','obj/common.json','cl.rsp','link.rsp','engine.map']}
    return dict(plan=plan33,operations=ops,files=files,cgame=cgame,source=route,
        procedures_lf={k:digest((here/k).read_bytes().replace(b'\r\n',b'\n')) for k in ('prepare.py','single.cmd','verify.py')},
        prior=calls(old/'bin/WolfSP.exe',symbols(old/'engine.map'),False),
        diagnostic=calls(kit/'bin/WolfSP.exe',symbols(kit/'engine.map'),True))

def standalone(p,val):
    z=val['diagnostic']
    assert pin(p)==z['exe'],'wrong ENGINE'
    assert calls(p,z['addresses'],True)==z

if __name__=='__main__':
    val=read(here/'RESULT.json')
    if len(sys.argv)==2:standalone(Path(sys.argv[1]),val)
    elif len(sys.argv)==3:assert full(Path(sys.argv[1]).resolve(),Path.cwd().resolve(),Path(sys.argv[2]).resolve())==val
    else:raise SystemExit('verify.py ENGINE | LEADER_ROOT KIT')
    print(json.dumps(val['diagnostic'],sort_keys=True))
