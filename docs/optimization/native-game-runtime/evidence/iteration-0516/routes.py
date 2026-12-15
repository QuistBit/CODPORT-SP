from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0516')
ev=Path('docs/optimization/native-game-runtime/evidence')
def prior(n,f):
    p=ev/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(raw).hexdigest()==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]['sha256']
    return raw.decode()
def change(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
def put(name,t):
    b=t.encode()
    if __name__=='verify':assert (w/name).read_bytes()==b,name
    else:(w/name).write_bytes(b)
def read(k):return (w/k).read_text(encoding="utf-8-sig")
p=read('probe.c')
p=change(p,'#include "observer.inc"','#include "path.inc"')
p=change(p,';start_stance();',';start_path(session,id,v);')
p=change(p,'    level.spawning=qfalse;', '    level.spawning=qfalse;G_Cod1EntityMapReady();assert(cod1EntityReady);')
put('route_actor.c',p)
s=read('map.c')
s=change(s,'#include "samples.inc"','''extern void nodes_retired(void);
static const char*script_text(int k){
    if(k)return "a=level.a;v=a isstanceallowed(\\"stand\\");";
    return "a=level.a;"
        "v=a isstanceallowed(\\"stand\\");v=a isstanceallowed(\\"crouch\\");v=a isstanceallowed(\\"prone\\");"
        "v=a isstanceallowed(\\"stand\\");v=a isstanceallowed(\\"crouch\\");v=a isstanceallowed(\\"prone\\");"
        "v=a isstanceallowed(\\"stand\\");v=a isstanceallowed(\\"crouch\\");v=a isstanceallowed(\\"prone\\");"
        "v=a isstanceallowed(\\"stand\\");v=a isstanceallowed(\\"crouch\\");v=a isstanceallowed(\\"prone\\");";
}''')
s=change(s,'samples[fault].script','script_text(fault)')
s=s[:s.index('    printf("vm=')]+r'''    printf("vm=%d case=%d rc=%d state=%d reason=%s\n",backend,fault,rc,timing.state,error);
    CHECK(hooks==1&&entries==1&&initCalls==1&&returns==1&&!timing.busy);
    CHECK(rc==!fault&&timing.state==(rc?GSC_SESSION_RUNNING:GSC_SESSION_FAILED));
    CHECK(reads==releases);
    finish();CHECK(gsc_session_destroy(s,NULL,0));nodes_retired();
}
int main(void){
    _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);scenario=3;
    for(backend=0;backend<2;backend++)for(fault=0;fault<9;fault++)run();
    puts("PASS 18");return 0;
}
'''
put('route_map.c',s)
stage=prior(506,'stage.c')
stage=stage[:stage.index('unsigned peek_chain')]+'''extern int fault;
void bind_owner(void);
void path_changed(void);
'''+stage[stage.index('static C1DPGraphCandidate*read_rows'):stage.index('void open_world')]+stage[stage.index('void bind_stage('):stage.index('    assert(peek_chain()')]
stage=change(stage,'    G_Cod1NodeRegistryClear();','    g_cod1MapEntities=qtrue;G_Cod1NodeRegistryClear();')
o=prior(506,'stage.c')
stage+='''    ++currents;
    if(fault==1)++cod1GraphTopologyRevision;
    if(fault==2)G_Cod1NodeGraphStageClear();
    if(fault==3)level.time+=50;
    if(fault==4)path_changed();
    if(fault==5)++out->incarnation;
    return 1;
}
uint64_t prepare_path'''+o[o.index('(GscSession*s',o.index('void prepared(')):o.index('    if(mode==4)')]+o[o.index('    stamp=++cod1GraphSerial;'):o.index('    currents=0;invalid_call();')]+r'''    currents=0;return stamp;
}
void nodes_retired(void){
    assert(!cod1GraphBusy&&!cod1NodeBusy&&!cod1GraphStaged&&!cod1GraphPrepared&&!cod1GraphPublished);
    printf("resources=%u retired=1\n",currents);
    assert(currents==(fault==0?12:fault>5?0:1));
}
'''
put('route_stage.c',stage)
objs=read('objects.rsp').splitlines()
remaining=[x for x in objs if not x.endswith('/g_spawn.obj"')]
assert len(remaining)==56
put('route.rsp','\n'.join(remaining)+'\n')
v=change(read('vfs.py'),"Path(kind)/'test.exe'","Path(kind+'-path')/'test.exe'")
v=change(v,'len(runs)==86','len(runs)==18')
v=change(v,"kind+'-clips.json'","kind+'-path-clips.json'")
put('routes_vfs.py',v)
model=json.loads(prior(504,'SORT.json'))['levels']['pathfinder']
sortedRows=(w.parent/'iteration-0504/pathfinder.sorted').read_bytes()
assert model['count']==1057
for raw,k in [(sortedRows[:116*1057],'sorted'),(sortedRows[116*1057:],'order')]:
    assert hashlib.sha256(raw).hexdigest()==model[k]['sha256']
for i,j,f in [(0,1007,0),(23,26,4),(178,4,24)]:
    assert int.from_bytes(sortedRows[116*i+40:116*i+42],'little')==j
    assert int.from_bytes(sortedRows[116*i+42:116*i+44],'little')==f
print('verified 1057',model['sorted']['sha256'])
