static int sampleCase;
static GscEntityRef sampleReceiver;
extern int SampleSession(const GscEntityRef *,int,int);
__declspec(dllexport) void GrenadeFactoryControl(gentity_t *entity,int stage){
    if(stage==1){
        if(sampleCase==9)CW_ResetRegistry();
        return;
    }
    entity->r.linked=stage==2?qtrue:qfalse;
    if(stage==2 && sampleCase==10){
        TestGrenadeEntity(entity->s.number);
        entity->health=321;
    }
    if(stage==2 && sampleCase==11)
        cod1Actors[testGrenadeShooter.actorIndex].trainingFields.grenadeWeaponIndex=0;
}
__declspec(dllexport) int GrenadeFactoryProbe(int id,const char *data,int bytes,float *observe){
    int mode=sampleCase=id%20,backend=id/20,status;
    cod1ActorRecord_t *actor;
    gentity_t *entity,*child;
    unsigned before;
    GscEntityRef held={0};
    vec3_t origin={14.25f,-3.5f,72.125f},motion={0,0,483.125f};
    const int expected[]={5550,3550,1249,550,488};
    testGrenadeWeapon=data;testGrenadeWeaponBytes=bytes;
    ++cod1EntityEpoch;
    cod1EntityReady=cod1EntityActive=1;
    ActorPoolReset();
    memset(g_entities,0,sizeof(g_entities));memset(g_clients,0,sizeof(g_clients));memset(&level,0,sizeof(level));
    level.gentities=g_entities;level.clients=g_clients;level.maxclients=1;
    level.num_entities=MAX_CLIENTS+4;level.time=550;level.previousTime=500;
    g_gametype.integer=GT_SINGLE_PLAYER;g_gravity.value=800;
    G_Cod1GrenadeFixtureMarkMap();G_Cod1RngOwnerBegin(0);
    sampleReceiver=TestGrenadeEntity(MAX_CLIENTS+1);
    entity=g_entities+sampleReceiver.slot;entity->health=0;
    CW_ResetRegistry();
    if(!G_Cod1RngOwnerReady() || CW_AddFamily(TestGrenadeRead,"fraggrenade")!=0 ||
       !G_Cod1ActorSelectCWWeaponFields(NULL,0) || !G_Cod1ActorReserve(&sampleReceiver,&testGrenadeShooter,NULL,0))return 0;
    actor=cod1Actors+testGrenadeShooter.actorIndex;
    actor->nativeDataInitialized=1;actor->alive=0;actor->nativeInteraction1170=1;
    actor->trainingFields.grenadeWeaponIndex=mode==12?0:1;
    actor->trainingFields.grenadeAmmo=4;
    cod1Sentients[testGrenadeShooter.sentientIndex].enemyKnown=0;
    if(mode==1){
        held=TestGrenadeEntity(MAX_CLIENTS+2);
        actor->grenade1164=held;
        g_entities[held.slot].nextthink=1234;
    }
    before=cod1EntityGeneration[MAX_CLIENTS];
    status=SampleSession(&sampleReceiver,mode,backend);
    child=g_entities+MAX_CLIENTS;
    if(status!=(mode<5) || !ActorLeaseValid(&testGrenadeShooter) || actor->grenadePreparation.busy ||
       actor->trainingFields.grenadeAmmo!=4 || actor->nativeInteraction1170!=1 ||
       memcmp(&held,&actor->grenade1164,sizeof(held)) ||
       (held.epoch && (!G_Cod1EntitySameAllocation(&held) || g_entities[held.slot].nextthink!=1234)))return 0;
    if(status){
        if(!child->inuse || !child->r.linked || child->parent!=entity || child->nextthink!=expected[mode] ||
           child->r.ownerNum!=sampleReceiver.slot || child->s.eType!=ET_MISSILE ||
           memcmp(child->s.pos.trBase,origin,12) || memcmp(child->s.pos.trDelta,motion,12) ||
           cod1EntityGeneration[MAX_CLIENTS]!=before+1)return 0;
    }else if(mode==10){
        if(!child->inuse || child->health!=321 || cod1EntityGeneration[MAX_CLIENTS]!=before+2)return 0;
    }else if(child->inuse || ((mode<9 || mode==12) && cod1EntityGeneration[MAX_CLIENTS]!=before))return 0;
    observe[0]=(float)status;observe[1]=status?(float)child->nextthink:0;
    observe[2]=(float)(cod1EntityGeneration[MAX_CLIENTS]-before);
    return 1;
}
