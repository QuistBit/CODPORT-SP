/* This probe checks the event transport, not production placement, initial
 * mount acquisition, a live ENGINE trace or client-side effect rendering. */
#include "samples.inc"
extern int fault;
void expire_plan(void);
void open_game(GscSession*s,uint64_t id);
void inspect(int phase);
void close_game(void);
static const Sample*sample;
static unsigned markers,certificates,traces,staged,exposed,discards,pain,death;
static int initialHealth;
static void load_events(void){
    C1TRecord*r=cod1Turrets;
    level.gentities=g_entities;level.clients=g_clients;level.num_entities=164;
    level.previousTime=17000;level.framenum=341;level.numSpawnVars=0;
    memset(g_entities+145,0,(level.num_entities-145)*sizeof(*g_entities));
    for(int k=MAX_CLIENTS;k<148;k++)if(k!=144){
        g_entities[k].inuse=qtrue;g_entities[k].s.number=k;cod1EntityGeneration[k]=3;
    }
    g_entities[145].classname="misc_mg42";g_entities[145].s.eType=ET_GENERAL;
    g_entities[145].s.modelindex=23;g_entities[146].classname="script_origin";g_entities[147].classname="script_model";
    G_Cod1RngOwnerBegin(0);assert(G_Cod1RngOwnerReady());
    assert(TurretResources());assert(TurretBankLoad());assert(TurretAnimationLoad());
    assert(!r->used);
    r->used=1;r->owner=(GscEntityRef){77,145,3};r->modelIndex=23;r->tracking.flags=0x1003;
    assert(TurretShotSpawn(r)&&cod1TurretShots->used&&cod1TurretShots->damage>1);
}
void map_observe(void){if(window)certificates++;}
void marker(int n){
    inspect(-1);
    assert(n>=6&&n<=9);
    assert(!cod1TurretShotBusyEpoch&&cod1TurretShots->serial==exposed&&exposed==sample->calls);
    markers=markers*10+n;
}
static void hurt(gentity_t*self,gentity_t*actor,int amount,vec3_t pos){
    inspect(4);assert(!markers&&!exposed&&self==g_entities+146&&actor==g_entities+144&&amount>0);
    assert(initialHealth-self->health==amount&&amount==cod1TurretShots->damage);
    pain++;
}
static void ended(gentity_t*self,gentity_t*source,gentity_t*actor,int amount,int kind){
    inspect(4);assert(!markers&&!exposed&&self==g_entities+146&&actor==g_entities+144&&source==g_entities+145);
    assert(initialHealth-self->health==amount&&amount==cod1TurretShots->damage);
    death++;
}
void linked(gentity_t*e,int live){
    assert(e>=g_entities+148&&e<g_entities+level.num_entities&&e->inuse);
    e->r.linked=live;
    if(!live){discards++;return;}
    inspect(0);
    e->r.linkcount++;
    if(e->r.svFlags&SVF_NOCLIENT){assert(!markers);staged++;return;}
    assert(!sample->issue&&e->s.eType==ET_EVENTS+EV_COD1_TURRET_SHOT&&e->freeAfterEvent);
    assert(e->s.otherEntityNum==145&&e->s.otherEntityNum2==144&&e->s.cod1TurretGeneration==3);
    assert(e->s.cod1TurretEpochLo==77&&e->s.cod1TurretEpochHi==0&&e->s.time==17050);
    assert(!markers&&e->s.effect1Time==exposed+1&&exposed+1==cod1TurretShots->serial);
    assert(pain==(sample->hit==1)&&death==(sample->hit==2));++exposed;
}
int controlled(const cod1SpatialTraceQuery_t*q,trace_t*t){
    inspect(0);
    assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
    assert(q->passEntity[0]==145&&q->passEntity[1]==144);
    assert(cod1TurretShotBusyEpoch==77&&staged==2*(traces+1)&&!markers&&cod1TurretShots->serial==traces);
    traces++;
    memset(t,0,sizeof(*t));t->fraction=sample->hit?.5f:1.0f;
    t->entityNum=sample->hit?146:ENTITYNUM_NONE;VectorCopy(q->end,t->endpos);
    if(sample->issue>3){
        injected++;
        switch(sample->issue){
        case 4:cod1EntityEpoch++;break;
        case 5:level.framenum++;break;
        case 6:level.previousTime++;break;
        case 7:level.time+=50;break;
        case 8:cod1EntityGeneration[145]++;break;
        case 9:expire_plan();break;
        case 10:cod1Actors->turretMount.serial++;break;
        case 11:cod1Turrets->poseTick--;break;
        case 12:g_entities[147].r.linkcount++;break;
        case 13:cod1Turrets->tracking.flags^=0x40;break;
        case 14:cod1EntityGeneration[146]++;break;
        case 15:cod1Sentients[lease.sentientIndex].defaults.team++;break;
        case 16:cod1Turrets->used=0;break;
        default:abort();
        }
    }
    return COD1_SPATIAL_OK;
}
static void start_commands(void){
    sample=samples+fault;
    assert(fault>=0&&(unsigned)fault<SAMPLE_COUNT);
    markers=certificates=staged=traces=exposed=discards=pain=death=allocations=0;
    validations=accepted=invokes=injected=0;
    open_game(gscTestSession,gscTestId);
    C1TRecord*r=cod1Turrets;
    cod1ActorTurretMount_t*m=&cod1Actors->turretMount;
    assert(m->initialized&&m->serial==lease.serial);
    m->mounted=1;m->occupiedGun=m->requestedGun=r->owner;
    m->currentTop=0;m->currentStack[0]=3;r->actor=lease.entity;
    assert(TurretMountRelative(m,&r->actor,&r->owner));
    cod1Sentients[lease.sentientIndex].defaults.team=1;
    C1TARecord*a=cod1TurretAnimations;
    assert(!a->used);
    a->gun=r->owner;a->actor=r->actor;a->lease=lease;
    a->used=a->gunActive=1;a->runtime=ready.instance;a->catalog=ready.source;
    a->gunTick=a->actorTree[0].sampleTick=a->actorTree[1].sampleTick=level.time;
    a->gunNode[0].currentWeight=a->gunNode[0].goalWeight=1;
    assert(TurretAnimationLive(a,r,level.time));
    initialHealth=g_entities[146].health=sample->hit==2?1:512;
    g_entities[146].takedamage=qtrue;g_entities[146].pain=hurt;g_entities[146].die=ended;
    if(sample->issue==1)m->mounted=0;
    if(sample->issue==2)a->gunActive=0;
    window=1;
}
void finish(void){
    window=0;
    printf("ticket=%u row=%u capacity=%u count=%u ",(unsigned)sizeof(C1TSTicket),(unsigned)sizeof(C1TSSceneRow),MAX_GENTITIES,level.num_entities);
    close_game();
    unsigned active=0,hidden=0;
    for(int i=148;i<level.num_entities;i++)if(g_entities[i].inuse){
        if(g_entities[i].r.svFlags&SVF_NOCLIENT)hidden++;
        else active++;
    }
    printf("observed name=%s traces=%u staged=%u exposed=%u active=%u hidden=%u discard=%u pain=%u death=%u markers=%u serial=%u remaining=%d healthDiff=%d checks=%u malloc=%u injected=%d\n",
        sample->name,traces,staged,exposed,active,hidden,discards,pain,death,markers,cod1TurretShots->serial,
        cod1TurretShots->loopRemaining,initialHealth-g_entities[146].health,certificates,allocations,injected);
    assert(markers==sample->markers);
    assert(injected==(sample->issue>3));
    assert(exposed==active&&active==sample->calls&&cod1TurretShots->serial==active);
    assert(staged==traces*2&&hidden==(sample->issue==4?2:0)&&discards+active+hidden==staged);
    assert((sample->issue?sample->issue>3:sample->calls)==traces);
    assert(pain+death==(sample->hit&&!sample->issue));
    assert(initialHealth-g_entities[146].health==((pain+death)?cod1TurretShots->damage:0));
    assert(cod1TurretShots->loopRemaining==(sample->issue?0:3*cod1TurretWeapon.fireMs));
    assert(!cod1MapReview&&!cod1GenericOperation.busy&&!validations&&!invokes);
    assert(!cod1ActorXAnim->tree.live&&!cod1GenericActors->used&&!cod1Actors->dobj.present);
    cod1EntityEpoch=77;level.time=17050;cod1EntityGeneration[145]=cod1EntityGeneration[146]=3;
    assert(G_Cod1ActorRelease(&lease,NULL,0));
    TurretReset();ActorPoolReset();
    assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}
