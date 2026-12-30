#include "samples.inc"
extern int fault;
void expire_plan(void);
static unsigned called,compared,certificates,copied,repeated;
static cod1ActorLease_t recycled,peers[COD1_ACTOR_CAPACITY];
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
    out[1]=r->mode|r->tracking.flags;
    out[2]=slot_of(r->target);
    out[3]=r->tracking.hasTarget?(int)(r->tracking.targetIdentity&0xffffffffu)-1:-1;
    assert(r->tracking.targetIdentity==object_id(out[3]));
    out[4]=r->tracking.targetChangedMs;
}
static void setup_state(C1TRecord*r,const int row[5]){
    memset(r,0,sizeof(*r));r->owner=object_ref(145);r->used=1;r->modelIndex=23;
    r->mode=row[1]&3;r->tracking.flags=row[1]&~3;
    r->target=object_ref(row[2]);r->tracking.targetIdentity=object_id(row[3]);
    r->tracking.hasTarget=row[3]>=0;r->tracking.targetChangedMs=row[4];r->tracking.lastTickMs=17000;
}
void matrix(void){
    /* Native controller prefix, up to its call to the later world service. */
    for(unsigned i=0;i<sizeof(boundaries)/sizeof(boundaries[0]);i++){
        C1TRecord r;int after[5];
        setup_state(&r,boundaries[i].before);
        assert(C1TT_BeginTarget(&r.tracking,object_id(r.target.slot),boundaries[i].now));
        read_state(&r,after);assert(!memcmp(after,boundaries[i].after,sizeof(after)));
    }
    printf("later=8 script_view=%u record=%u mount=%u\n",(unsigned)sizeof(C1TScriptView),
        (unsigned)sizeof(C1TRecord),(unsigned)sizeof(cod1ActorTurretMount_t));
}
void map_observe(void){
    if(!armed||injected)return;
    ++certificates;
    switch(sample->fault){
    case 2:level.framenum++;break;
    case 3:expire_plan();break;
    case 4:
        injected=1;
        assert(G_Cod1ActorRelease(&lease,NULL,0));
        assert(G_Cod1ActorReserve(&lease.entity,&recycled,NULL,0)&&recycled.serial!=lease.serial&&!recycled.actorIndex);
        assert(!G_Cod1ActorLeaseCurrent(&lease)&&G_Cod1ActorLeaseCurrent(&recycled));return;
    case 5:cod1EntityEpoch++;break;
    case 6:cod1EntityGeneration[0]++;break;
    case 7:cod1EntityGeneration[145]++;break;
    case 8:level.spawning=qtrue;break;
    case 9:level.previousTime++;break;
    case 10:cod1Actors->alive=0;break;
    case 11:cod1Sentients[lease.sentientIndex].enemyKnown=0;break;
    case 12:cod1Turrets[0].used=0;break;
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
    cod1ActorTurretMount_t*mount=&cod1Actors->turretMount;
    assert(mount->initialized&&mount->serial==lease.serial&&!mount->mounted&&!mount->occupiedGun.epoch);
    mount->requestedGun=object_ref(r->before[0]);
    setup_state(t,r->before);t->actor=object_ref(r->occupant);
    if(r->absent)t->used=0;
    int a[5];read_state(t,a);assert(!memcmp(a,r->before,sizeof(a)));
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
    if(sample->fault){
        assert(injected&&!ok&&out->kind==-1);
        cod1EntityGeneration[0]=cod1EntityGeneration[145]=3;
        if(!recycled.serial){
            cod1Actors->alive=1;cod1Sentients[lease.sentientIndex].enemyKnown=1;t->used=1;
            read_state(t,a);assert(!memcmp(a,r->before,sizeof(a)));
        }else assert(!mount->requestedGun.epoch&&cod1Actors->serial==recycled.serial);
    }else{
        int wanted=r->ok?(q->kind==5?GSC_TURRET_RESULT_BOOL:q->kind==6?GSC_TURRET_RESULT_UNDEFINED:GSC_TURRET_RESULT_VOID):-1;
        read_state(t,a);
        if(ok!=r->ok||out->kind!=wanted||(ok&&out->boolean!=r->result)||memcmp(a,r->after,sizeof(a))){
            fprintf(stderr,"mismatch %s call=%u entry=%u got=%d want=%d result=%d/%d want=%d/%d state=%d/%d/%d/%d/%d message=%s\n",
               sample->name,called,scheduled[sample->first+called-1],ok,r->ok,out->kind,out->boolean,wanted,r->result,a[0],a[1],a[2],a[3],a[4],why);abort();
        }
        assert(slot_of(t->actor)==r->occupant&&!mount->mounted&&!mount->occupiedGun.epoch&&!mount->pendingOwnerNotify);
        ++compared;
        if(ok){
            GscTurretReply saved=*out;
            assert(!G_Cod1MapTurretCommand(u,q,out,why,cap,cur,p)&&!memcmp(&saved,out,sizeof(saved)));
            read_state(t,a);assert(!memcmp(a,r->after,sizeof(a)));++repeated;
        }
    }
    return ok;
}
int select_commands(GscSession*s,char*why,size_t cap){
    GscTurretHost actual={s,control};
    return gsc_session_select_map_turret_commands(s,&actual,why,cap);
}
static void start_commands(void){
    sample=samples+fault;
    assert(fault>=0&&(unsigned)fault<SAMPLE_COUNT);
    called=compared=certificates=copied=repeated=allocations=0;
    validations=accepted=invokes=injected=armed=window=0;
    lastCurrent=NULL;lastNonce=NULL;memset(&recycled,0,sizeof(recycled));
    level.num_entities=148;
    for(int id=0;id<148;id++)if(!id||id>=145){
        cod1EntityGeneration[id]=3;g_entities[id].inuse=qtrue;g_entities[id].s.number=id;
        g_entities[id].classname=(!id?"player":id==145?"object":id==146?"script_origin":"script_model");
    }
    cod1TurretResourceEpoch=77;
    if(sample->fault==4){
        level.num_entities=200+COD1_ACTOR_CAPACITY;
        for(unsigned j=1;j<COD1_ACTOR_CAPACITY;j++){
            GscEntityRef ref={77,200+j,3};
            cod1EntityGeneration[ref.slot]=3;
            g_entities[ref.slot].inuse=qtrue;g_entities[ref.slot].s.number=ref.slot;
            assert(G_Cod1ActorReserve(&ref,peers+j,NULL,0)&&peers[j].actorIndex==j);
        }
    }
}
void finish(void){
    assert(called==(unsigned)sample->count&&(!sample->fault||injected));
    assert(lastCurrent&&!lastCurrent(lastNonce));
    assert(!cod1MapReview&&!cod1GenericOperation.busy&&!allocations);
    assert(!validations&&!invokes&&!cod1ActorXAnim->tree.live&&!cod1GenericActors->used&&!cod1Actors->dobj.present);
    printf("observed name=%s calls=%u same=%u copies=%u repeated=%u checks=%u malloc=%u fault=%d injected=%d\n",
        sample->name,called,compared,copied,repeated,certificates,allocations,sample->fault,injected);
    assert(G_Cod1ActorRelease(recycled.serial?&recycled:&lease,NULL,0));
    if(sample->fault==4)for(unsigned j=1;j<COD1_ACTOR_CAPACITY;j++)assert(G_Cod1ActorRelease(peers+j,NULL,0));
    memset(cod1Turrets,0,sizeof(cod1Turrets));memset(cod1TurretMasks,0,sizeof(cod1TurretMasks));cod1TurretResourceEpoch=0;
    ActorPoolReset();ActorGenericReset();assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}
