#include "samples.inc"
extern int fault;
void expire_plan(void);
static unsigned called,compared,certificates,copied,repeated;
int select_factory(GscSession*,char*,size_t);
void open_factory(GscSession*,uint64_t);
void start_factory(const Original*,uint64_t);
void check_factory(const Original*,int,int);
void alter_factory(int,int);
void close_factory(void);
static const CommandCase*sample;
static GscEntityRef object_ref(int id){
    GscEntityRef zero={0},r={77,(unsigned)id,3};
    return id<0?zero:r;
}
static uint64_t object_id(int id){
    return id<0?0:((UINT64_C(3)<<32)|(id+1));
}
static int slot_of(GscEntityRef r){
    if(!r.epoch){assert(!r.generation&&!r.slot);return -1;}
    assert(r.epoch==77&&r.generation==3);return r.slot;
}
static void read_state(const C1TRecord*r,int out[5]){
    out[0]=slot_of(cod1Actors->turretMount.requestedGun);
    out[1]=r->tracking.flags;
    out[2]=slot_of(r->target);
    out[3]=r->tracking.hasTarget?(int)(r->tracking.targetIdentity&0xffffffffu)-1:-1;
    assert(r->tracking.targetIdentity==object_id(out[3]));
    out[4]=r->tracking.targetChangedMs;
}
static void setup_state(C1TRecord*r,const int row[5]){
    memset(r,0,sizeof(*r));r->owner=object_ref(145);r->used=1;r->modelIndex=23;
    r->tracking.flags=row[1];
    r->target=object_ref(row[2]);r->tracking.targetIdentity=object_id(row[3]);
    r->tracking.hasTarget=row[3]>=0;r->tracking.targetChangedMs=row[4];r->tracking.lastTickMs=17000;
}
static int current_legacy(void*context){return *(int*)context;}
void matrix(void){
    /* Native controller prefix, up to its call to the later world service. */
    for(unsigned i=0;i<sizeof(boundaries)/sizeof(boundaries[0]);i++){
        C1TRecord r;int after[5];
        setup_state(&r,boundaries[i].before);
        assert(C1TT_BeginTarget(&r.tracking,object_id(r.target.slot),boundaries[i].now));
        read_state(&r,after);assert(!memcmp(after,boundaries[i].after,sizeof(after)));
    }
    /* Direct non-map host used by the earlier profile. The physical clock
       and allocation are provided here, not the profile's VM/pose producer. */
    const GscTurretHost*h=G_Cod1TurretControlHost();int count=0,current=1;
    level.time=17050;level.num_entities=148;cod1EntityReady=cod1EntityActive=1;
    cod1EntityEpoch=cod1TurretResourceEpoch=77;cod1EntityGeneration[145]=3;
    g_entities[145].s.number=145;g_entities[145].inuse=1;
    for(unsigned j=0;j<sizeof(golden)/sizeof(golden[0]);j++){
        const Original*r=golden+j;
        if(!r->ok||r->kind>10)continue;
        GscTurretRequest q={0};GscTurretReply reply={0};char why[200]={0};
        q.entity=object_ref(145);q.now_ms=level.time;q.kind=r->kind;
        if(r->kind==1){const char*names[]={"auto_ai","auto_nonai","manual","manual_ai"};strcpy(q.mode,names[r->arg]);}
        setup_state(cod1Turrets,r->before);cod1Turrets->tracking.trackingState=r->state;
        C1TRecord expected=*cod1Turrets;expected.tracking.flags=r->after[1];
        assert(h->invoke(h->user,&q,&reply,why,sizeof(why),current_legacy,&current)==1);
        assert(!memcmp(&expected,cod1Turrets,sizeof(expected))&&reply.boolean==r->result);
        ++count;
    }
    memset(cod1Turrets,0,sizeof(cod1Turrets));memset(g_entities+145,0,sizeof(*g_entities));
    cod1EntityReady=cod1EntityActive=0;cod1EntityEpoch=cod1TurretResourceEpoch=0;
    printf("legacy=%d later=8 script_view=%u record=%u mount=%u\n",count,(unsigned)sizeof(C1TScriptView),
        (unsigned)sizeof(C1TRecord),(unsigned)sizeof(cod1ActorTurretMount_t));
}
void map_observe(void){
    if(!armed||injected)return;
    ++certificates;
    switch(sample->fault){
    case 2:level.framenum++;break;
    case 3:expire_plan();break;
    case 5:cod1EntityEpoch++;break;
    case 7:cod1EntityGeneration[145]++;break;
    case 8:level.spawning=qtrue;break;
    case 9:level.previousTime++;break;
    case 12:cod1Turrets[0].used=0;break;
    case 13:case 14:
        if(!sample->factory){
            if(sample->fault==13)cod1Turrets->tracking.flags^=0x40;
            else cod1Turrets->tracking.trackingState++;break;
        }
        alter_factory(sample->fault,1);break;
    case 15:
        if(sample->factory){cod1Turrets->owner=object_ref(145);cod1Turrets->used=1;}
        else alter_factory(15,0);
        break;
    case 16:case 17:case 18:case 19:case 20:case 21:alter_factory(sample->fault,1);break;
    default:return;
    }
    injected=1;
}
static int control(void*u,const GscTurretRequest*q,GscTurretReply*out,char*why,size_t cap,int(*cur)(void*),void*p){
    assert(u==gscTestSession&&called<(unsigned)sample->count&&q&&cur(p)==1);
    const Original*r=golden+scheduled[sample->first+called];
    assert(q->entity.slot==r->receiver&&q->entity.epoch==77&&q->entity.generation==3&&q->now_ms==17050);
    assert(q->kind==r->kind);
    if(q->kind==4||q->kind==5)assert(slot_of(q->argument)==r->arg);
    assert(out->kind==-1);
    if(lastCurrent)assert(p!=lastNonce&&!lastCurrent(lastNonce));
    lastCurrent=cur;lastNonce=p;
    ++called;
    C1TRecord*t=cod1Turrets;
    if(sample->factory){
        assert(!t->used&&G_Cod1TurretFactoryOwns(&q->entity));
        if(called==1)start_factory(r,bank.program);
    }else{
        if(called==1){
            setup_state(t,r->before);t->actor=object_ref(r->occupant);
            t->tracking.trackingState=r->state;
            if(r->absent)t->used=0;
        }
        int a[5];read_state(t,a);assert(!memcmp(a,r->before,sizeof(a)));
    }
    C1TRecord expected=*t;
    assert(gsc_session_map_turret_pending(u,q,out,why,cap,cur,p)==bank.program);
    cod1TurretMasks[0].valid=1;
    GscTurretRequest copy=*q;GscTurretReply other={0x5abcea};char err[384]={0};
    assert(!G_Cod1MapTurretCommand(u,&copy,out,why,cap,cur,p)&&out->kind==-1);
    assert(!G_Cod1MapTurretCommand(u,q,&other,why,cap,cur,p)&&other.kind==0x5abcea);
    assert(!G_Cod1MapTurretCommand(u,q,out,err,cap,cur,p)&&out->kind==-1);
    assert(!G_Cod1MapTurretCommand(u,q,out,why,cap-1,cur,p)&&out->kind==-1);
    assert(!G_Cod1MapTurretCommand(u,q,out,why,cap,cur,NULL)&&out->kind==-1);
    assert(!G_Cod1MapTurretCommand(NULL,q,out,why,cap,cur,p)&&out->kind==-1);
    assert(cod1TurretMasks[0].valid==1);
    copied+=6;
    int now=level.time,frame=level.framenum,previous=level.previousTime;uint64_t epoch=cod1EntityEpoch;
    if(sample->fault==1){level.time+=50;injected=1;}
    armed=1;window=1;int ok=G_Cod1MapTurretCommand(u,q,out,why,cap,cur,p);window=0;armed=0;
    level.time=now;level.framenum=frame;level.previousTime=previous;level.spawning=qfalse;cod1EntityEpoch=epoch;
    assert(!allocations&&!cod1TurretMountBusyEpoch);
    assert(!gsc_session_map_turret_pending(u,q,out,why,cap,cur,p));
    if(sample->fault){
        assert(injected&&!ok&&out->kind==-1);
        cod1EntityGeneration[145]=3;
        if(!sample->factory){
            if(sample->fault==12)expected.used=0;
            if(sample->fault==13)expected.tracking.flags^=0x40;
            if(sample->fault==14)expected.tracking.trackingState++;
        }else if(sample->fault==15){expected.owner=object_ref(145);expected.used=1;}
    }else{
        int wanted=r->ok?(q->kind==7?GSC_TURRET_RESULT_BOOL:GSC_TURRET_RESULT_VOID):-1;
        if(ok!=r->ok||out->kind!=wanted||(ok&&out->boolean!=r->result)){
            fprintf(stderr,"mismatch %s call=%u got=%d want=%d result=%d/%d want=%d/%d message=%s\n",
                sample->name,called,ok,r->ok,out->kind,out->boolean,wanted,r->result,why);abort();
        }
        ++compared;
        if(ok){
            GscTurretReply saved=*out;
            assert(!G_Cod1MapTurretCommand(u,q,out,why,cap,cur,p)&&!memcmp(&saved,out,sizeof(saved)));
            ++repeated;
            if(!sample->factory)expected.tracking.flags=r->after[1];
        }
    }
    assert(!memcmp(&expected,t,sizeof(expected)));
    if(sample->factory)check_factory(r,ok,sample->fault);
    if(ok)assert(cod1TurretMasks[0].valid==(sample->factory||r->kind==7));
    return ok;
}
int select_commands(GscSession*s,char*why,size_t cap){
    GscTurretHost actual={s,control};
    return select_factory(s,why,cap)&&gsc_session_select_map_turret_commands(s,&actual,why,cap);
}
static void start_commands(void){
    sample=samples+fault;
    assert(fault>=0&&(unsigned)fault<SAMPLE_COUNT);
    called=compared=certificates=copied=repeated=allocations=0;
    validations=accepted=invokes=injected=armed=window=0;
    lastCurrent=NULL;lastNonce=NULL;open_factory(gscTestSession,gscTestId);
    level.num_entities=148;
    for(int id=0;id<148;id++)if(!id||id>=145){
        cod1EntityGeneration[id]=3;g_entities[id].inuse=qtrue;g_entities[id].s.number=id;
        g_entities[id].classname=(!id?"player":id==145?"object":id==146?"script_origin":"script_model");
    }
    cod1TurretResourceEpoch=77;
    if(sample->factory){
        for(int k=MAX_CLIENTS;k<144;k++){g_entities[k].inuse=qtrue;g_entities[k].s.number=k;}
        memset(g_entities+145,0,sizeof(gentity_t));cod1EntityGeneration[145]=2;
    }
}
void finish(void){
    assert(called==(unsigned)sample->count&&(!sample->fault||injected));
    assert(lastCurrent&&!lastCurrent(lastNonce));
    assert(!cod1MapReview&&!cod1GenericOperation.busy&&!allocations);
    assert(!validations&&!invokes&&!cod1ActorXAnim->tree.live&&!cod1GenericActors->used&&!cod1Actors->dobj.present);
    printf("observed name=%s calls=%u same=%u copies=%u repeated=%u checks=%u malloc=%u fault=%d injected=%d\n",
        sample->name,called,compared,copied,repeated,certificates,allocations,sample->fault,injected);
    close_factory();
    memset(g_entities+145,0,sizeof(gentity_t));
    assert(G_Cod1ActorRelease(&lease,NULL,0));
    memset(cod1Turrets,0,sizeof(cod1Turrets));memset(cod1TurretMasks,0,sizeof(cod1TurretMasks));cod1TurretResourceEpoch=0;
    ActorPoolReset();ActorGenericReset();assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}
