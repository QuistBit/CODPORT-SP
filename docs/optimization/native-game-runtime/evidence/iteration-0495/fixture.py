from pathlib import Path
import hashlib,json
d=Path("docs/optimization/native-game-runtime/evidence/iteration-0480")
def previous(name):
    data=(d/name).read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()==json.loads((d/'MANIFEST.json').read_bytes())['files'][name]['sha256']
    return data.decode()
recipe=previous("fixture.py").replace('iteration-0480','iteration-0495')
recipe=recipe.replace("iteration-0469","iteration-0495").replace("skip={'gsc_fixture','gsc_native_imports','gsc_session','g_cod1_entity_host'}","skip={'g_cod1_entity_host'}").replace('len(objs)==56','len(objs)==59')
exec(recipe)
def unique(t,a,b):
    assert t.count(a)==1
    return t.replace(a,b)
fs=unique(previous('filesystem.inc'),'    }else if(op!=G_PRINT)', '''    }else if(op==G_UNLINKENTITY){
        gentity_t*e=va_arg(ap,gentity_t*);
        assert(e==g_entities+144&&e->inuse&&!e->r.linked&&!e->neverFree);
        assert(BodyMemberAt(0,&cod1MapTrees.body->lease.entity)&&!cod1MapTrees.detached[0]);
        ++unlinks;
    }else if(op!=G_PRINT)''')
put('filesystem.inc',('static int unlinks;\n'+fs).encode())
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
src=src[:src.index('    snprintf(source,')]+r'''    snprintf(source,sizeof(source),"#using_animtree(\"generic_human\");\nseed(){level.seed=41;}main(){a=%%%s;level.a setanim(a,1,0.2,1);%sb=getent(\"actor\",\"targetname\");b setanim(a,1,0.2,1);level.end=1;wait 0.05;}",row.name,fault>=0?"level.a setproneanimnodes(-45,45,%prone_legsdown,%prone_legsstraight,%prone_legsup);level.a updateprone(%prone_shootfeet_straight45up,%prone_shootfeet_straight45down,1,0.1,1);":"");
'''+extra+src[src.index('    initCalls=returns='):]
src=src[:src.index('    CHECK(hooks==1')]+'''    CHECK(hooks==1&&entries==1&&initCalls==1&&returns==1);
    CHECK(accepted==invokes&&validations==invokes&&!injected&&!timing.busy);
    CHECK(rc==1&&timing.state==(rc?GSC_SESSION_RUNNING:GSC_SESSION_FAILED));
'''+src[src.index('    CHECK(reads==releases);'):]
src=unique(src,'for(backend=0;backend<2;backend++)for(scenario=0;scenario<11;scenario++)run();','''scenario=3;
    for(backend=0;backend<2;backend++)for(fault=0;fault<6;fault++){wide=!!backend;run();}''')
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
body=unique(body,'return serial==lease.serial&&ActorGoalLease(q,&l)&&!memcmp(&l,&lease,sizeof l);','''const cod1ActorLease_t*who=q->slot==144?&lease:&second;
    return serial==who->serial&&ActorGoalLease(q,&l)&&!memcmp(&l,who,sizeof l);''')
body=body.replace("liveActor(r,45)","liveActor(r,r->slot==144?45:46)")
body=body.replace("liveActor(&q->entity,45)","liveActor(&q->entity,q->entity.slot==144?45:46)")
put('probe.c',body.encode())
vfs=unique(previous('vfs.py'),"len(runs)==22","len(runs)==12")
put('vfs.py',vfs.encode())
cmd=previous('probe.cmd').replace('iteration-0480','iteration-0495')
cmd=unique(cmd,' %N% %S% @objects.rsp',' %N% @objects.rsp')
put('probe.cmd',cmd.encode())
