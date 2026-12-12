#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define COD1_GSC_TEST_WIP 1
#include "g_cod1_actor_bootstrap.h"
#define CHECK(v) do{if(!(v)){fprintf(stderr,"%d %s\n",__LINE__,#v);exit(1);}}while(0)
static cod1ActorBootstrapSnapshot_t cod1ActorPrefix;
static int ok,reads,allocs,frees,compares;
static size_t bytes;
static int Cod1ActorPrefixOwner(void){++reads;return ok;}
static int Cod1ActorPrefixPrivate(const void*p,size_t n){return p==&cod1ActorPrefix.rows[0].lease;}
static int Cod1AiOverlap(const void*a,size_t n,const void*b,size_t k){CHECK(!b&&!k);return 0;}
static int Cod1AiError(char*e,size_t c,const char*what){return 0;}
static void* counted(size_t n){++allocs;bytes+=n;return malloc(n);}
static void counted_free(void*p){++frees;free(p);}
#define malloc counted
#define free counted_free
#include "placed_bodies.inc"
#undef malloc
#undef free
int main(void){
 cod1ActorBootstrapSnapshot_t *b=&cod1ActorPrefix,saved;
 unsigned n,k,c,i;int prev,now;
 for(n=1;n<=COD1_ACTOR_CAPACITY;n++){
  memset(b,0,sizeof(*b));b->epoch=77;b->receipt=31;b->placedRows=n;
  b->enabled=b->declarationsReady=b->sealed=b->selected=b->runAttempted=b->runComplete=1;
  for(i=0;i<n;++i){
   cod1ActorBootstrapRow_t*r=&b->rows[i];r->entity.epoch=77;r->entity.slot=150+i;r->entity.generation=3;
   r->lease.entity=r->entity;r->lease.serial=i+500;r->lease.actorIndex=i;r->lease.kind=COD1_ACTOR_LEASE_ACTOR;
   r->startupConsumed=1;r->stage=COD1_ACTOR_ENTRY_ENTERED;r->entryStatus=GSC_ENTITY_ENTRY_RETURNED;
  }
  saved=*b;
  for(k=0;k<n;++k)for(c=0;c<=19;++c){
   cod1ActorBootstrapRow_t*r=&b->rows[k];cod1ActorLease_t l;*b=saved;l=r->lease;ok=1;
   switch(c){
    case 1:ok=0;break;case 2:b->epoch++;break;case 3:b->receipt=0;break;
    case 4:b->enabled=0;break;case 5:b->declarationsReady=0;break;case 6:b->sealed=0;break;
    case 7:b->selected=0;break;case 8:b->runAttempted=0;break;case 9:b->runComplete=0;break;
    case 10:b->closed=1;break;case 11:b->invalid=1;break;case 12:b->placedRows=COD1_ACTOR_CAPACITY+1;break;
    case 13:r->retired=1;break;case 14:r->startupConsumed=0;break;case 15:r->stage++;break;
    case 16:r->entryStatus++;break;case 17:l.serial++;break;case 18:l.entity.generation++;break;
    case 19:if(n>1)b->rows[(k+1)%n]=*r;else b->placedRows=0;break;
   }
   allocs=frees=reads=0;bytes=0;prev=Previous(&l);
   CHECK(allocs==1&&bytes==sizeof(*b)&&frees==1&&reads==1);
   allocs=frees=reads=0;bytes=0;now=FreshBootstrapTarget(&l);
   CHECK(!allocs&&!bytes&&!frees&&reads==1&&prev==now&&now==(c==0));++compares;
  }
 }
 *b=saved;CHECK(!FreshBootstrapTarget(&b->rows[0].lease)&&!FreshBootstrapTarget(NULL));
 printf("rows=1..%u rowBytes=%u snapshotBytes=%u comparisons=%d oldAllocFree=1/1 newAllocFree=0/0 oldOwner=1 newOwner=1\n",
        COD1_ACTOR_CAPACITY,(unsigned)sizeof(b->rows[0]),(unsigned)sizeof(*b),compares);
 return 0;
}
