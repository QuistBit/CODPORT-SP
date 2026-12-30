/* Map address space and registry snapshot are controlled. */
#include "g_cod1_actor_bootstrap.h"
static cod1ActorBootstrapSnapshot_t cod1ActorPrefix;
static vmCvar_t gameMode;
static int mapPresent;
#define g_gametype gameMode
#define G_Cod1MapEntities() mapPresent
#define G_Cod1EntityMapEpoch() cod1EntityEpoch
#define Cod1ActorPrefixPrivate(p,n) C1ANC14_Overlap(p,n,&cod1ActorPrefix,sizeof(cod1ActorPrefix))
#define Cod1AiRefEqual ActorRefEqual
#include "placed.inc"
static void placed(void){
 cod1ActorBootstrapSnapshot_t*b=&cod1ActorPrefix;
 cod1ActorBootstrapRow_t*r=b->rows;
 memset(b,0,sizeof(*b));b->epoch=77;b->receipt=37;mapPresent=1;gameMode.integer=GT_SINGLE_PLAYER;
 b->enabled=b->declarationsReady=b->sealed=b->selected=b->runAttempted=b->placedRows=1;
 r->entity=lease.entity;r->lease=lease;r->accounted=r->startupConsumed=1;
 r->stage=COD1_ACTOR_ENTRY_ENTERED;r->entryStatus=GSC_ENTITY_ENTRY_RETURNED;
 CHECK(!FreshBootstrapTarget(&lease));b->runComplete=1;
 CHECK(FreshBootstrapTarget(&lease)&&!FreshBootstrapTarget(&r->lease));
 r->stage=COD1_ACTOR_ENTRY_LINKED;CHECK(!FreshBootstrapTarget(&lease));r->stage=COD1_ACTOR_ENTRY_ENTERED;
 r->entryStatus=GSC_ENTITY_ENTRY_RETURNED+1;CHECK(!FreshBootstrapTarget(&lease));r->entryStatus=GSC_ENTITY_ENTRY_RETURNED;
 r->startupConsumed=0;CHECK(!FreshBootstrapTarget(&lease));r->startupConsumed=1;
 r->retired=1;CHECK(!FreshBootstrapTarget(&lease));r->retired=0;
 r->lease.serial++;CHECK(!FreshBootstrapTarget(&lease));r->lease.serial--;
 b->placedRows=2;r[1]=*r;CHECK(!FreshBootstrapTarget(&lease));b->placedRows=1;
 mapPresent=0;CHECK(!FreshBootstrapTarget(&lease));mapPresent=1;
 CHECK(FreshBootstrapTarget(&lease));
}
