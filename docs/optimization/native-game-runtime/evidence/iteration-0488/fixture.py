from pathlib import Path
import hashlib,json
d=Path("docs/optimization/native-game-runtime/evidence/iteration-0480")
def previous(name):
    data=(d/name).read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==json.loads((d/'MANIFEST.json').read_bytes())['files'][name]['sha256']
    return data.decode()
recipe=previous("fixture.py").replace('iteration-0480','iteration-0488')
recipe=recipe.replace("iteration-0469","iteration-0487").replace("skip={'gsc_fixture','gsc_native_imports','gsc_session','g_cod1_entity_host'}","skip={'g_cod1_entity_host','gsc_session'}").replace('len(objs)==56','len(objs)==58')
exec(recipe)
def unique(t,a,b):
    assert t.count(a)==1
    return t.replace(a,b)
put('filesystem.inc',previous('filesystem.inc').encode())
d=d.parent/'iteration-0478'
extra=previous('map.c')
extra=extra[extra.index('    if(scenario){'):extra.index('#include "select.inc"')].replace('if(scenario){','if(wide){')
d=d.parent/'iteration-0480'
src=previous('map.c')
src=unique(src,'    gsc_animation_catalog_free(cat);','''    GscAnimationCatalogEntry left,right;
    CHECK(gsc_animation_catalog_entry(cat,281,&left)&&gsc_animation_catalog_entry(cat,283,&right));
    CHECK(left.ordinal==282&&right.ordinal==284&&!left.flags&&!right.flags);
    gsc_animation_catalog_free(cat);''')
src=unique(src,'scenario==1?"self setanim(a);":""','fault==1?"self setanim(a,1,0.2,1);":""')
src=unique(src,'scenario==2?"self setanim(a);":""','fault==1?"self setanim(a,1,0.2,1);":""')
src=src[:src.index('    snprintf(source,')]+r'''    snprintf(source,sizeof(source),"#using_animtree(\"generic_human\");\nseed(){level.seed=41;}main(){a=%%%s;%slevel.a setanim(%%%s,1,0.2,1);level.a setanim(%%%s,1,0.2,1);level.a setanim(a,1,0.2,1);level.end=1;wait 0.05;}",row.name,fault==1?"":"level.a setanim(a,1,0.2,1);level.a setanim(a,1,0.2,1);",left.name,right.name);
'''+extra+src[src.index('    initCalls=returns='):]
src=src[:src.index('    CHECK(hooks==1')]+'''    CHECK(hooks==1&&entries==1&&initCalls==1&&returns==1);
    CHECK(accepted==invokes&&validations==invokes&&!injected&&!timing.busy);
    CHECK(rc==(fault<2)&&timing.state==(rc?GSC_SESSION_RUNNING:GSC_SESSION_FAILED));
'''+src[src.index('    CHECK(reads==releases);'):]
src=unique(src,'for(backend=0;backend<2;backend++)for(scenario=0;scenario<11;scenario++)run();','''scenario=3;
    for(backend=0;backend<2;backend++)for(fault=0;fault<9;fault++){wide=!!backend;run();}''')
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
    if(cod1MapReview&&calls!=invokes)inject();
}
'''+body[body.index('void publish('):]
body=body[:body.index('    assert(validations==1&&accepted==1')]+'''    assert(validations==invokes+1&&accepted==validations&&cur(p)==1);
    assert(q->method==GSC_ACTOR_ANIMATION_SET&&q->now_ms==level.time);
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
put('vfs.py',unique(previous('vfs.py'),'len(runs)==22','len(runs)==18').encode())
cmd=previous('probe.cmd').replace('iteration-0480','iteration-0488')
cmd=unique(cmd,' %N% %S% @objects.rsp',' %N% %V%/gsc_session.c @objects.rsp')
put('probe.cmd',cmd.encode())
