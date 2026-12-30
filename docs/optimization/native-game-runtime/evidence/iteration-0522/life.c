#define G_Cod1MapEntities ProbeMapEntities
#include "gsc_host/g_cod1_entity_host.c"
#include <assert.h>
qboolean ProbeMapEntities(void){return qtrue;}
void begin_world(int target){
    memset(g_entities,0,sizeof(g_entities));memset(&level,0,sizeof(level));
    memset(cod1ScriptReservation,0,sizeof(cod1ScriptReservation));
    cod1EntityEpoch=77;cod1EntityActive=cod1EntityReady=1;
    level.time=17050;level.num_entities=(target<148?148:target+1);
    level.gentities=g_entities;level.clients=g_clients;level.maxclients=1;
    g_gametype.integer=GT_SINGLE_PLAYER;
    for(int i=0;i<level.num_entities;i++){
        g_entities[i].s.number=i;
        g_entities[i].inuse=i!=144&&i!=146&&i!=147;
        cod1EntityGeneration[i]=2;
    }
    G_InitMemory();
}
void change_gen(int i,int delta){cod1EntityGeneration[i]+=delta;}
int current_id(const GscEntityRef *q){return G_Cod1EntitySameAllocation(q);}
int get_id(int slot,GscEntityRef *q){return G_Cod1EntityCapture(g_entities+slot,q);}
int exposed_id(const GscEntityRef *q){return EntityValidate(NULL,q);}
int actual_lookup(const char *n,const char *k,GscEntityRef *q,int *found,char *e,size_t cap){
    return EntityLookup(NULL,n,k,q,found,e,cap);
}
void tick(int t){level.time=t;}
