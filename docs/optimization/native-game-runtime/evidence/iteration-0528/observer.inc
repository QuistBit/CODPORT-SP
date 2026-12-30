#include "samples.inc"
#include "vectors.inc"
extern int fault;
extern unsigned readyCheck,collect,returned;
void setup_player(void);
void begin_census(void);
void end_census(void);
void spoil_census(void);
void expire_plan(void);
static unsigned called,compared,checks,denied,copies,replay,seen,bodyWrites,bindings,activeCount,readFloat,retired;
static int okGame;
static unsigned lastMapCheck;
static const Sample *sample;
static cod1ActorLease_t peers[COD1_SENTIENT_CAPACITY];
static unsigned used;
static const R243ActorFloatHost *service;
static GscEntityRef refAt(unsigned slot){
    GscEntityRef r={77,slot,slot?3u:1u};return r;
}
void matrix(void){
    assert(ActorFloatPrivate(&cod1ActorFloatDistanceRead,1));
    assert(ActorFloatPrivate((char*)&cod1ActorFloatDistanceRead+sizeof(cod1ActorFloatDistanceRead)-1,1));
    for(int i=0;i<sizeof(vectors)/sizeof(vectors[0]);i++){
        const Numeric*v=vectors+i;
        float a[3],b[3],best=100000000.0f;
        uint32_t bits;
        memcpy(a,v->a,12);memcpy(b,v->b,12);
        assert(ActorFloatNearer(a,b,&best));
        memcpy(&bits,&best,4);
        assert(bits==v->expected);
    }
    R243ActorFloatReply x={0,COD1_FLOAT_UNDEFINED};
    assert(ActorFloatReplyValid(R243_ACTOR_FLOAT_ENEMY,x));
    assert(!ActorFloatReplyValid(R243_ACTOR_FLOAT_PATH,x));
    assert(!ActorFloatReplyValid(COD1_ACTOR_MOTION_ANGLE,x));
    x.bits=1;assert(!ActorFloatReplyValid(R243_ACTOR_FLOAT_ENEMY,x));
    x.kind=COD1_FLOAT_VALUE;x.bits=0x4cbebc21;
    assert(!ActorFloatReplyValid(R243_ACTOR_FLOAT_ENEMY,x)&&ActorFloatReplyValid(R243_ACTOR_FLOAT_PATH,x));
    x.bits=0xc3340000;assert(ActorFloatReplyValid(COD1_ACTOR_MOTION_ANGLE,x));
    x.bits++;assert(!ActorFloatReplyValid(COD1_ACTOR_MOTION_ANGLE,x));
    x.kind=0;x.bits=0;assert(!ActorFloatReplyValid(R243_ACTOR_FLOAT_ENEMY,x));
    printf("numeric=%u frame=%u actor=%u entity=%u sentient=%u reply=%u\n",
        (unsigned)(sizeof(vectors)/sizeof(vectors[0])),(unsigned)sizeof(R243ActorFloatGameFrame),
        (unsigned)sizeof(cod1ActorRecord_t),(unsigned)sizeof(gentity_t),(unsigned)sizeof(cod1SentientRecord_t),
        (unsigned)sizeof(R243ActorFloatReply));
}
static cod1ActorLease_t birth(unsigned slot,unsigned team,uint32_t flags){
    cod1ActorLease_t a;GscEntityRef r=refAt(slot);gentity_t*e=g_entities+slot;
    memset(e,0,sizeof(*e));e->inuse=qtrue;e->s.number=(int)slot;e->r.svFlags=SVF_NOCLIENT;
    cod1EntityGeneration[slot]=3;
    assert(G_Cod1ActorReserve(&r,&a,NULL,0));
    assert(G_Cod1ActorInitializeNativeData(&a,0,flags,NULL,0));
    assert(G_Cod1ActorSetTeam(&a,team,NULL,0));
    return a;
}
static void make_roster(void){
    int next=1;
    level.maxclients=1;level.clients=g_clients;level.gentities=g_entities;level.num_entities=280;
    memset(g_clients,0,sizeof(*g_clients)*MAX_CLIENTS);
    memset(g_entities,0,sizeof(*g_entities));
    G_Cod1PlayerLifetimeMapReset();
    memset(peers,0,sizeof(peers));used=0;
    for(int id=145;id<148;id++){
        memset(g_entities+id,0,sizeof(*g_entities));cod1EntityGeneration[id]=3;
        g_entities[id].inuse=qtrue;g_entities[id].s.number=id;
    }
    if(sample->player){
        GscEntityRef p=refAt(0);cod1EntityGeneration[0]=0;
        setup_player();
        assert(SentientLeaseForEntity(&p,peers+1)&&peers[1].sentientIndex==1);
        assert(G_Cod1PlayerLifetimeOwnsSentient(&p,peers[1].serial));
        used=1;
    }
    assert(G_Cod1ActorSetTeam(&lease,sample->team,NULL,0));
    memcpy(g_entities[144].r.currentOrigin,sample->xyz,12);
    for(int i=0;i<sample->count;i++){
        const Target*t=series+sample->first+i;
        cod1ActorLease_t*o=peers+t->index;
        while(next<t->index){
            cod1ActorLease_t skipped=birth(180+next,3,0);
            assert(skipped.sentientIndex==(unsigned)next&&G_Cod1ActorRelease(&skipped,NULL,0));
            ++next;
        }
        if(!sample->player||t->index!=1)*o=birth(180+t->index,t->team,t->flags);
        else g_entities->flags=(t->flags&2)?FL_NOTARGET:0;
        assert(o->sentientIndex==(unsigned)t->index&&cod1Sentients[t->index].defaults.team==t->team);
        ++next;used=(unsigned)t->index;
        gentity_t*e=g_entities+o->entity.slot;
        VectorSet(e->r.currentOrigin,-99.f,77.f,13.f);
        if(t->stamp>=0){
            int now=level.time;level.time=t->stamp;
            assert(ActorObservationWriteBody(&lease,cod1Sentients+t->index,o));++bodyWrites;
            level.time=now;
            assert(cod1Actors->observationTargets[t->index].serial==o->serial);
        }else cod1Actors->observations.row[t->index].word[6]=(uint32_t)t->stamp;
        if(t->ignore){
            GscStringCastValue val={0};val.type=5;val.integer=t->ignore;
            assert(ActorScriptFieldWrite(NULL,&o->entity,"ignoreme",&val,NULL,0));
        }
        memcpy(e->r.currentOrigin,t->xyz,12);e->health=0;
        if(t->activation<0){
            assert(G_Cod1ActorRelease(o,NULL,0));memset(o,0,sizeof(*o));++retired;
        }
    }
    if(sample->fault>=31&&sample->fault<=33){
        /* Exhaust virgin slots and reuse the oldest retired row. */
        cod1ActorLease_t *old=peers+2;
        assert(old->serial&&sample->count==1);
        for(unsigned j=3;j<36;j++){
            cod1ActorLease_t other=birth(180+j,3,0);
            assert(other.sentientIndex==j&&G_Cod1ActorRelease(&other,NULL,0));
        }
        assert(G_Cod1ActorRelease(old,NULL,0));++retired;
        assert(!cod1Actors->observationTargets[2].serial&&cod1Actors->observations.row[2].word[6]==1);
        for(unsigned j=1;j<=35;j++){
            cod1ActorLease_t x=birth(220+j,2,0);
            if(x.sentientIndex==2){*old=x;break;}
            assert(G_Cod1ActorRelease(&x,NULL,0));
        }
        assert(ActorLeaseValid(old)&&old->sentientIndex==2);
        gentity_t*e=g_entities+old->entity.slot;
        VectorCopy(g_entities[144].r.currentOrigin,e->r.currentOrigin);
        e->r.currentOrigin[2]+=13.0f;
        if(sample->fault==32)cod1Actors->observations.row[2].word[6]=0;
        if(sample->fault==33)cod1Actors->observations.row[2].word[6]=UINT32_MAX;
    }
    if(sample->fault==25)cod1Actors->defaults.pathWords[(0x6f4-0x374)/4]=1;
    if(sample->fault==34)cod1Actors->observations.row[2].word[6]=0;
    if(sample->fault==8)cod1Actors[peers[2].actorIndex].nativeDataInitialized=0;
    if(sample->fault==9)spoil_census();
    if(sample->fault==10)++cod1Actors->observationTargets[2].serial;
    if(sample->fault==16){uint32_t bad=UINT32_C(0x7fc00000);memcpy(g_entities[peers[2].entity.slot].r.currentOrigin,&bad,4);}
    if(sample->fault==38){
        assert(cod1Actors[31].activation<0);
        cod1Actors[31].activation=0;
    }
    activeCount=0;
    for(int j=0;j<COD1_SENTIENT_CAPACITY;j++)activeCount+=cod1Sentients[j].activation>=0;
}
void map_observe(void){
    if(!armed||!window)return;
    ++checks;
    if(injected||!r243ActorFloatGameActive)return;
    switch(sample->fault){
    case 1:level.time+=50;break;
    case 2:++cod1EntityEpoch;break;
    case 3:++cod1EntityGeneration[peers[2].entity.slot];break;
    case 4:++cod1Sentients[2].ignoreMe30;break;
    case 5:++cod1Actors->observations.row[2].word[6];break;
    case 6:G_Cod1PlayerLifetimeRetire(g_entities);break;
    case 7:g_clients->pers.connected=CON_DISCONNECTED;break;
    case 11:++g_clients->ps.persistant[PERS_SPAWN_COUNT];break;
    case 35:++g_entities[144].r.currentAngles[YAW];break;
    case 36:spoil_census();break;
    case 37:{
        const GscAiArrayHost*h=G_Cod1AiArrayHost();
        GscAiArrayRequest q={0};GscAiArraySnapshot snap;
        q.team_mask=14;
        assert(!h->query(h->user,&q,&snap,NULL,0,lastCurrent,lastNonce));
        break;
    }
    case 39:cod1Actors[peers[2].actorIndex].alive=!cod1Actors[peers[2].actorIndex].alive;break;
    case 40:cod1Actors[peers[2].actorIndex].nativeData.entity.nativeEntityFlags|=2;break;
    case 41:VectorCopy(g_entities[144].r.currentOrigin,g_entities[peers[2].entity.slot].r.currentOrigin);break;
    case 42:cod1ActorByEntity[peers[2].entity.slot]=0;break;
    case 43:assert(cod1Actors[31].activation<0);cod1Actors[31].activation=0;break;
    case 44:assert(lastMapCheck);if(checks!=lastMapCheck)return;level.time+=50;break;
    case 45:assert(!lastCurrent(lastNonce));break;
    case 46:++cod1ActorSerial;break;
    default:return;
    }
    injected=1;
}
static int check_receiver(void*u,const GscEntityRef*ref){
    if(window)++bindings;
    return service->validate(service->user,ref);
}
static int checked(void*u,const R243ActorFloatRequest*q,R243ActorFloatReply*out,char*e,size_t size,int(*curr)(void*),void*ctx){
    R243ActorFloatRequest copy=*q;R243ActorFloatReply other={0x1234,43},before=*out;
    unsigned slot=q->entity.slot;
    assert(armed&&!called&&q->now==0&&q->program&&q->runtime&&q->catalog&&q->task&&q->call);
    assert(q->method==sample->method&&slot==((sample->fault==20||sample->fault==21)?0:144));
    ++called;
    lastCurrent=curr;lastNonce=ctx;
    assert(!service->query(service->user,&copy,out,e,size,curr,ctx));
    assert(!service->query(service->user,q,&other,e,size,curr,ctx));
    assert(!service->query(service->user,q,out,e,size-1,curr,ctx));
    assert(!service->query(service->user,q,out,e,size,curr,NULL));
    assert(other.bits==0x1234&&other.kind==43&&!memcmp(&before,out,sizeof(before)));
    copies+=4;
    int now=level.time;
    readyCheck=collect=returned=allocations=compares=span=allocationBytes=0;
    window=1;
    okGame=service->query(service->user,q,out,e,size,curr,ctx);
    window=0;
    assert(!r243ActorFloatGameActive);
    if(!fault&&okGame)lastMapCheck=checks;
    if(sample->fault==38||sample->fault==43)cod1Actors[31].activation=-1;
    if(sample->fault==42)cod1ActorByEntity[peers[2].entity.slot]=(unsigned char)(peers[2].actorIndex+1);
    if(sample->fault==3)--cod1EntityGeneration[peers[2].entity.slot];
    level.time=now;cod1EntityEpoch=77;
    if(okGame){
        R243ActorFloatReply saved=*out;
        assert(!service->query(service->user,q,out,e,size,curr,ctx)&&!memcmp(&saved,out,sizeof(saved)));
        ++replay;
        assert(out->kind==sample->kind&&out->bits==sample->value);
        ++compared;readFloat=out->kind==COD1_FLOAT_VALUE;
        switch(sample->fault){
            case 12:out->kind=0;break;
            case 13:out->bits=0x4cbebc21;break;
            case 14:out->kind=COD1_FLOAT_UNDEFINED;break;
            case 15:out->bits=0x7fc00000;break;
        }
    }else{
        assert(!memcmp(&before,out,sizeof(before)));
        ++denied;
    }
    return okGame;
}
int select_distance(GscSession*s,char*e,size_t cap){
    service=R243GameActorFloatHost();
    R243ActorFloatHost h={NULL,check_receiver,checked};
    if(!gsc_session_select_r202_ai_arrays(s,G_Cod1AiArrayHost(),e,cap))return 0;
    return samples[fault].method==1503?gsc_session_select_r243_actor_float(s,&h,e,cap):
        gsc_session_select_r243_actor_float_methods(s,&h,7u,e,cap);
}
static void start_commands(void){
    sample=samples+fault;
    assert(fault>=0&&(unsigned)fault<SAMPLE_COUNT);
    called=compared=checks=denied=copies=replay=seen=bodyWrites=bindings=activeCount=readFloat=retired=0;
    readyCheck=collect=returned=allocations=compares=span=allocationBytes=0;
    validations=accepted=invokes=injected=armed=window=okGame=0;
    lastCurrent=NULL;lastNonce=NULL;
    end_census();make_roster();armed=1;
}
void finish(void){
    armed=0;
    printf("observed name=%s active=%u wrote=%u calls=%u same=%u float=%u hold=%u copies=%u replay=%u checks=%u bindings=%u malloc=%u allocated=%u compared=%u span=%u ready=%u collect=%u rows=%u retired=%u fault=%d injected=%d\n",
        sample->name,activeCount,bodyWrites,called,compared,readFloat,denied,copies,replay,checks,bindings,allocations,allocationBytes,
        compares,span,readyCheck,collect,returned,retired,sample->fault,injected);
    assert(!cod1MapReview&&!cod1GenericOperation.busy&&!r243ActorFloatGameActive);
    assert(!validations&&!invokes&&!cod1ActorXAnim->tree.live&&!cod1GenericActors->used&&!cod1Actors->dobj.present);
    assert(!cod1ActorFloatDistanceRead.source&&!cod1ActorFloatDistanceRead.context&&!cod1ActorFloatDistanceRead.current);
    if(lastCurrent)assert(!lastCurrent(lastNonce));
    if(sample->fault>=35&&sample->fault<=46){
        assert((sample->fault!=38)==injected);
        assert(okGame==sample->ok);
        if(sample->fault==44)assert(lastMapCheck==checks);
    }
    if(sample->ok)assert(called==1&&okGame&&replay==1&&compared==1&&!denied);
    if((sample->fault>=1&&sample->fault<=7)||sample->fault==11)assert(injected&&!okGame);
    for(unsigned i=1;i<=used;i++)if(peers[i].serial)assert(G_Cod1ActorRelease(peers+i,NULL,0));
    assert(G_Cod1ActorRelease(&lease,NULL,0));
    ActorPoolReset();ActorGenericReset();assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}
