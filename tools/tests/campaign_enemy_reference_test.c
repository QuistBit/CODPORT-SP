/* cl /std:c11 /O2 /W3 tools/tests/campaign_enemy_reference_test.c
 * Compile the actual GAME accessor with an allocation fixture. The VM's
 * reference adapter consumes a completely zero reference as undefined. */
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <stdint.h>
typedef struct { uint64_t epoch; unsigned slot,generation; } GscEntityRef;
typedef struct { int enemyKnown; GscEntityRef enemy; } cod1SentientRecord_t;
static uint64_t cod1ActorEngineSceneBusyEpoch;
static const GscEntityRef ids[]={{2,0,9},{2,3,7},{2,4,8}};
static cod1SentientRecord_t pool[3];
static int retired=-1,blocked;
static int ActorArguments(const void*a,size_t bytes,void*b,size_t count,char*e,size_t cap){
 return a&&b&&bytes==count&&(e||!cap);
}
static int ActorOverlap(const void*a,size_t n,const void*b,size_t z){
 uintptr_t x=(uintptr_t)a,y=(uintptr_t)b;
 return x<y?y-x<n:x-y<z;
}
static int ScriptSentientProtected(const void*p,size_t n){
 return blocked||(p&&n&&ActorOverlap(p,n,pool,sizeof(pool)));
}
static const cod1SentientRecord_t*ScriptSentientOwner(const GscEntityRef*r){
 int i;
 for(i=0;i<3;i++)if(i!=retired&&!memcmp(r,ids+i,sizeof(*r)))return pool+i;
 return NULL;
}
static void EntityError(char*p,size_t n,const char*s){if(p&&n)snprintf(p,n,"%s",s);}
#include "../../src/game/gsc_host/g_cod1_actor_enemy_reference.inc"

static int cases;
static void check(GscEntityRef r,int ok,GscEntityRef target){
 GscEntityRef value={3,2,1},prior=value;
 cod1SentientRecord_t before[3];
 char error[128]={0};
 memcpy(before,pool,sizeof(pool));
 assert(ActorScriptEnemyReference(&r,&value,error,sizeof(error))==ok);
 assert(!memcmp(&value,ok?&target:&prior,sizeof(value)));
 assert(!memcmp(before,pool,sizeof(pool)));++cases;
}
int main(void){
 GscEntityRef none={0},alias=ids[1],out={0};
 check(ids[1],0,none);
 pool[1].enemyKnown=1;check(ids[1],1,none);
 pool[1].enemy=ids[0];check(ids[1],1,ids[0]);
 pool[1].enemy=ids[2];check(ids[1],1,ids[2]);
 pool[0].enemyKnown=1;pool[0].enemy=ids[1];check(ids[0],1,ids[1]);
 retired=0;check(ids[0],0,none);
 retired=2;check(ids[1],0,none);
 retired=-1;
 ++pool[1].enemy.generation;check(ids[1],0,none);
 pool[1].enemy=ids[0];pool[1].enemy.epoch++;check(ids[1],0,none);
 pool[1].enemy=none;pool[1].enemy.slot=1;check(ids[1],0,none);
 pool[1].enemy=ids[0];pool[1].enemy.generation=0;check(ids[1],0,none);
 pool[1].enemy=ids[0];blocked=1;check(ids[1],0,none);blocked=0;
 cod1ActorEngineSceneBusyEpoch=2;check(ids[1],0,none);cod1ActorEngineSceneBusyEpoch=0;
 assert(!ActorScriptEnemyReference(&alias,&alias,NULL,0));
 assert(!memcmp(&alias,ids+1,sizeof(alias)));
 assert(!ActorScriptEnemyReference(ids+1,&pool[1].enemy,NULL,0));
 assert(!ActorScriptEnemyReference(NULL,&out,NULL,0));
 assert(!ActorScriptEnemyReference(ids+1,NULL,NULL,0));
 printf("PASS %d field cases, 4 ownership and buffer refusals\n",cases);
 return 0;
}
