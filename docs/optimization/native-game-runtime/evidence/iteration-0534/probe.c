/* Observe the optional getter and visits. Only the area, fog, visibility
 * replies and diagnostic sink are supplied by this fixture. */
#define trap_Cod1SpatialArea TestArea
#define trap_Cod1SpatialBoxSight TestSight
#define G_Cod1DirectFogVisibility TestFog
#define G_DPrintf TestMessage
#include "host.inc"
#include <assert.h>
#include <stdio.h>
#define ONLY_TYPES
#include "samples.inc"
void setup_player(void);
void setup_spawner(int);
int stamp(void);
void retire_stamp(void);
static const Sample *p;
static const GscActorSpawnRequest *borrowed;
static int fault,hit,names,areas,visits,fogs,sights,reason,called;
static uint64_t serial;
void step(int now){level.time=now;level.previousTime=now-50;level.framenum++;}
void setup(const Sample *t){
    p=t;fault=t->fault;hit=names=areas=visits=fogs=sights=reason=called=0;
    memset(g_entities,0,sizeof(g_entities));memset(&level,0,sizeof(level));
    memset(cod1EntityGeneration,0,sizeof(cod1EntityGeneration));
    ActorPoolReset();NativeStaticMapReset();
    cod1EntityEpoch=77;cod1EntityActive=cod1EntityReady=1;
    level.maxclients=1;level.clients=g_clients;level.gentities=g_entities;level.num_entities=147;
    g_gametype.integer=GT_SINGLE_PLAYER;g_cod1AIDisableSpawn.integer=p->disable;
    step(5000-p->frames*50);
    for(int i=144;i<=146;i++){
        g_entities[i].inuse=1;g_entities[i].s.number=i;cod1EntityGeneration[i]=3;
    }
    gentity_t*e=g_entities+144;
    e->spawnflags=1;e->classname="actor_probe";e->targetname="other";e->count=p->count;
    VectorCopy(p->origin,e->s.origin);
    setup_spawner(p->previous);
    GscEntityRef ref={77,144,3};
    assert(G_Cod1SpawnerIntakeIdentity(&ref));
    cod1ActorLease_t lease;
    ref.slot=145;
    assert(G_Cod1ActorReserve(&ref,&lease,NULL,0));
    g_entities[145].r.linked=qtrue;g_entities[145].health=p->hp;g_entities[146].r.linked=qtrue;
    assert(ActorInheritedCertificate(&ref,lease.serial));
    setup_player();
    g_entities[0].classname="player";g_clients[0].ps.viewheight=60;
    VectorCopy(p->viewer,g_entities[0].r.currentOrigin);
    g_entities[0].r.currentOrigin[2]-=60;
    g_clients[0].ps.pm_type=p->pm==4?PM_DEAD:p->pm==2?PM_NOCLIP:PM_NORMAL;
    ref.slot=0;ref.generation=1;
    vec3_t eye;
    assert(ActorPlayerEye(&ref,eye)&&!memcmp(eye,p->viewer,sizeof(eye)));
    serial=cod1ActorFactorySerial;
}
int validate(const GscEntityRef*r){return r&&r->slot==144&&G_Cod1EntitySameAllocation(r);}
static void ObserveName(const cod1NativeStaticText_t*target){
    assert(++names==1&&p->factory);
    assert(target->present==(p->target!=NULL));
    if(p->target&&strcmp(p->target,target->text)){
        fprintf(stderr,"original=%d expected '%s' received '%s'\n",p->original,p->target,target->text);exit(4);
    }
}
static void ObserveSlot(int n){
    if(!fault)assert(visits<p->inspection&&p->visited[visits]==n);
    visits++;
}
int TestArea(const cod1SpatialAreaQuery_t *q,int*slots,int cap,int*count){
    assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q)&&q->contentsMask==0x0200c000);
    assert(!memcmp(q->mins,p->mins,12)&&!memcmp(q->maxs,p->maxs,12));
    assert(++areas==1&&cap==MAX_GENTITIES&&p->area&&names);
    memcpy(slots,p->members,p->members_n*sizeof(int));*count=p->members_n;
    if(fault>=1&&fault<=15){
        hit++;
        switch(fault){
            case 1:return COD1_SPATIAL_OK+1;
            case 2:*count=-1;break;
            case 3:*count=cap+1;break;
            case 4:((cod1SpatialAreaQuery_t*)q)->mins[1]+=1;break;
            case 5:slots[0]=ENTITYNUM_WORLD;*count=1;break;
            case 6:slots[0]=145;*count=1;g_entities[145].r.linked=0;break;
            case 7:slots[0]=145;*count=1;cod1EntityGeneration[145]++;break;
            case 8:g_entities[144].count++;break;
            case 9:cod1EntityGeneration[144]++;break;
            case 10:level.time++;break;
            case 11:level.framenum++;break;
            case 12:level.previousTime++;break;
            case 13:ActorFactoryReset();break;
            case 14:g_entities[144].r.currentOrigin[0]+=1;break;
            case 15:((GscActorSpawnRequest*)borrowed)->arg_count=2;break;
        }
    }
    return COD1_SPATIAL_OK;
}
int TestSight(const cod1SpatialTraceQuery_t*q,int*blocked){
    assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q)&&q->contentsMask==1);
    assert(q->passEntity[0]==0&&q->passEntity[1]==144&&areas&&fogs==1&&sights<p->sight);
    assert(!memcmp(q->start,p->viewer,12)&&!memcmp(q->end,p->samples[sights],12));
    *blocked=sights++!=p->clear;
    if(sights==3&&fault>=16&&fault<=20){
        hit++;
        switch(fault){
            case 16:return COD1_SPATIAL_OK+1;
            case 17:*blocked=2;break;
            case 18:((cod1SpatialTraceQuery_t*)q)->end[2]+=1;break;
            case 19:g_entities[0].r.currentOrigin[1]+=1;break;
            case 20:cod1EntityGeneration[0]++;break;
        }
    }
    return COD1_SPATIAL_OK;
}
qboolean TestFog(cod1DirectFogVisibility_t*out){
    assert(p->range&&areas&&++fogs<=2);
    memset(out,0,sizeof(*out));memcpy(&out->squared,&p->fog,4);
    if(fault==21){hit++;return qfalse;}
    if(fault==22&&fogs==2){hit++;out->retained[0]=1;}
    if(fault==23){hit++;out->squared=-1;}
    return qtrue;
}
void QDECL TestMessage(const char*fmt,...){
    assert(!reason&&names);
    if(strstr(fmt,"ai_disableSpawn"))reason=1;
    else{
        va_list args;va_start(args,fmt);
        assert(!strcmp(va_arg(args,const char*),"other"));
        const char*why=va_arg(args,const char*);
        reason=!strcmp(why,"player view")?3:!strcmp(why,"occupancy")?2:-1;
        va_end(args);
    }
    assert(reason==p->reason);
    if(fault==24){hit++;retire_stamp();}
    if(fault==25){hit++;level.framenum++;}
    if(fault==26){hit++;g_clients[0].ps.viewheight++;}
}
int invoke(GscSession*s,uint64_t id,const GscActorSpawnRequest*q,GscActorSpawnTicket*t,int*created,char*e,size_t size){
    GscActorSpawnRequest copy=*q;GscActorSpawnTicket wrong={0};int n=-1;
    assert(++called==1&&level.time==5000);
    assert(gsc_session_spawn_call_current(s,id,q,5000));
    assert(!gsc_session_spawn_call_current(s,id+1,q,5000));
    assert(!gsc_session_spawn_call_current(s,id,q,4950));
    assert(!gsc_session_spawn_call_current(s,id,&copy,5000));
    assert(!gsc_session_model_starting(s,id,5000));
    assert(!G_Cod1ActorFactoryPrepareSession(s,id,&copy,&wrong,&n,NULL,0)&&!n&&!wrong.operation);
    borrowed=q;
    int ok=G_Cod1ActorFactoryPrepareSession(s,id,q,t,created,e,size);
    borrowed=NULL;
    assert(!*created&&!t->operation);
    return ok;
}
void ledger(void){
    printf("name=%d area=%d visits=%d fog=%d probes=%d diag=%d serial=%d injected=%d",
        names,areas,visits,fogs,sights,reason,(int)(cod1ActorFactorySerial-serial),hit);
}
void verify(void){
    assert(!cod1ActorFactory.phase&&!cod1ActorFactory.busy&&called==1);
    assert(level.num_entities==147&&stamp()==(fault==24?5000:p->previous));
    assert(g_entities[144].count==p->count+(fault==8));
    assert(cod1ActorFactorySerial==serial+(p->decision==1&&!fault));
    assert(hit==!!fault);
    if(!fault){
        assert(names==p->factory&&areas==p->area&&visits==p->inspection&&fogs==2*p->range);
        assert(sights==p->sight&&reason==p->reason);
    }
}
