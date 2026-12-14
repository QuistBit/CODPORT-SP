#include "entity.inc"
#include "pair.inc"
extern int mode;
void open_world(void);
static cod1ActorLease_t player,actor,other;
static GscEntityRef slot,peer;
static cod1ActorRecord_t*a;
static const Sample*item;
static cwDef_t resource;
static int stamp,prepareds,flashes,eyes,traces,areas,assetCalls,rev,recycled,ownerEdits;
static int iscase(const char*k){return !strcmp(item->name,k);}
int current_player(GscEntityRef*out){
    if(!G_Cod1PlayerSentientCurrent(&player.entity,player.serial))return 0;
    *out=player.entity;return 1;
}
void begin_test(void){
    open_world();setup();
    G_InitGentity(g_entities+144);G_InitGentity(g_entities+144);G_InitGentity(g_entities+144);
    G_InitGentity(g_entities+145);G_InitGentity(g_entities+146);
    assert(G_Cod1EntityCapture(g_entities+144,&slot));
    assert(G_Cod1EntityCapture(g_entities+145,&peer));
    assert(slot.slot==144 && slot.generation==3 && slot.epoch==77);
}
static int controlled_bank(uint64_t r){
    if(iscase("no-bank"))return TurretAnimationMapCurrent(r);
    return cod1EntityReady&&ActorMapAvailable()&&level.time==17050&&!level.spawning&&!level.restarted;
}
static void acquire(void){
    assert(G_Cod1ActorReserve(&slot,&actor,NULL,0));
    a=cod1Actors+actor.actorIndex;
    assert(!a->dataInitialized && !a->nativeData.actor.lastActionTime);
    assert(G_Cod1ActorInitializeLocalDefaults(&actor,NULL,0));
    assert(G_Cod1ActorInitializeNativeData(&actor,0,0,NULL,0));
    assert(!a->nativeData.actor.lastActionTime && !a->nativeData.entity.cell0003);
}
static void reuse(void){
    uint64_t serial=actor.serial;
    ActorRetireEntity(&slot);assert(!ActorLeaseValid(&actor));
    acquire();assert(serial!=actor.serial);recycled++;
}
static int table_current(uint64_t receipt){
    if(!cod1ActorWeaponFieldsEpoch)return receipt==99;
    assert(a->nativeData.actor.lastActionTime==level.time);
    assetCalls++;
    return receipt==99&&!iscase("stale-resource");
}
void bind_owner(void){
    cod1ActorWeaponFieldHost_t t={0};
    cod1SentientRecord_t*s;
    item=sample+mode;rev=99;
    level.previousTime=17000;level.time=17050;level.framenum=42;
    stamp=17000;prepareds=flashes=eyes=traces=areas=assetCalls=recycled=ownerEdits=0;
    player=connect_player(0);ClientBegin(0);
    assert(G_Cod1CompletedLocalPlayer()==g_entities);
    acquire();
    if(iscase("reallocated")){a->nativeData.actor.lastActionTime=17050;reuse();}
    t.current=table_current;t.receipt=99;t.table.rowCount=2;
    for(int j=0;j<2;j++)t.table.rows[j].definitionPresent=t.table.rows[j].namePresent=1;
    strcpy(t.table.rows[0].name,"none");strcpy(t.table.rows[1].name,"sample");
    t.table.rows[1].resourceReceipt=iscase("stale-row")?929:707;
    resource.hash=707;
    assert(G_Cod1ActorSelectWeaponFieldTable(&t,NULL,0));
    if(iscase("previous")||iscase("shoot-prior"))stamp=17050;
    a->nativeData.actor.lastActionTime=stamp;
    a->nativeData.entity.cell0003=4;
    a->scriptStrings.weaponPresent=!iscase("no-asset")&&!iscase("shoot-refused");
    strcpy(a->scriptStrings.weapon,iscase("unmapped")?"other":"SAMPLE");
    memset(a->nativeData.orientation.lookforward,0,12);a->nativeData.orientation.lookforward[0]=1;
    s=cod1Sentients+actor.sentientIndex;
    s->enemyKnown=!iscase("unknown");memset(&s->enemy,0,sizeof(s->enemy));
    if(iscase("cached")){
        C1ActorEyeCache *c=cod1ActorEyes+actor.actorIndex;
        C1AMuzzle *f=cod1ActorMuzzles+actor.actorIndex;
        c->valid=1;c->lease=actor;c->tick=level.time;
        c->origin[0]=5;c->origin[1]=11;c->origin[2]=13;
        f->valid=1;f->lease=actor.serial;f->epoch=actor.entity.epoch;f->tick=level.time;
        f->origin[0]=-5;f->origin[1]=-6;f->origin[2]=-7;
    }
    memset(&other,0,sizeof(other));
    if(item->target[0]||iscase("old-target")){
        C1ActorEyeCache *c;
        assert(G_Cod1ActorReserve(&peer,&other,NULL,0));
        assert(G_Cod1ActorInitializeLocalDefaults(&other,NULL,0));
        assert(G_Cod1ActorInitializeNativeData(&other,0,0,NULL,0));
        c=cod1ActorEyes+other.actorIndex;
        c->valid=1;c->lease=other;c->tick=iscase("old-target")?level.previousTime:level.time;
        memcpy(c->origin,item->target,12);s->enemy=peer;
    }
    if(iscase("current-other"))s->enemy=player.entity;
}
static unsigned test_revision(void){return rev;}
static int test_find(const char*key){assert(!strcmp(key,"sample"));return 31;}
static const cwDef_t*test_get(int n){assert(n==31);return &resource;}
static int test_prep(C1ALCall*c,C1ActorPoseRead*r){
    assert(r&&ActorLookFence(c)&&!prepareds++&&assetCalls==1);
    assert(a->nativeData.actor.lastActionTime==level.time&&a->nativeData.entity.cell0003==4);
    return !iscase("no-pose");
}
static int test_matrix(C1ALCall*c,const char*name,float*m){
    assert(ActorLookFence(c)&&prepareds==1&&a->nativeData.actor.lastActionTime==level.time);
    memset(m,0,64);m[1]=m[4]=m[15]=1;m[10]=-1;
    if(!strcmp(name,"tag_flash")){
        assert(!flashes++&&!eyes);
        m[12]=-5;m[13]=-6;m[14]=-7;
        if(iscase("retired-pose"))++a->nativeData.orientation.lookforward[0];
        return !iscase("no-tag");
    }
    assert(!strcmp(name,"BIP01 HEAD")&&flashes==1&&!eyes++);
    m[12]=5;m[13]=11;m[14]=13;
    if(iscase("wrong-name"))strcpy(a->scriptStrings.weapon,"other");
    return !iscase("no-eye");
}
static int test_trace(const cod1LocationTraceRequest_t*q,cod1LocationTraceResult_t*out){
    float start[3]={5,11,13},contact[3]={12,10,14};
    assert(q->version==COD1_LOCATION_TRACE_VERSION&&q->bytes==64&&q->owner==144);
    assert(q->mask==0x280e031&&q->suppressedEntity==ENTITYNUM_NONE);
    for(int i=0;i<20;i++)assert(q->priorities[i]==(i==0?1:i<18?3:0));
    assert(a->nativeData.actor.lastActionTime==17050&&a->nativeData.entity.cell0003==1);
    assert(!traces++&&assetCalls==1&&!memcmp(q->start,start,12));
    if(memcmp(q->end,item->end,12)){
        printf("end %s %08x %08x %08x\n",item->name,((unsigned*)q->end)[0],((unsigned*)q->end)[1],((unsigned*)q->end)[2]);
        assert(!memcmp(q->end,item->end,12));
    }
    memset(out,0,sizeof(*out));out->version=COD1_LOCATION_TRACE_VERSION;out->bytes=112;
    out->trace.entityNum=ENTITYNUM_NONE;out->trace.fraction=1;memcpy(out->trace.endpos,q->end,12);
    if(iscase("failed-trace"))return -1;
    if(iscase("wrong-version"))out->version=1;
    if(iscase("changed-request"))((cod1LocationTraceRequest_t*)q)->owner=51;
    if(iscase("wrong-mask"))((cod1LocationTraceRequest_t*)q)->mask=1;
    if(iscase("retired-time"))level.time++;
    if(iscase("retired-resource"))rev++;
    if(iscase("changed-owner")){a->nativeData.entity.cell0003=66;ownerEdits++;}
    if(iscase("reused-during-trace"))reuse();
    if(iscase("solid"))out->trace.startsolid=qtrue;
    if(iscase("nan-trace"))memset(&out->trace.fraction,0xff,4);
    if(iscase("bad-end"))out->trace.endpos[2]+=1;
    if(iscase("bad-part"))out->part.hitGroup=1;
    if(iscase("surface")||iscase("hit-object")||iscase("impact")){
        out->trace.entityNum=iscase("hit-object")?145:ENTITYNUM_WORLD;
        out->trace.fraction=.25f;memcpy(out->trace.endpos,contact,12);
        if(iscase("surface"))out->trace.surfaceFlags=16;
    }
    return COD1_SPATIAL_OK;
}
static int test_area(const cod1SpatialAreaQuery_t*q,int*list,int count,int*out){
    assert(q->contentsMask==(0x400000|CONTENTS_TRIGGER)&&count==MAX_GENTITIES);
    assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
    assert(!areas++&&traces==1&&a->nativeData.actor.lastActionTime==level.time);
    assert(!memcmp(q->mins,item->mins,12)&&!memcmp(q->maxs,item->maxs,12));
    *out=0;
    if(iscase("bad-area"))*out=count+1;
    if(iscase("trigger")||iscase("other-trigger")){
        gentity_t*e=g_entities+146;assert(e->inuse);
        e->classname=iscase("trigger")?"trigger_damage":"trigger_multiple";
        e->r.linked=qtrue;list[0]=146;*out=1;
    }
    if(iscase("failed-area"))return -1;
    if(iscase("changed-area"))((cod1SpatialAreaQuery_t*)q)->bytes++;
    if(iscase("retired-area"))rev++;
    return COD1_SPATIAL_OK;
}
void check_owner(int k){
    int replaced=iscase("reused-during-trace");
    int done=item->ok&&stamp!=17050;
    int tick=replaced?0:done?17050:stamp;
    int index=replaced?0:done?1:ownerEdits?66:4;
    assert(ActorLeaseValid(&actor));
    printf("observed %d %s %d %d %d %d %d %d %d %d %d\n",k,item->name,
           a->nativeData.actor.lastActionTime,a->nativeData.entity.cell0003,assetCalls,prepareds,flashes,eyes,traces,areas,recycled);
    assert(a->nativeData.actor.lastActionTime==tick&&a->nativeData.entity.cell0003==index);
    if(item->ok){
        int matrices=done&&!iscase("cached");
        assert(prepareds==matrices&&flashes==matrices&&eyes==matrices);
        assert(assetCalls==done&&traces==done&&areas==done);
        if(done){
            C1ActorEyeCache*c=cod1ActorEyes+actor.actorIndex;
            C1AMuzzle*f=cod1ActorMuzzles+actor.actorIndex;
            assert(c->valid&&f->valid&&c->tick==17050&&f->tick==17050);
            assert(c->origin[0]==5&&f->origin[0]==-5&&f->lease==actor.serial);
        }
    }else{
        assert(!cod1ActorEyes[actor.actorIndex].valid&&!cod1ActorMuzzles[actor.actorIndex].valid);
    }
    assert(!cod1ActorLookOperation.busy&&!cod1ActorLookOperation.readStage);
}
void retired(void){
    if(other.serial)ActorRetireEntity(&peer);
    ActorRetireEntity(&slot);assert(!ActorLeaseValid(&actor));
    ClientDisconnect(0);
    assert(!active());ActorPoolReset();ActorWeaponFieldsReset();ActorLookReset();
}
