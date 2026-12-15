#include "samples.inc"
extern int fault;
void setup_player(void);
static unsigned called,compared,writes,readsInHost,changed,refused,checks,aliases;
static cod1ActorLease_t playerOwner,second;
static const Sample *sample;
static GscEntityFieldHost service;
static cod1SentientRecord_t snapshot[COD1_SENTIENT_CAPACITY];
void matrix(void){
    printf("sentient=%u at=%u serial=%u actor=%u\n",(unsigned)sizeof(cod1SentientRecord_t),
        (unsigned)offsetof(cod1SentientRecord_t,ignoreMe30),(unsigned)offsetof(cod1SentientRecord_t,serial),
        (unsigned)sizeof(cod1ActorRecord_t));
    assert(offsetof(cod1SentientRecord_t,serial)==8);
}
void map_observe(void){if(armed)checks++;}
static int field(int wr,void*u,const GscEntityRef*ref,const char*name,GscStringCastValue*out,const GscStringCastValue*input,char*error,size_t cap){
    const Operation *o;
    int now,spawning,restarted,slot=ref->slot;
    uint64_t epoch=cod1EntityEpoch;
    unsigned index;
    assert(sample&&called<sample->count&&u==service.user&&!Q_stricmp(name,"ignoreme"));
    o=series+sample->first+called++;
    assert(o->slot==slot&&wr==(o->index!=-1)&&ref->generation==(slot?3:1));
    now=level.time;spawning=level.spawning;restarted=level.restarted;
    switch(sample->fault){
    case 1:G_Cod1PlayerLifetimeRetire(g_entities);break;
    case 2:{
        cod1ActorLease_t prev=playerOwner;
        assert(G_Cod1ActorRelease(&prev,NULL,0));
        assert(G_Cod1PlayerSentientReserve(ref,&playerOwner,NULL,0));
        assert(prev.serial!=playerOwner.serial&&ActorRefEqual(&prev.entity,&playerOwner.entity));
        cod1PlayerLifetime_t mark;
        assert(G_Cod1PlayerLifetimeRead(ref,&mark)&&G_Cod1PlayerLifetimeSameCompleted(&mark));
        assert(!G_Cod1PlayerLifetimeOwnsSentient(ref,playerOwner.serial));
        break;
    }
    case 3:++g_clients->ps.persistant[PERS_SPAWN_COUNT];break;
    case 4:++cod1EntityGeneration[slot];break;
    case 5:++cod1EntityEpoch;break;
    case 6:level.spawning=qtrue;break;
    case 7:level.restarted=qtrue;break;
    }
    if(sample->fault)injected=1;
    index=cod1SentientByEntity[slot];
    if(index)assert(cod1Sentients[index-1].ignoreMe30==o->before);
    memcpy(snapshot,cod1Sentients,sizeof(snapshot));
    GscStringCastValue saved={0};
    if(out)saved=*out;
    window=1;
    int ok=wr?service.write(u,ref,name,input,error,cap):service.read(u,ref,name,out,error,cap);
    window=0;
    assert(ok==o->ok);
    if(ok){
        assert(index);
        if(wr){
            writes++;
            snapshot[index-1].ignoreMe30=o->after;
            changed+=o->before!=o->after;
            assert(input->type==(o->index%19<9?5:4));
            uint32_t bits;
            if(input->type==5)bits=(uint32_t)input->integer;
            else memcpy(&bits,&input->number,4);
            if(bits!=expectedBits[o->index])fprintf(stderr,"value %d %u %u\n",o->index,bits,expectedBits[o->index]);
            assert(bits==expectedBits[o->index]);
        }else{
            ++readsInHost;
            assert(out->type==5&&out->integer==o->after);
        }
        ++compared;
    }else{
        refused++;
        if(out)assert(!memcmp(out,&saved,sizeof(saved)));
    }
    assert(!memcmp(snapshot,cod1Sentients,sizeof(snapshot)));
    if(sample->fault==4)--cod1EntityGeneration[slot];
    cod1EntityEpoch=epoch;level.time=now;level.spawning=spawning;level.restarted=restarted;
    return ok;
}
static int read_field(void*u,const GscEntityRef*r,const char*n,GscStringCastValue*out,char*e,size_t size){
    return field(0,u,r,n,out,NULL,e,size);
}
static int write_field(void*u,const GscEntityRef*r,const char*n,const GscStringCastValue*in,char*e,size_t size){
    return field(1,u,r,n,NULL,in,e,size);
}
void observe_fields(GscEntityFieldHost *h){
    service=*h;h->read=read_field;h->write=write_field;
}
static void start_commands(void){
    sample=samples+fault;
    assert(fault>=0&&(unsigned)fault<SAMPLE_COUNT);
    called=compared=writes=readsInHost=changed=refused=aliases=checks=allocations=0;
    validations=accepted=invokes=injected=armed=window=0;
    level.num_entities=148;
    cod1EntityGeneration[0]=0;
    setup_player();
    GscEntityRef p={77,0,1},r={77,145,3};
    assert(SentientLeaseForEntity(&p,&playerOwner)&&playerOwner.sentientIndex==1);
    assert(G_Cod1PlayerLifetimeOwnsSentient(&p,playerOwner.serial));
    for(int id=145;id<148;id++){
        memset(g_entities+id,0,sizeof(*g_entities));
        cod1EntityGeneration[id]=3;g_entities[id].inuse=qtrue;g_entities[id].s.number=id;
    }
    assert(G_Cod1ActorReserve(&r,&second,NULL,0)&&second.sentientIndex==2);
    assert(G_Cod1ActorInitializeNativeData(&second,0,0,NULL,0));
    assert(!cod1Sentients->ignoreMe30&&!cod1Sentients[1].ignoreMe30&&!cod1Sentients[2].ignoreMe30);
    armed=1;
}
void finish(void){
    armed=0;
    assert(called==(unsigned)sample->count&&(!sample->fault||injected));
    assert(!cod1MapReview&&!cod1GenericOperation.busy&&!allocations);
    assert(!validations&&!invokes&&!cod1ActorXAnim->tree.live&&!cod1GenericActors->used&&!cod1Actors->dobj.present);
    GscStringCastValue v={0};v.type=5;v.integer=719;
    GscEntityRef z=second.entity;
    if(sample->ok){
        void *storage[]={cod1Actors,cod1Sentients,g_entities,g_clients,cod1ActorByEntity,cod1SentientByEntity,&level};
        for(unsigned j=0;j<sizeof(storage)/sizeof(storage[0]);j++){
            assert(!service.read(NULL,&z,"ignoreme",(GscStringCastValue*)storage[j],NULL,0));
            assert(!service.write(NULL,&z,"ignoreme",&v,(char*)storage[j],8));
            aliases+=2;
        }
        assert(service.write(NULL,&z,"ignoreme",&v,NULL,0));
        assert(cod1Sentients[second.sentientIndex].ignoreMe30==719);
        cod1ActorLease_t old=second;
        assert(G_Cod1ActorRelease(&old,NULL,0));
        assert(!cod1Sentients[old.sentientIndex].ignoreMe30&&!service.read(NULL,&z,"ignoreme",&v,NULL,0));
        ++cod1EntityGeneration[z.slot];GscEntityRef next=z;++next.generation;
        assert(G_Cod1ActorReserve(&next,&second,NULL,0)&&second.serial!=old.serial);
        assert(!service.write(NULL,&z,"ignoreme",&v,NULL,0));
        assert(service.read(NULL,&next,"ignoreme",&v,NULL,0)&&v.type==5&&!v.integer);
    }
    printf("observed name=%s calls=%u same=%u reads=%u writes=%u changed=%u refused=%u checks=%u malloc=%u aliases=%u fault=%d injected=%d\n",
        sample->name,called,compared,readsInHost,writes,changed,refused,checks,allocations,aliases,sample->fault,injected);
    assert(G_Cod1ActorRelease(&second,NULL,0));
    assert(G_Cod1ActorRelease(&playerOwner,NULL,0));
    assert(G_Cod1ActorRelease(&lease,NULL,0));
    ActorPoolReset();ActorGenericReset();assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}
