#define G_Cod1MapEntities ProbeMapEntities
#include "gsc_host/g_cod1_entity_host.c"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>

static int world=1,spawns,errors,expected_error,birth_on_unlink;
qboolean ProbeMapEntities(void){return world?qtrue:qfalse;}
void observe_error(const char*line){
    if(!expected_error){fprintf(stderr,"unexpected: %s\n",line);abort();}
    --expected_error;++errors;
}
void observe_spawn(gentity_t*e,uint64_t tx){
    assert(e==g_entities && tx && e->client==g_clients);
    assert(e->client->pers.connected==CON_CONNECTED);
    ++spawns;
    ++e->client->ps.persistant[PERS_SPAWN_COUNT];
    e->r.linked=qtrue; e->health=100;e->s.eType=ET_PLAYER;
    e->client->ps.pm_type=PM_NORMAL;
}
void observe_unlink(gentity_t*e){
    assert(e==g_entities);
    e->r.linked=qfalse;
    if(birth_on_unlink){
        birth_on_unlink=0;
        G_InitGentity(e);
    }
}
static void setup(void){
    memset(&level,0,sizeof(level));memset(g_entities,0,sizeof(gentity_t)*MAX_GENTITIES);
    memset(g_clients,0,sizeof(gclient_t)*MAX_CLIENTS);
    g_gametype.integer=GT_SINGLE_PLAYER;
    level.maxclients=1;level.clients=g_clients;level.num_entities=160;level.time=1000;
    g_entities->client=g_clients;
    G_Cod1EntityMapBegin();
    G_Cod1EntityMapReady();
    assert(cod1EntityReady);
}
static unsigned active(void){
    int i;unsigned n=0;
    for(i=0;i<COD1_SENTIENT_CAPACITY;i++)n+=cod1Sentients[i].activation>=0;
    return n;
}
static cod1ActorLease_t connect_player(unsigned k){
    cod1ActorLease_t lease;
    GscEntityRef ref;
    cod1PlayerLifetime_t r;
    assert(!ClientConnect(0,qtrue,qfalse));
    assert(g_clients->pers.connected==CON_CONNECTING);
    assert(G_Cod1EntityCapture(g_entities,&ref));
    assert(!G_Cod1PlayerLifetimeConnecting(&ref) && !G_Cod1PlayerSentientConnect(&ref));
    assert(!G_Cod1PlayerLifetimeRead(&ref,&r));
    assert(!G_Cod1CompletedLocalPlayer());
    assert(SentientLeaseForEntity(&ref,&lease));
    assert(lease.kind==COD1_ACTOR_LEASE_PLAYER && lease.actorIndex==COD1_ACTOR_NO_INDEX);
    assert(lease.sentientIndex==k && active()==1 && !cod1ActorByEntity[0]);
    assert(cod1Sentients[k].defaults.team==2 && cod1Sentients[k].defaults.threatbias==0x3f800000u);
    assert(cod1Sentients[k].activation==level.time && !cod1Sentients[k].rawGoal.node0040);
    assert(G_Cod1PlayerSentientCurrent(&ref,lease.serial));
    assert(!G_Cod1PlayerSentientCurrent(&ref,lease.serial+1));
    return lease;
}
static void cycle(unsigned i){
    unsigned k=i%36;
    int begin=i%3!=1;
    cod1ActorLease_t lease,again;
    cod1PlayerLifetime_t r;
    level.time=1000+50*i;
    lease=connect_player(k);
    assert(lease.entity.generation==i+1);
    cod1Sentients[k].rawGoal.node0040=0x7890u;
    if(begin){
        ClientBegin(0);
        assert(G_Cod1PlayerLifetimeRead(&lease.entity,&r));
        assert(r.spawn_count==1 && G_Cod1PlayerLifetimeSameCompleted(&r));
        assert(G_Cod1CompletedLocalPlayer()==g_entities);
        assert(SentientLeaseForEntity(&lease.entity,&again)&&!memcmp(&lease,&again,sizeof(lease)));
        assert(cod1Sentients[k].rawGoal.node0040==0x7890u && active()==1);
    }
    ClientDisconnect(0);
    assert(!g_entities->inuse && g_clients->pers.connected==CON_DISCONNECTED);
    assert(!cod1SentientByEntity[0] && active()==0);
    assert(!G_Cod1PlayerSentientCurrent(&lease.entity,lease.serial));
    assert(!G_Cod1PlayerLifetimeRead(&lease.entity,&r));
    assert(cod1Sentients[k].activation==-2-(int)i);
    printf("%u %u %d %d %d\n",i,k,level.time,cod1Sentients[k].activation,begin);
}
int main(void){
    cod1ActorLease_t lease,other;
    cod1PlayerLifetime_t r;
    GscEntityRef ref;
    int i,old;
    setvbuf(stdout,NULL,_IONBF,0);
    setup();
    for(i=0;i<38;i++)cycle(i);
    assert(spawns==25);
    setup();lease=connect_player(0);ClientBegin(0);
    assert(G_Cod1PlayerLifetimeRead(&lease.entity,&r));old=spawns;
    assert(!G_Cod1PlayerSentientReserve(&lease.entity,&other,NULL,0));
    ClientBegin(0);
    assert(spawns==old+1 && !G_Cod1PlayerLifetimeSameCompleted(&r));
    assert(G_Cod1PlayerLifetimeRead(&lease.entity,&r) && r.spawn_count==2);
    assert(G_Cod1PlayerSentientCurrent(&lease.entity,lease.serial)&&active()==1);
    ClientDisconnect(0);
    setup();lease=connect_player(0);
    assert(!G_Cod1PlayerSentientReserve(&lease.entity,&other,NULL,0));
    setup();other=connect_player(0);
    assert(!G_Cod1PlayerSentientCurrent(&lease.entity,lease.serial));
    assert(G_Cod1PlayerSentientCurrent(&other.entity,other.serial));
    old=spawns;expected_error=1;
    G_InitGentity(g_entities);ClientBegin(0);
    assert(!expected_error && !active() && spawns==old);
    setup();lease=connect_player(0);
    expected_error=1;birth_on_unlink=1;g_entities->r.linked=qtrue;
    ClientBegin(0);
    assert(!expected_error && !birth_on_unlink && !active() && spawns==old);
    setup();lease=connect_player(0);ClientBegin(0);
    expected_error=1;birth_on_unlink=1;
    ClientDisconnect(0);
    assert(!expected_error && !birth_on_unlink && !active());
    assert(G_Cod1EntityCapture(g_entities,&ref) && ref.generation==lease.entity.generation+1);
    setup();lease=connect_player(0);cod1SentientByEntity[0]=2;expected_error=1;
    ClientBegin(0);assert(!expected_error && !G_Cod1CompletedLocalPlayer());
    setup();g_clients->pers.connected=CON_CONNECTING;
    assert(!G_Cod1PlayerSentientConnect(NULL));
    expected_error=1;ClientBegin(0);assert(!expected_error && !active());
    setup();for(i=0;i<36;i++)cod1Sentients[i].activation=2;
    expected_error=1;assert(ClientConnect(0,qtrue,qfalse)!=NULL);
    assert(!expected_error && active()==36 && !cod1SentientByEntity[0]);
    setup();world=0;assert(!ClientConnect(0,qtrue,qfalse));assert(!active()&&!g_entities->inuse);
    world=1;setup();g_entities->r.svFlags=SVF_CASTAI;
    assert(!ClientConnect(0,qtrue,qfalse)&&!active()&&!g_entities->inuse);
    assert(errors==6);
    printf("rebegin=1 stale_epoch=1 denied=%d foreign=2\n",errors);
    return 0;
}
