from pathlib import Path
w=Path('build/native-game-runtime/iteration-0459')
g=w/'candidate-src/src/game'
prev=w.parent/'iteration-0458/joint'
dest=w/'joint'
def read(p):return p.read_text(encoding="utf-8-sig")
def sub(t,a,b):
    assert t.count(a)==1,a
    return t.replace(a,b)
def put(p,b):
    if __name__=='__main__':
        p.parent.mkdir(parents=True,exist_ok=True)
        if not p.exists() or p.read_bytes()!=b:p.write_bytes(b)
    else:assert p.read_bytes()==b,p
for f in [*prev.glob('*.inc'),prev/'movement.c',*prev.glob('*.atr'),*(prev/'vfs').rglob('*')]:
    if f.is_file() and f.name not in ('life.inc','session_fixture.inc','player.inc'):
        put(dest/f.relative_to(prev),f.read_bytes())
spawn=read(g/'g_cod1_mapspawn.h')
origin=spawn[spawn.index('static void SP_cod1_script_origin('):spawn.index('static void SP_cod1_script_model(')]
life=read(prev/'life.inc')
life=sub(life,'#define SP_cod1_script_origin(e) abort()', '''static int g_cod1ScriptOriginCount;
#define Cod1PathEntityOriginBorn(e,r) ((void)0)
''' + origin)
life=sub(life,'used<4&&!strcmp(s,"script_model")','used<4&&(!strcmp(s,"script_model")||!strcmp(s,"script_origin"))')
put(dest/'life.inc',life.encode())
fixture=read(prev/'session_fixture.inc')
fixture=sub(fixture,'static int lookup(','''static GscEntityRef tailRef,kid;
static int lookup(''')
fixture=sub(fixture,'if(*found)*r=ref;', 'if(*found)*r=tailRef;')
put(dest/'session_fixture.inc',fixture.encode())
player=read(prev/'player.inc')
player=sub(player,'CHECK(G_Cod1EntityCapture(e,&tailRef)&&!G_Cod1PlayerLinkReady(&tailRef));',
           '''CHECK(G_Cod1EntityCapture(e,&tailRef)&&!G_Cod1PlayerLinkReady(&tailRef));
    CHECK(!EntityLinkCapable(&tailRef));''')
player=sub(player,'CHECK(level.time==17050);','CHECK(level.time==21950);')
put(dest/'player.inc',player.encode())
host=read(prev/'host.c')
host=sub(host,'static GscEntityRef kid,tailRef;','')
host=sub(host,'return p&&n==sizeof(GscEntityLinkRequest)&&!out&&!b&&err&&cap==256;',r'''const GscEntityLinkRequest *q=p;
    CHECK(p&&n==sizeof(*q)&&!out&&!b&&err&&cap==384);
    CHECK(q->child.epoch==ref.epoch && q->now_ms==level.time);
    unsigned slot=q->child.slot;
    CHECK(slot==0||slot==145);
    int unlink=q->operation==GSC_ENTITY_UNLINK;
    CHECK(level.time==(unlink?21950:17000));
    if(!unlink)CHECK(q->parent.slot==144&&q->parent.epoch==ref.epoch);
    if(q->operation==GSC_ENTITY_LINK_ATTACH){
        CHECK(q->argc==(slot?1:4)&&q->explicit_offsets==!slot);
        if(!slot)CHECK(!strcmp(q->tag,"TAG_player")&&!memcmp(q->origin,(float[3]){0},12)&&
            !memcmp(q->angles,(float[3]){0},12));
    }
    printf("link t=%d slot=%u operation=%d argc=%d tag=%s\n",level.time,slot,q->operation,q->argc,q->tag);
    ++requests;
    return 1;''')
host=sub(host,'static int ActorGoalBuffers','static unsigned requests,originVisits;\nstatic int ActorGoalBuffers')
host=sub(host,'#include "gsc_host/g_cod1_entity_links.inc"',r'''#include "gsc_host/g_cod1_entity_links.inc"
/* No receiver thread is started here. Fail if that boundary is crossed. */
static int unusedResolve(void *u,const GscEntityRef *q,GscEntityExecutionCertificate *out,char *err,size_t cap){
    abort();return 0;
}
const GscThreadEntityAuthorityHost *G_Cod1ScriptThreadAuthorityHost(void){
    static const GscThreadEntityAuthorityHost h={NULL,unusedResolve};return &h;
}
#include "gsc_host/g_cod1_select_thread_entities.inc"''')
host=sub(host,'static int step(int now,','static void birth459(void);\nstatic int step(int now,')
host=sub(host,'gscVehicleBankEpoch=gscTestMapEpoch;', 'gscVehicleBankEpoch=gscTestMapEpoch;\n        birth459();')
host=sub(host,'CHECK(r->playback.recordLive);',r'''CHECK(r->playback.recordLive);
        CHECK(G_Cod1EntityLinkPlayerBound(&tailRef)&&cod1LinkTags[0].index==2&&
                !Q_stricmp(cod1LinkTags[0].name,"tag_player"));
        CHECK(G_Cod1EntityCapture(g_entities+145,&kid)&&EntityLinkCapable(&kid));
        CHECK(cod1EntityLinks[145].parent.slot==144 && !cod1EntityLinks[145].named);
        CHECK(requests==4);''')
host=sub(host,'    if(slot!=144)return;',r'''    if(slot==145){
        if(level.time<21950){
            CHECK(G_Cod1EntityLinkRunEntity(e));
            CHECK(e->s.pos.trType==TR_INTERPOLATE);
            ++originVisits;
        }else CHECK(!cod1EntityLinks[145].parent.epoch);
        return;
    }
    if(slot!=144)return;''')
host=host[:host.index('static void visitTail(gentity_t *e){')]+r'''static void birth459(void){
    level.maxclients=1;
    g_entities[0].s.number=0;g_entities[0].inuse=qtrue;g_entities[0].client=g_clients;
    spawnHuman();
    CHECK(EntityLinkCapable(&tailRef));
    GscEntityRef stale=tailRef;
    ++stale.generation;
    CHECK(!EntityLinkCapable(&stale));
}
static void visitTail(gentity_t *e){
    CHECK(e==g_entities && G_Cod1LinkReadStamp(&tailRef));
    if(level.time==21950){
        CHECK(requests==6&&!G_Cod1EntityLinkPlayerBound(&tailRef));
        CHECK(!cod1EntityLinkHeads[144] && !cod1EntityLinks[145].parent.epoch);
        afterDetach(e);
        return;
    }
    CHECK(level.time<21950&&requests==4&&G_Cod1EntityLinkPlayerBound(&tailRef));
    float frame[12];
    CHECK(EntityLinkParentFrame(&tailRef,&ref,cod1LinkTags,G_Cod1LinkReadStamp(&tailRef),frame));
    memcpy(priorPos,e->client->ps.origin,12);
    checkHuman(e,frame);
    memcpy(held,e->client->ps.cod1LinkAngles,12);
    boundMode=e->client->ps.cod1LinkMode;
}
int scanReturn(int rc,cod1ScriptTagResult_t *out){return rc;}
'''+host[host.index('int gameCommand(int command,'):]
host=sub(host,'CHECK(gsc_session_select_r237_frame_buckets(session,error,sizeof(error)));',r'''CHECK(!GscSelectThreadEntities(session,error,sizeof(error)));error[0]=0;
    CHECK(gsc_session_select_r237_frame_buckets(session,error,sizeof(error)));
    CHECK(gsc_session_select_r243_thread_start(session,error,sizeof(error)));
    CHECK(gsc_session_select_r243_same_bucket_wait(session,error,sizeof(error)));
    CHECK(GscSelectThreadEntities(session,error,sizeof(error)));
    CHECK(!gsc_session_select_entity_links(session,G_Cod1EntityLinkHost(),error,sizeof(error)));error[0]=0;
    requests=originVisits=0;''')
host=sub(host,'t setmodel(\\"xmodel/c47\\");','t setmodel(\\"xmodel/parachute_animrig\\");')
host=sub(host,r'''"t useAnimTree(t.animtree);"''',r'''"t useAnimTree(t.animtree);"
        "o=spawn(\"script_origin\",(7,8,9));o linkto(t);"
        "p=getent(\"probe\",\"targetname\");p linkto(t,\"TAG_player\",(0,0,0),(0,0,0));"''')
host=sub(host,r'''else strcat(source,"t waittillmatch(\"scriptedanimdone\",\"end\");wait 0.1;t delete();}");''',
         r'''else strcat(source,"t waittillmatch(\"scriptedanimdone\",\"detach player\");p unlink();o unlink();"
        "t waittillmatch(\"scriptedanimdone\",\"end\");wait 0.1;o delete();t delete();}");''')
host=sub(host,'    lifecycle(scenario);',r'''    CHECK(!GscSelectThreadEntities(session,error,sizeof(error)));error[0]=0;
    lifecycle(scenario);
    CHECK(requests==6&&originVisits==99&&used==2);
    printf("requests=%u origin=%u player=%u detach=%u\n",requests,originVisits,goodTails,detachTails);''')
host=sub(host,'CHECK(wakes==1&&signals','CHECK(wakes==2&&signals')
host=sub(host,'int n;tape=', 'int n;frames=fopen("players.bin","wb");CHECK(frames);tape=')
host=sub(host,'{scenario=1;run();scenario=8;run();scenario=9;run();}','{scenario=1;run();}')
host=sub(host,'CHECK(nested458==6 && ftell(tape)==143*128*2);',r'''CHECK(nested458==2 && ftell(tape)==136*128*2);
    CHECK(spawnTails==2&&goodTails==198&&detachTails==2&&preCopy==198);
    CHECK(ftell(frames)==sizeof(playerState_t)*202);fclose(frames);''')
engine=read(prev/'engine.c')
engine=sub(engine,'if(ent->s.number==143){',r'''if(ent->s.number==145){assert(ent==SV_GentityNum(145)&&!ent->s.modelindex);ent->r.linked=qtrue;return;}
    if(ent->s.number==143){''')
for name,data in [('host.c',host),('engine.c',engine)]:put(dest/name,data.encode())
