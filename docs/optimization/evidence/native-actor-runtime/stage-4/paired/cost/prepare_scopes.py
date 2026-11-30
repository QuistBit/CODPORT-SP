"""Build the Stage 4 diagnostic source copy from its original checked-in sources."""
from pathlib import Path
import argparse
import json
import re
import runpy
import shutil

codes={
20:"CGSP_Receive",21:"CGSP_Model",22:"CGSP_Endpoint",23:"CGSP_UpdateSnapshotClocks",
24:"CGSP_ApplyPublication",25:"C1SP_AdvanceClient",26:"CGSP_CompareCurrentPose",27:"CGSP_Render",
28:"CGSP_Sample_server",29:"CGSP_Sample_client",30:"CGSP_SourceNodes",31:"CGSP_FixedNodes",
32:"CGFA4_SamplePose_legacy",33:"CGFA4_SamplePose_shadow",34:"CGAP32_Tree",
35:"CGAP32_Skeleton",36:"CG_BlendActorPose",37:"actual_renderer_submit",
38:"accepted_wire_presentation",39:"accepted_legacy_shadowed",40:"CGFA4_SourceDecoded",
41:"CGSP_Compare",42:"CGFA4_Pose_cached_or_sample",43:"CGFA4_Entity"
}
def change(s,old,new):
    if s.count(old)!=1:raise AssertionError((old,s.count(old)))
    return s.replace(old,new)
def wrap(s,name,ret,args,code,owner="-1",version="-1"):
    pattern=r"(?m)^((?:static\s+)?"+re.escape(ret)+r"\s*"+name+r"\s*\([^{};]*?\))\s*\{"
    m,=re.finditer(pattern,s)
    depth=1;exitpos=m.end()
    while depth:
        ch=s[exitpos];exitpos+=1
        if ch=="{":depth+=1
        if ch=="}":depth-=1
    signature=m.group(1)
    result="" if ret=="void" else ret+" result;\n"
    call=("result=" if ret!="void" else "")+f"{name}_perf_original({args});"
    end=f"cgperf_end(p);"+("return result;" if ret!="void" else "")
    impl=signature.replace(name+"(",name+"_perf_original(")
    if impl==signature:raise AssertionError(signature)
    wrapper=(f"\n{signature}{{cgperf_span p=cgperf_begin({code},{owner},{version});{result}{call}{end}}}\n")
    return s[:m.start()]+impl+"{"+s[m.end():exitpos]+wrapper+s[exitpos:]
def setup(inputs):
    cgame=inputs/"src/cgame"
    h=r'''
#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
typedef void (__cdecl *cgperf_fn)(int,int,int,int);
typedef struct {int code,oldActor,oldVersion;} cgperf_span;
static cgperf_fn cgperf_sink;
static int cgperf_looked,cgperf_actor=-1,cgperf_version=-1;
static void cgperf_event(int code,int edge,int a,int v){
    if(!cgperf_looked){cgperf_looked=1;cgperf_sink=(cgperf_fn)GetProcAddress(GetModuleHandleA(NULL),"C1SPPerfEvent");}
    if(cgperf_sink)cgperf_sink(code,edge,a,v);
}
static cgperf_span cgperf_begin(int code,int a,int v){
    cgperf_span p={code,cgperf_actor,cgperf_version};
    if(a>=0)cgperf_actor=a;if(v>=0)cgperf_version=v;
    cgperf_event(code,1,cgperf_actor,cgperf_version);return p;
}
static void cgperf_end(cgperf_span p){
    cgperf_event(p.code,-1,cgperf_actor,cgperf_version);cgperf_actor=p.oldActor;cgperf_version=p.oldVersion;
}
'''
    (cgame/"cg_stage4_performance.inc").write_text(h)
    p=cgame/"cg_ents.c";s=p.read_text();p.write_text(change(s,'#include "cg_local.h"','#include "cg_local.h"\n#include "cg_stage4_performance.inc"'))
    specs={
      "cg_cod1_face_unmounted_actor.inc":[
        ("CGFA4_SamplePose","int","lease,r,fixed,source,controller,state","(lease->presentation?33:32)","lease->actor.number","lease->actor.cod1TurretActorVersion"),
        ("CG_BlendActorPose","void","out,next,f",36,"out->ownerNum","-1"),
        ("CGFA4_Pose","cgfa4Endpoint_t *","lease,r",42,"lease->actor.number","lease->actor.cod1TurretActorVersion"),
        ("CGFA4_Entity","int","cent",43,"cent?cent->currentState.number:-1","cent?cent->currentState.cod1TurretActorVersion:-1")],
      "cg_cod1_shared_pose.inc":[("CGSP_Receive","void","snap,side",20),("CGSP_Model","int","ep,resource",21,"ep->read.slot","ep->object.version"),
        ("CGSP_Endpoint","cgspEndpoint_t *","l,r,legacy",22,"l->actor.number","l->actor.cod1TurretActorVersion"),
        ("CGSP_Sample","int","lease,resource,o,rows,client,pose","(client?29:28)","o->key.slot","o->version"),
        ("CGSP_Compare","int","a,b,maxPos,maxQuat",41,"a->ownerNum","-1"),
        ("CGSP_Render","void","l,r,a,b,blended,submitted",27,"l->actor.number","l->actor.cod1TurretActorVersion")],
      "cg_cod1_shared_client_frame.inc":[("CGSP_UpdateSnapshotClocks","void","snap",23),
        ("CGSP_ApplyPublication","int","owner,q,o",24,"q->slot","o->version"),
        ("CGSP_CompareCurrentPose","void","lease,resource,a,b",26,"lease->actor.number","lease->actor.cod1TurretActorVersion")],
      "cg_cod1_shared_pose_rows.h":[("CGSP_SourceNodes","int","rows,count,client,out",30),("CGSP_FixedNodes","int","rows,count,client,overlayOwnsHighPhases,slots,out",31)],
      "cg_cod1_anim_profile32.inc":[("CGAP32_Tree","int","b,n,count,out,capacity",34),("CGAP32_Skeleton","int","r,a,n,out",35)],
    }
    for name,spec in specs.items():
        p=cgame/name;s=p.read_text()
        for args in spec:s=wrap(s,*args)
        if name=="cg_cod1_face_unmounted_actor.inc":
            old="ok=trap_R_AddCod1TurretActorToScene(&state)==1;"
            new="{cgperf_span first=cgperf_begin(37,s->number,s->cod1TurretActorVersion);"+old+"cgperf_end(first);if(ok)cgperf_event(38,0,s->number,s->cod1TurretActorVersion);}"
            s=change(s,old,new)
        if name=="cg_cod1_shared_pose.inc":
            old="cgspStats.legacySubmissions++;"
            if not 1<=s.count(old)<=2:raise AssertionError(old)
            s=s.replace(old,"cgperf_event(39,0,l->actor.number,l->actor.cod1TurretActorVersion);"+old)
        if name=="cg_cod1_shared_client_frame.inc":
            old="C1SP_AdvanceClient(owner->rows,o.count,cgspFrameMsec*.001f,CGSP_NoteLookup,NULL,&queue)"
            call=r'''static int cgperf_advance(cgspClockOwner_t *owner,const c1spObject_t *o,c1spEventQueue_t *queue){
                cgperf_span p=cgperf_begin(25,o->key.slot,o->version);
                int ok=C1SP_AdvanceClient(owner->rows,o->count,cgspFrameMsec*.001f,CGSP_NoteLookup,NULL,queue);
                cgperf_end(p);return ok;
            }
'''
            s=call+change(s,old,"cgperf_advance(owner,&o,&queue)")
        p.write_text(s)
    p=cgame/"cg_cod1_source_pose.inc";s=p.read_text()
    found=re.search(r"CGFA4_SourceDecoded\s*\(([^)]*)\)",s).group(1)
    names=[re.search(r"(\w+)\s*(?:\[[^]]*\])?\s*$",val).group(1) for val in found.split(",")]
    p.write_text(wrap(s,"CGFA4_SourceDecoded","int",",".join(names),40,"l->actor.number","l->actor.cod1TurretActorVersion"))
def edit(src, old, new):
    assert src.count(old)==1,old
    return src.replace(old,new)


def function(src,name,typ,params,code):
    pat=re.compile(r'^(?P<storage>(?:static )?)'+typ+r' '+name+r'\((?P<signature>[^{};]+)\)\s*\{',re.M)
    def replace(match):
        sig=match['signature'];body='Perf_'+name
        call=f'{body}({params})'
        begin=f'C1SPPerfEvent({code},1,-1,-1);';end=f'C1SPPerfEvent({code},-1,-1,-1);'
        line=begin+ (call+';'+end if typ=='void' else f'{typ} value={call};'+end+'return value;')
        return f'static {typ} {body}({sig});\n{match["storage"]}{typ} {name}({sig}) {{{line}}}\nstatic {typ} {body}({sig}) {{'
    src,n=pat.subn(replace,src)
    assert n==1,name
    return src



def prepare(checkout, private):
    audit=runpy.run_path(str(checkout/'tools/tests/prepare_actor_audit.py'))
    audit['SCOPES']['xanim']+=' C1AST14_SampleBones'
    audit['write_tree'](checkout,private)
    kit=checkout/'tools/tests/actor_owner_observer'
    runpy.run_path(str(kit/'prepare_shared_observer.py'))['apply'](private,False)
    setup(private)
    inc=private/'src/server/sv_cod1_shared_dobj.inc'
    src=inc.read_bytes().decode('latin1').replace('\r\n','\n')
    for name,typ,argv,code in [
        ('SV_C1SP_Begin','void','message,time,frame',2),('SV_C1SP_End','int','',3),
        ('C1SP_ServerPut','int','o,rows',4),('C1SP_Stamp','uint64_t','message,time',5),
        ('C1SP_ClientCurrent','int','slot,q,o',6),('C1SP_ClientRead','int','q,o,rows,capacity',7),
        ('C1SP_ClientModel','int','q,out',8),('SP_Composition','int','m,s',9),
        ('SP_SnapshotEntity','void','e,model,s',10),('SP_ValidRows','int','rows,count',11),
        ('SP_Release','void','m',12)]:
        src=function(src,name,typ,argv,code)
    decl='extern void __cdecl C1SPPerfEvent(int,int,int,int);\n'
    inc.write_bytes((decl+src).encode('latin1'))

    main=private/'src/server/sv_main.c'
    src=main.read_bytes().decode('latin1')
    anchor='VM_Call(gvm, GAME_COD1_XANIM_PUBLISH, transfer ? 1 : 2, (int)C1SP_ABI);'
    decorated='C1SPPerfEvent(1,1,-1,-1);'+anchor+'C1SPPerfEvent(1,-1,-1,-1);'
    main.write_bytes((decl+edit(src,anchor,decorated)).encode('latin1'))
    recorder=private/'src/win32/actor_owner_observer.c'
    src=edit(recorder.read_bytes().decode('latin1'),'    LARGE_INTEGER q;',
             '    LARGE_INTEGER q;\n    if(type==7)C1SPPerfFrame(arg);')
    recorder.write_bytes(('extern void C1SPPerfFrame(int);\n'+src).encode('latin1'))
    observer='src/win32/stage4_shared_perf.c'
    shutil.copyfile(Path(__file__).with_name('stage4_shared_perf.c'),private/observer)
    recipe=private/'tools/windows-x86.json'
    graph=json.loads(recipe.read_text())
    group,=[g for g in graph['wolf']['compile'] if 'src/win32/actor_owner_observer.c' in g['sources']]
    group['sources'].append(observer)
    graph['wolf']['objects'].append(observer)
    recipe.write_text(json.dumps(graph,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('checkout',type=Path)
    p.add_argument('private',type=Path)
    a=p.parse_args();prepare(a.checkout.resolve(),a.private.resolve())
