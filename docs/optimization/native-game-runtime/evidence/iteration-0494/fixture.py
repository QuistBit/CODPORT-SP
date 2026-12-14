from pathlib import Path
import hashlib,json
d=Path("docs/optimization/native-game-runtime/evidence/iteration-0480")
def previous(name):
    data=(d/name).read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==json.loads((d/'MANIFEST.json').read_bytes())['files'][name]['sha256']
    return data.decode()
recipe=previous("fixture.py").replace('iteration-0480','iteration-0494')
recipe=recipe.replace("iteration-0469","iteration-0494").replace("skip={'gsc_fixture','gsc_native_imports','gsc_session','g_cod1_entity_host'}","skip={'g_cod1_entity_host'}").replace('len(objs)==56','len(objs)==59')
exec(recipe)
def unique(t,a,b):
    assert t.count(a)==1
    return t.replace(a,b)
fs=unique(previous('filesystem.inc'),'    }else if(op!=G_PRINT)', '''    }else if(op==G_UNLINKENTITY){
        gentity_t*e=va_arg(ap,gentity_t*);
        assert(e==g_entities+144&&e->inuse&&!e->r.linked&&!e->neverFree);
        assert(BodyMemberAt(0,&cod1MapTrees.body->lease.entity)&&!cod1MapTrees.detached[0]);
        ++unlinks;
    }else if(op==G_COD1_DOBJ_BUILD){
        const cod1DObjBuild_t *q=va_arg(ap,const cod1DObjBuild_t*);
        result=server_build(q,va_arg(ap,cod1DObjSummary_t*));
    }else if(op==G_COD1_DOBJ_FREE||op==G_COD1_SPATIAL_ACTOR_UNLINK){
        result=dispatch(op,va_arg(ap,void*));
    }else if(op!=G_PRINT)''')
put('filesystem.inc',('static int unlinks;\nint server_build(const cod1DObjBuild_t*,cod1DObjSummary_t*);\nstatic int dispatch(int,void*);\n'+fs).encode())
d=d.parent/'iteration-0478'
extra=previous('map.c')
extra=extra[extra.index('    if(scenario){'):extra.index('#include "select.inc"')].replace('if(scenario){','if(wide){')
d=d.parent/'iteration-0480'
src=previous('map.c')
src=unique(src,'    gsc_animation_catalog_free(cat);','''    GscAnimationCatalogEntry left,right;
    CHECK(gsc_animation_catalog_entry(cat,281,&left)&&gsc_animation_catalog_entry(cat,283,&right));
    CHECK(left.ordinal==282&&right.ordinal==284&&!left.flags&&!right.flags);
    gsc_animation_catalog_free(cat);''')
src=unique(src,'scenario==1?"self setanim(a);":""','""')
src=unique(src,'scenario==2?"self setanim(a);":""','""')
src=src[:src.index('    snprintf(source,')]+r'''    snprintf(source,sizeof(source),"#using_animtree(\"generic_human\");\nseed(){level.seed=41;}main(){a=%%%s;level.a setanim(a,1,0.2,1);%slevel.end=1;wait 0.05;}",row.name,fault>=0?"level.a setproneanimnodes(-45,45,%prone_legsdown,%prone_legsstraight,%prone_legsup);level.a updateprone(%prone_shootfeet_straight45up,%prone_shootfeet_straight45down,1,0.1,1);":"");
'''+extra+src[src.index('    initCalls=returns='):]
src=src[:src.index('    CHECK(hooks==1')]+'''    CHECK(hooks==1&&entries==1&&initCalls==1&&returns==1);
    CHECK(accepted==invokes&&validations==invokes&&!injected&&!timing.busy);
    CHECK(rc==1&&timing.state==(rc?GSC_SESSION_RUNNING:GSC_SESSION_FAILED));
'''+src[src.index('    CHECK(reads==releases);'):]
src=unique(src,'for(backend=0;backend<2;backend++)for(scenario=0;scenario<11;scenario++)run();','''scenario=3;
    for(backend=0;backend<2;backend++)for(fault=0;fault<9;fault++){if(fault==3||fault==5||fault==7)continue;wide=!!backend;run();}''')
put('map.c',('int wide,fault;\n'+src).encode())
body=previous('probe.c')
body=unique(body,'    assert(G_Cod1ActorPlacedMapResourcesLoad(&b));','    load_test(&b);')
body=body[:body.index('void prepared(')]+body[body.index('int liveActor('):]
body=unique(body,'#include "bridge.inc"','''#undef G_Cod1MapReceiverView
#define G_Cod1MapReceiverView ObserveView
#include "bridge.inc"
#undef G_Cod1MapReceiverView
#define G_Cod1MapReceiverView ProbeMapReceiverView''')
body=body[:body.index('void map_observe(void){')]+'''#include "compare.inc"
void map_observe(void){

}
'''+body[body.index('void publish('):]
body=body[:body.index('    assert(validations==1&&accepted==1')]+'''    assert(validations==invokes+1&&accepted==validations&&cur(p)==1);
    assert(q->now_ms==level.time);
    assert(q->runtime_identity==ready.instance&&q->catalog_identity==ready.space&&liveActor(&q->entity,45));
    begin_call(q,cur,p);
    int ok=an->invoke(an->user,q,why,cap,cur,p);
    end_call(q,cur,p,ok);
    return ok;
}
void finish(void){
    assert(lastCurrent&&!lastCurrent(lastNonce));
    retire_test();
    assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}
'''
put('probe.c',body.encode())
vfs=unique(previous('vfs.py'),"k.startswith('xanim/')","k.startswith(('xanim/','xmodel/','xmodelparts/'))")
vfs=unique(vfs,"if line.startswith(b'vm='):","if line.startswith(b'owner '):")
vfs=vfs[:vfs.index('assert not chain')]+'''assert not chain and len(runs)==12 and runs[:6]==runs[6:]
assert all(c[:263]==runs[0][:263] for c in runs)
obs=dict(cases=12,unique=len(cache),reads=[len(c) for c in runs],clips=digest(json.dumps(runs[0][:263],separators=(',',':')).encode()),models=[c[263:] for c in runs[:6]])
Path(kind+'-clips.json').write_bytes((json.dumps(obs,indent=2)+'\\n').encode())
'''
put('vfs.py',vfs.encode())
cmd=previous('probe.cmd').replace('iteration-0480','iteration-0494')
cmd=unique(cmd,' %N% %S% @objects.rsp',' %N% @objects.rsp')
cmd=unique(cmd,'set "N=map.c probe.c"',r'set "N=map.c probe.c server.c /I%G%\..\server"')
put('probe.cmd',cmd.encode())
parts=[];refs=[]
def server(file,*ranges):
    for start,end in ranges:part('../../server/'+file,start,end)
server('sv_game.c',(68,74),(84,89))
server('sv_world.c',(38,43),(87,92))
server('sv_cod1_spatial.inc',(5,14),(23,25),(33,61),(74,100))
server('sv_world.c',(194,224))
server('sv_cod1_spatial.inc',(514,529))

server('sv_cod1_dobj.inc',(5,5),(9,99))
server('sv_cod1_script_playback.inc',(4,34))
server('sv_cod1_dobj.inc',(109,155),(157,204),(229,231),(233,278),(315,461),(481,573),(623,662))
put('server.inc',b'\n'.join(parts))
parts=[]
server('sv_cod1_shared_dobj.inc',(1,403))
put('history.inc',b'\n'.join(parts))
parts=[]
server('sv_cod1_frame_work.inc',(1,68))
put('frame.inc',b'\n'.join(parts))
parts=[]
part('../g_main.c',327,335)
put('boundary.inc',b'\n'.join(parts))
put('ranges.json',(json.dumps(refs,indent=1)+'\n').encode())
d=d.parent/'iteration-0476'
profiles=json.loads(previous("REFERENCE.json"))['cases']
assert len(profiles)==10 and sum(len(r['dist']) for r in profiles)==85
data=[]
def vec(row):
    return '{'+','.join(str(v)+'u' for v in row)+'}'
for row in profiles:
    fields=[str(row['cap']),str(row['slot']),str(len(row['dist'])),str(sum(1<<j for j in row['empty']))+'ull',vec(row['player']),'{'+','.join(map(vec,row['origins']))+'}',vec(row['dist'])]
    data.append('{'+','.join(fields)+'},')
put('profiles.inc',('\n'.join(data)+'\n').encode())
