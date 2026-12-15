/* Both constructors are real. Input placement, model registration, clock
 * and the world-link service are the controlled boundary. */
#include "samples.inc"
extern int fault;
void expire_plan(void);
int select_factory(GscSession*,char*,size_t);
int direct_selection(GscSession*,char*,size_t);
int map_dispatch(void*,const GscTurretRequest*,GscTurretReply*,char*,size_t,int(*)(void*),void*);
void open_factory(GscSession*,uint64_t);
void before_factory(uint64_t);
void expect_factory(const Operation*,int,int);
void alter_factory(int,int);
int close_factory(void);
static unsigned called,compared,certificates,copied,repeated;
static const Operation*op;
static const Sample*sample;
static void load_placed(void){
    level.gentities=g_entities;level.clients=g_clients;level.num_entities=148;
    level.previousTime=17000;level.framenum=341;
    memset(g_entities+145,0,3*sizeof(*g_entities));
    for(int k=MAX_CLIENTS;k<147;k++)if(k!=144){
        g_entities[k].inuse=qtrue;g_entities[k].s.number=k;cod1EntityGeneration[k]=3;
    }
    cod1EntityGeneration[147]=2;
    g_entities[145].classname="misc_mg42";g_entities[145].scriptStatus.scriptEventIndex=-1;
    g_entities[146].classname="script_origin";
    G_Cod1RngOwnerBegin(0);assert(G_Cod1RngOwnerReady());
    level.numSpawnVars=2;
    level.spawnVars[0][0]="weaponinfo";level.spawnVars[0][1]="mg42_bipod_stand";
    level.spawnVars[1][0]="model";level.spawnVars[1][1]="xmodel/mg42_bipod";
    assert(G_Cod1TurretSpawn(g_entities+145));
    level.numSpawnVars=0;
    assert(cod1Turrets->used&&cod1Turrets->owner.slot==145&&cod1Turrets->team==3&&
           cod1Turrets->tracking.flags==0x1003&&cod1TurretMasks->valid&&cod1TurretShots->used);
}
void map_observe(void){
    if(!armed||injected)return;
    ++certificates;
    switch(sample->fault){
    case 2:level.framenum++;break;
    case 3:expire_plan();break;
    case 5:cod1EntityEpoch++;break;
    case 7:cod1EntityGeneration[op->slot]++;break;
    case 8:level.spawning=qtrue;break;
    case 9:level.previousTime++;break;
    case 12:cod1Turrets[0].used=0;break;
    case 13:case 14:case 22:
        if(op->slot==145){
            if(sample->fault==13)cod1Turrets->tracking.flags^=0x40;
            if(sample->fault==14)cod1Turrets->tracking.trackingState++;
            if(sample->fault==22)cod1Turrets->team=2;
            break;
        }
        alter_factory(sample->fault,op->slot);break;
    case 15:
        if(op->slot==147){cod1Turrets[1].owner=(GscEntityRef){77,147,3};cod1Turrets[1].used=1;}
        else alter_factory(15,145);
        break;
    case 16:case 17:case 18:case 19:case 20:case 21:alter_factory(sample->fault,op->slot);break;
    default:return;
    }
    injected=1;
}
static int control(void*u,const GscTurretRequest*q,GscTurretReply*out,char*why,size_t cap,int(*cur)(void*),void*p){
    assert(u==gscTestSession&&called<(unsigned)sample->count&&q&&cur(p)==1);
    op=series+sample->first+called++;
    assert(q->entity.slot==op->slot&&q->entity.epoch==77&&q->entity.generation==3&&q->now_ms==17050);
    assert(q->kind==GSC_TURRET_SET_TEAM&&q->team==op->argument&&out->kind==-1);
    if(lastCurrent)assert(p!=lastNonce&&!lastCurrent(lastNonce));
    lastCurrent=cur;lastNonce=p;
    before_factory(bank.program);
    C1TRecord*t=cod1Turrets,expected=*t;
    if(op->slot==145)assert(t->team==op->before);
    assert(gsc_session_map_turret_pending(u,q,out,why,cap,cur,p)==bank.program);
    GscTurretRequest copy=*q;GscTurretReply other={0x5abcea};char err[384]={0};
    assert(!map_dispatch(u,&copy,out,why,cap,cur,p)&&out->kind==-1);
    assert(!map_dispatch(u,q,&other,why,cap,cur,p)&&other.kind==0x5abcea);
    assert(!map_dispatch(u,q,out,err,cap,cur,p)&&out->kind==-1);
    assert(!map_dispatch(u,q,out,why,cap-1,cur,p)&&out->kind==-1);
    assert(!map_dispatch(u,q,out,why,cap,cur,NULL)&&out->kind==-1);
    assert(!map_dispatch(NULL,q,out,why,cap,cur,p)&&out->kind==-1);
    copied+=6;
    if(sample->fault==1){level.time+=50;injected=1;}
    armed=1;window=1;int ok=map_dispatch(u,q,out,why,cap,cur,p);window=0;armed=0;
    level.time=17050;level.framenum=341;level.previousTime=17000;level.spawning=qfalse;cod1EntityEpoch=77;
    assert(!allocations&&!cod1TurretMountBusyEpoch);
    assert(!gsc_session_map_turret_pending(u,q,out,why,cap,cur,p));
    if(sample->fault){
        assert(injected&&!ok&&out->kind==-1);
        cod1EntityGeneration[op->slot]=3;
        if(op->slot==145){
            if(sample->fault==12)expected.used=0;
            if(sample->fault==13)expected.tracking.flags^=0x40;
            if(sample->fault==14)expected.tracking.trackingState++;
            if(sample->fault==22)expected.team=2;
        }
    }else{
        assert(ok==op->ok&&out->kind==(ok?GSC_TURRET_RESULT_VOID:-1));
        ++compared;
        if(ok){
            GscTurretReply saved=*out;
            assert(!map_dispatch(u,q,out,why,cap,cur,p)&&!memcmp(&saved,out,sizeof(saved)));
            ++repeated;
            if(op->slot==145)expected.team=op->after;
        }
    }
    assert(!memcmp(&expected,t,sizeof(expected)));
    expect_factory(op,ok,sample->fault);
    return ok;
}
int select_commands(GscSession*s,char*why,size_t cap){
    GscTurretHost actual={s,control};
    if(!select_factory(s,why,cap))return 0;
    return samples[fault].direct?direct_selection(s,why,cap):
        gsc_session_select_map_turret_commands(s,&actual,why,cap)&&
        gsc_session_select_native_turret_events(s,why,cap);
}
static unsigned actorTeam;
static void start_commands(void){
    sample=samples+fault;
    assert(fault>=0&&(unsigned)fault<SAMPLE_COUNT);
    called=compared=certificates=copied=repeated=allocations=0;
    validations=accepted=invokes=injected=armed=window=0;
    lastCurrent=NULL;lastNonce=NULL;open_factory(gscTestSession,gscTestId);
    actorTeam=cod1Sentients[lease.sentientIndex].defaults.team;
}
void finish(void){
    assert(called==(unsigned)(sample->direct?0:sample->count)&&(!sample->fault||injected));
    if(called)assert(lastCurrent&&!lastCurrent(lastNonce));
    assert(!cod1MapReview&&!cod1GenericOperation.busy&&!allocations);
    assert(!validations&&!invokes&&!cod1ActorXAnim->tree.live&&!cod1GenericActors->used&&!cod1Actors->dobj.present);
    assert(cod1Sentients[lease.sentientIndex].defaults.team==actorTeam&&!cod1TurretShots->serial);
    int left=cod1Turrets->team,right=close_factory();
    int foreign=sample->fault==22?op->slot:0;
    assert(left==(foreign==145?2:sample->placed)&&right==(foreign==147?2:sample->factory));
    printf("observed name=%s calls=%u same=%u copies=%u repeated=%u checks=%u malloc=%u fault=%d injected=%d left=%d right=%d request=%u view=%u placed=%u\n",
        sample->name,called,compared,copied,repeated,certificates,allocations,sample->fault,injected,
        left,right,(unsigned)sizeof(GscTurretRequest),(unsigned)sizeof(C1TScriptView),(unsigned)sizeof(C1TRecord));
    assert(G_Cod1ActorRelease(&lease,NULL,0));
    TurretReset();ActorPoolReset();
    assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}
