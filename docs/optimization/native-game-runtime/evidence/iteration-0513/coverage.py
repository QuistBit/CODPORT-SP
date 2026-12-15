from pathlib import Path
import json
w=Path('build/native-game-runtime/iteration-0513')
def read(p):return (w/p).read_text(encoding="utf-8-sig")
def put(p,t):
    b=t.encode()
    if __name__=='verify':assert (w/p).read_bytes()==b,p
    else:(w/p).write_bytes(b)
def change(t,x,y):
    assert t.count(x)==1,x
    return t.replace(x,y)
items=json.loads(read('REQUESTED.json'))['records']
assert len(items)==42 and len(set(k['ordinal'] for k in items))==42
put('requested.inc','static const unsigned sequence[]={'+','.join(str(k['ordinal']) for k in items)+'};\n')
put('requested_support.inc',change(read('support.inc'),'source[3072]','source[8192]'))
s=read('map.c')
s=change(s,'#include "support.inc"','#include "requested_support.inc"\n#include "requested.inc"')
s=s[:s.index('    k=272;')]+r'''    snprintf(ai,sizeof(ai),"#using_animtree(\"generic_human\");\nmain(){level.a=self;} precache(){} spawner(){}");
    snprintf(initScript,sizeof(initScript),"#using_animtree(\"generic_human\");\nmain(){}");
    snprintf(source,sizeof(source),"#using_animtree(\"generic_human\");\nseed(){level.seed=41;}main(){");
    for(k=0;k<42;k++){
        size_t used=strlen(source);
        CHECK(gsc_animation_catalog_entry(cat,sequence[k]-1,&row)&&row.ordinal==sequence[k]&&!row.flags);
        int n=snprintf(source+used,sizeof(source)-used,"level.a SetAnimKnobRestart(%%%s,1,.1,0);",row.name);
        CHECK(n>0&&used+n+32<sizeof(source));
    }
    strcat(source,"level.end=1;wait 0.05;}");
    gsc_animation_catalog_free(cat);
'''+s[s.index('    initCalls=returns='):]
s=change(s,'for(fault=0;fault<12;fault++){wide=!!backend;run();}','{fault=0;wide=1;run();}')
s=change(s,'    CHECK(rc==(fault<2)&&timing.state==(rc?GSC_SESSION_RUNNING:GSC_SESSION_FAILED));',
'''    CHECK(rc==WANT_RESOURCES&&invokes==(rc?42:1)&&timing.state==(rc?GSC_SESSION_RUNNING:GSC_SESSION_FAILED));''')
put('requested_map.c',s)
c=change(read('compare.inc'),'static unsigned targets[]={273,273,282,284,273};',
'''#include "requested.inc"
#define targets sequence
static unsigned present;''')
c=c[:c.index('static void begin_call(')]+c[c.index('GscActorCatalogView ProbeMapReceiverView('):]
c=change(c,'    assert(v.rows_available==!wide);',r'''    assert(v.rows_available==!wide);
    present=0;
    for(unsigned j=0;j<42;j++){
        C1MapClipRead info={0};
        unsigned n=sequence[j];
        int ready=ActorMapClipRead(n,77,&info);
        if(ready)present++;
        assert(ready==!!cod1LocoResources.metadata[n]);
    }
    printf("catalog %u clips %u requested 42 present %u\n",v.nodes,cod1LocoResources.count,present);
    assert(present==(WANT_RESOURCES?42:0));''')
c=c[:c.index('static void retire_test(void){')]+r'''static void retire_test(void){
    assert(installed==present&&invokes==(present?42:1));
    check_projection();
    assert(G_Cod1ActorRelease(&lease,NULL,0));
    assert(!ActorMapTreeForLease(&lease)&&!cod1GenericActors->used);
    ActorPoolReset();ActorGenericReset();assert(!cod1MapTrees.ready&&!cod1ActorXAnim->tree.slots);
    printf("retired %u / %u\n",installed,present);
}
'''
put('requested_compare.inc',c)
p=change(read('probe.c'),'#include "compare.inc"','#include "requested_compare.inc"')
p=p[:p.index('void map_observe(void){')]+'''void map_observe(void){}
'''+p[p.index('void publish('):]
p=p[:p.index('    assert(q->method==')]+r'''    assert(q->method==GSC_ACTOR_ANIMATION_KNOB_RESTART);
    assert(invokes<42&&q->animation[0].ordinal==sequence[invokes]&&q->now_ms==level.time);
    assert(q->scalar_bits[0]==0x3f800000&&q->scalar_bits[1]==0x3dcccccd&&!q->scalar_bits[2]);
    assert(q->runtime_identity==ready.instance&&q->catalog_identity==ready.space&&liveActor(&q->entity,45));
    ++invokes;seen=0;
    int ok=an->invoke(an->user,q,why,cap,cur,p);
    assert(ok==WANT_RESOURCES&&seen==(ok?4:1));
    if(ok){
        const c1XAnimRow_t*row=C1XAnimGet(&cod1ActorXAnim->tree,q->animation[0].ordinal);
        assert(row&&row->server.goalWeight==1&&!row->server.rate&&!row->server.phase);
        if(!installed){identity=cod1ActorXAnim->identity;storage=cod1GenericActors->nodes;assert(identity&&storage);}
        ++installed;
    }
    check_projection();
'''+p[p.index('    return ok;\n}\nvoid finish('):]
put('requested_probe.c',p)
cmd=read('probe.cmd')
cmd=cmd[:cmd.index('set "N=map.c')]+cmd[cmd.index('cl %F% %A% /Fe'):]
cmd=change(cmd,'/Fe%K%\\test.exe %N%','/DWANT_RESOURCES=1 /Fe%K%\\coverage.exe requested_map.c requested_probe.c')
cmd=change(cmd,'> %K%\\compile.log','> %K%\\coverage.log')
cmd=cmd.replace('vfs.py','requested_vfs.py').replace('%K%.txt','coverage-%K%.txt')
put('coverage.cmd',cmd)
v=read('vfs.py').replace("'test.exe'","'coverage.exe'").replace('len(runs)==24','len(runs)==2').replace("Path(kind+'-clips.json')","Path('coverage-'+kind+'-clips.json')")
put('requested_vfs.py',v)
