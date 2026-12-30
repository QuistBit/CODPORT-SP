"""Verify the staged CGAME without running cl, link, the DLL or the game."""
from prepare import *
import struct,re,importlib.util
def headers(path):
    b=path.read_bytes()
    def u(pos):return struct.unpack_from('<I',b,pos)[0]
    def s(pos):return struct.unpack_from('<H',b,pos)[0]
    pe=u(60)
    assert b[:2]==b'MZ' and b[pe:pe+4]==b'PE\0\0'
    opt=pe+24
    assert s(pe+4)==0x14c and s(opt)==0x10b and s(pe+22)&0x2000
    sections=opt+s(pe+20)
    def off(v):
        for i in range(sections,sections+40*s(pe+6),40):
            if 0<=v-u(i+12)<u(i+16):return v-u(i+12)+u(i+20)
        raise ValueError(v)
    def string(v):
        i=off(v);return b[i:b.index(b'\0',i)].decode('ascii')
    e=off(u(opt+96));exports={}
    assert u(e+20)==u(e+24)==2
    for i in range(2):
        j=s(off(u(e+36))+i*2)
        assert j<2 and u(off(u(e+28))+4*j)
        exports[string(u(off(u(e+32))+i*4))]=u(e+16)+j
    assert set(exports)=={'dllEntry','vmMain'}
    imports=set();d=off(u(opt+104))
    while u(d+12):
        lib=string(u(d+12)).lower()
        at=off(u(d) or u(d+16))
        while u(at):
            v=u(at)
            imports.add(lib+'!'+(str(v&65535) if v>>31 else string(v+2)))
            at+=4
        d+=20
    return exports,imports
def strings(path):
    data=path.read_bytes()
    formats=re.findall(rb'\[A(?:28C|30C)\][ -~]+\n\x00',data)
    assert len(formats)==6
    expect={b'[A28C] B %u %u',b'[A28C] R %u%s',b'[A28C] E %u %u %u %u %u',
        b'[A30C] R %u %u %u%s',b'[A30C] B %u %u %llu %u',b'[A30C] E %u %u %u %u %u %u'}
    assert {f[:-2] for f in formats}==expect and b'[A30G]' not in data
    return canonical(sorted(f.decode() for f in formats))
def standalone(path,result):
    assert pin(path)==result['dll'] and strings(path)==result['format']
    names,imports=headers(path)
    assert names==result['exports'] and canonical(sorted(imports))==result['imports']
    assert result['abi']==[86,61] and result['protocol']==61
    assert all(v['rc']==0 for v in result['operations'].values())
def route(root,worker,kit):
    nr=root/'build/native-game-runtime'
    i=nr/'iteration-0653'
    p=read(i/'PAIR.json')
    assert p['experiment']=='E0655' and p['reuse']==pin(nr/'iteration-0647/PAIR.json')
    assert p['audio']['previous']==canonical(read(worker/'a10/inputs.json'))
    result=read(here.parent/'audio-a23/RESULT.json')
    assert result['engine']==p['artifacts']['WolfSP.exe']==pin(i/'audio/bin/WolfSP.exe')
    assert p['abi']==[86,61] and p['protocol']==61
    inp=read(worker/'a23/set01/INPUTS.json')
    assert canonical(inp)==result['archives']
    mapping=(worker/'a23/set01/engine.map').read_text()
    out={}
    for symbol,obj in [('CL_CgameSystemCalls','cl_cgame.obj'),('RE_AddCod1TurretActorToScene','renderer:tr_scene.obj'),
                       ('Com_Printf','common.obj'),('FS_Write','files.obj')]:
        assert re.search(r'\s_'+symbol+r'\s+\w+\s+f\s+'+re.escape(obj)+r'\s',mapping)
        k='iteration-0624/rebuilt/obj/'+('renderer/renderer.lib' if ':' in obj else 'wolf/'+obj)
        assert pin(nr/k)==inp[k]
        out[symbol]=dict(unit=obj,artifact=inp[k])
    code={}
    for group,names in [('wolf',['client/cl_cgame.c','qcommon/common.c','qcommon/files.c','qcommon/cod1_log_win.inc']),
                        ('renderer',['renderer/tr_cod1_turret_actor_submission.inc']),
                        ('cgame',['cgame/cg_main.c','cgame/cg_syscalls.c'])]:
        raw=read(i/(group+'-inputs.json'))
        for name in names:
            k='src/'+name
            path=i/'candidate-src'/k
            assert pin(path)==raw[k]
            code[path.name]=path.read_text()
    sceneDep=read(nr/'iteration-0624/rebuilt/obj/renderer/dependencies/tr_scene.c.json')['Data']
    assert any(Path(x).name=='tr_cod1_turret_actor_submission.inc' for x in sceneDep['Includes'])
    source=kit/'inputs/src/cgame'
    for k in ('cg_cod1_face_unmounted_actor.inc','cg_cod1_turret_actor.inc','cg_ents.c'):
        code[k]=(source/k).read_text()
    code['cg_view.c']=(worker/'a09/rsp01/units/cg_view/src/cgame/cg_view.c').read_text()
    def ordered(file,*tokens):
        text=code[file];pos=0
        for token in tokens:
            pos=text.index(token,pos)+len(token)
    ordered('cg_view.c','cg.clientFrame++;','if ( !cg.hyperspace )','CG_AddPacketEntities();')
    ordered('cg_ents.c','void CG_AddPacketEntities( void )','A30Start(cg.time,cg.clientFrame)','CG_AddCEntity( cent );','A30Finish(1);')
    ordered('cg_cod1_face_unmounted_actor.inc','ok=trap_R_AddCod1TurretActorToScene(&owner->visual)==1;',
            'A28Accepted(s,0','CG_BlendActorPose(&state','a28blend=1','A30CG(s,12,1);',
            'ok=trap_R_AddCod1TurretActorToScene(&state)==1;','A30CG(s,13,ok);',
            'A28Accepted(s,a28blend?2:1','if(a28blend)A28Accepted(n,3')
    ordered('cg_syscalls.c','syscall( CG_PRINT, fmt );','syscall(CG_COD1_TURRET_ACTOR_ADD,state')
    ordered('cl_cgame.c','VM_Call( cgvm, CG_SHUTDOWN );','case CG_PRINT:','Com_Printf( "%s", VMA( 1 ) );',
            'case CG_COD1_TURRET_ACTOR_ADD:', 'return RE_AddCod1TurretActorToScene(VMA(1));')
    fn=code['tr_cod1_turret_actor_submission.inc'].split('int RE_AddCod1TurretActorToScene(')[1].split('\n}')[0]
    assert fn.count('return 1;')==1 and fn.count('r_numentities++')==1 and 'frame->entities[r_numentities++]=entity;return 1;' in fn
    ordered('cg_main.c','char text[1024]','trap_Print( text );','void CG_Shutdown( void )','CG_Cod1TurretActorReset();')
    ordered('cg_cod1_turret_actor.inc','if(!a28.n&&!a28.bad)return;','memset(&a28,0,sizeof(a28));','A30Flush();A28Flush();')
    ordered('common.c','#define MAXPRINTMSG 4096','FS_Write( text, strlen( text ), logfile );','void QDECL Com_Printf','if ( rd_buffer )','Com_WriteLog( msg );')
    ordered('files.c','int FS_Write(','C1L_Matches(f)','C1L_Write(f,buffer')
    ordered('cod1_log_win.inc','if(written){c1log.head=','int C1L_Write(','int C1L_Flush(')
    return out
def full(root,w,kit):
    worker=w/'build/worker'
    logs=kit.parent/'logs'
    baseline=worker/'a09/rsp01/bin/cgamex86.dll'
    dll=kit/'bin/cgamex86.dll'
    obj=kit/'obj/cg_ents.obj'
    dep=kit/'obj/cg_ents.json'
    result=plan(root,w,kit)
    assert result==read(logs/'prepare2.log')
    assert pin(baseline)==result['baseline']
    a30=here.parent/'audio-a30'
    spec=importlib.util.spec_from_file_location('a30review',a30/'review.py')
    module=importlib.util.module_from_spec(spec)
    sys.path.insert(0,str(a30))
    spec.loader.exec_module(module)
    assert module.review(root,w,worker/'a30/overlay01',dep)==read(logs/'closure.log')==read(a30/'RESULT.json')['bindings']
    oldnames,oldimports=headers(baseline)
    names,imports=headers(dll)
    assert names==oldnames and not oldimports-imports
    extra=sorted(imports-oldimports)
    assert extra==['kernel32.dll!GetCurrentThread','kernel32.dll!GetThreadTimes'],extra
    assert strings(dll)==strings(obj)
    symbols=['_trap_R_AddCod1TurretActorToScene','_CG_AddPacketEntities','_CG_Cod1TurretActorReset','_CG_Printf',
             'A30Write','A28Flush','A28Accepted','A30Flush','A30Start','A30Finish']
    assert all(obj.read_bytes().count(s.encode())==1 for s in symbols)
    ops=read(logs/'operations.json')
    assert set(ops)=={'cl','link','closure','prepare2'}
    for k,v in ops.items():
        assert v['rc']==0 and pin(logs/(k+'.log'))==v['log']
    return dict(experiment='A31',base='E0649 to E0655',abi=[86,61],protocol=61,
        dll=pin(dll),object=pin(obj),dependencies=pin(dep),format=strings(dll),symbols=symbols,
        exports=names,imports=canonical(sorted(imports)),extra=extra,source=result,
        route=route(root,worker,kit),operations=ops,
        responses={k:pin(kit/(k+'.rsp'))for k in ('cl','link')},
        drivers={k:pin(here/k)for k in ('single.cmd','prepare.py','verify.py','counts.py')})
if __name__=='__main__':
    expected=read(here/'RESULT.json')
    if len(sys.argv)==2:standalone(Path(sys.argv[1]),expected)
    else:
        folder=Path(sys.argv[2]).resolve()
        assert full(Path(sys.argv[1]).resolve(),Path.cwd().resolve(),folder)==expected
        standalone(folder/'bin/cgamex86.dll',expected)
    print(json.dumps(expected['dll']))
