/* Synthetic current registration and snapshot input. Real visibility host,
 * ownership tests, entity visit and client draw decision in separate TUs. */
void visitVisible(int);
int present(const void*,size_t,int);
static c1aw14Skeleton_t visualResource;
static gentity_t beforeScript;
static gclient_t other;
static int queryMode(void){return 43;}
static int queryCallback(void){return 0;}
static void intake(void){level.num_entities=146;level.maxclients=1;}
static void configure(int legacy,int hidden){
    C1TRecord *row=cod1Turrets;
    assert(!cod1TurretAnimatedSkeleton||cod1TurretAnimatedSkeleton==&visualResource);
    memset(row,0,sizeof(*row));
    memset(world,0,sizeof(*world));cod1EntityGeneration[145]=3;
    world->s.number=145;world->inuse=qtrue;world->s.eType=ET_GENERAL;
    world->scriptStatus.scriptEventIndex=-1;world->scriptStatusCurrent=world->scriptStatus;
    world->s.modelindex=7;world->targetname="prop";
    world->r.svFlags=SVF_USE_CURRENT_ORIGIN;world->r.linked=qtrue;
    world->s.eFlags=EF_TELEPORT_BIT|(hidden?EF_NODRAW:0);
    world->flags=FL_TEAMSLAVE|(hidden?FL_NODRAW:0);
    world->s.pos.trType=world->s.apos.trType=TR_STATIONARY;
    if(legacy){
        cod1TurretAnimatedSkeleton=NULL;cod1TurretResourceEpoch=0;
        world->classname="script_model";world->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
    }else{
        world->classname="misc_mg42";
        row->used=1;row->modelIndex=7;row->owner=prop;
        cod1TurretAnimatedSkeleton=&visualResource;cod1TurretResourceEpoch=77;
        world->s.cod1TurretVersion=COD1_TURRET_WIRE_VERSION;
        world->s.cod1TurretEpochLo=77;world->s.cod1TurretGeneration=3;world->s.cod1TurretTick=17050;
        assert(EntityVisibilityPlaced(&prop)&&!EntityVisibilityEligible(world));
        assert(C1TW_Valid(&world->s,17050));
    }
}
static void checkVisit(int hidden,int legacy){
    gentity_t expected=*world;
    if(hidden)expected.s.eFlags|=EF_NODRAW;
    else expected.s.eFlags&=~EF_NODRAW;
    visitVisible(145);
    assert(!memcmp(&expected,world,sizeof(expected)));
    if(!legacy)assert(present(&world->s,sizeof(world->s),17050)==!hidden);
}
static void controls(void){
    const GscEntityControlHost *host=G_Cod1EntityControlHost();
    assert(host->setvisible==EntitySetVisible);
    unsigned denied=0,steps=0,transfers=0;
    for(int k=0;k<27;k++){
        configure(0,0);
        GscEntityRef q=prop;int value=0;
        switch(k){
        case 0:q.epoch++;break;
        case 1:q.generation++;break;
        case 2:cod1EntityGeneration[145]++;break;
        case 3:world->s.number++;break;
        case 4:world->inuse=qfalse;break;
        case 5:world->s.eType=ET_MOVER;break;
        case 6:world->r.bmodel=qtrue;break;
        case 7:world->r.linked=qfalse;break;
        case 8:world->r.contents=CONTENTS_SOLID;break;
        case 9:world->r.svFlags|=SVF_NOCLIENT;break;
        case 10:world->client=&other;break;
        case 11:world->s.modelindex++;break;
        case 12:world->classname="other";break;
        case 13:world->s.cod1TurretVersion++;break;
        case 14:world->s.cod1TurretEpochLo++;break;
        case 15:world->s.cod1TurretEpochHi++;break;
        case 16:world->s.cod1TurretGeneration++;break;
        case 17:cod1Turrets->used=0;break;
        case 18:cod1Turrets->owner.generation++;break;
        case 19:cod1TurretResourceEpoch++;break;
        case 20:cod1TurretAnimatedSkeleton=NULL;break;
        case 21:value=2;break;
        case 22:level.spawning=qtrue;break;
        case 23:level.restarted=qtrue;break;
        case 24:cod1EntityReady=0;break;
        case 25:cod1ActorByEntity[145]=1;break;
        case 26:cod1SentientByEntity[145]=1;break;
        }
        gentity_t copy=*world;C1TRecord row=*cod1Turrets;char error[192]={0};
        assert(!host->setvisible(host->user,&q,value,error,sizeof(error))&&error[0]);
        assert(!memcmp(&copy,world,sizeof(copy))&&!memcmp(&row,cod1Turrets,sizeof(row)));
        cod1ActorByEntity[145]=cod1SentientByEntity[145]=0;
        level.restarted=level.spawning=qfalse;cod1EntityReady=1;++denied;
    }
    for(int initial=0;initial<2;initial++)for(int snap=0;snap<2;snap++)for(int pair=0;pair<4;pair++){
        configure(0,initial);
        if(snap)world->s.eFlags|=EF_NODRAW;else world->s.eFlags&=~EF_NODRAW;
        for(int j=0;j<2;j++){
            int visible=(pair>>j)&1;
            gentity_t expected=*world;C1TRecord row=*cod1Turrets;
            int sent=!(expected.s.eFlags&EF_NODRAW);
            if(visible)expected.flags&=~FL_NODRAW;else expected.flags|=FL_NODRAW;
            assert(host->setvisible(host->user,&prop,visible,NULL,0));
            assert(!memcmp(&expected,world,sizeof(expected)));
            assert(present(&world->s,sizeof(world->s),17050)==sent);steps++;
            checkVisit(!visible,0);transfers++;
            assert(!memcmp(&row,cod1Turrets,sizeof(row)));
        }
    }
    configure(0,0);
    assert(present(&world->s,sizeof(world->s),17049)==0);
    assert(present(&world->s,sizeof(world->s),17050)==1);
    assert(denied==27&&steps==32&&transfers==32);
    printf("visibility denied=%u immediate=%u visited=%u late_packet=1\n",denied,steps,transfers);
}
void exercise(const GscPlacedInitRun*t){
    static unsigned calls;
    assert(t->entry.task_serial&&t->entry.status==GSC_ENTITY_ENTRY_RETURNED);
    assert(installed==1&&lookCount==1&&cod1EntityReady);
    if(!calls++)controls();
    configure(variant==5,variant==1||variant==3);
    if(variant==4)world->s.cod1TurretGeneration++;
    beforeScript=*world;
}
static void verifyHost(void){
    int hidden=variant==0||variant==2||variant==5;
    if(hidden)beforeScript.flags|=FL_NODRAW;
    else beforeScript.flags&=~FL_NODRAW;
    assert(!memcmp(world,&beforeScript,sizeof(beforeScript)));
    if(variant!=4){
        checkVisit(hidden,variant==5);
        assert(EntitySetVisible(NULL,&prop,hidden,NULL,0));
        assert(!!(world->s.eFlags&EF_NODRAW)==hidden);
        checkVisit(!hidden,variant==5);
    }
    cod1TurretAnimatedSkeleton=NULL;cod1TurretResourceEpoch=0;
    memset(cod1Turrets,0,sizeof(*cod1Turrets));
}
