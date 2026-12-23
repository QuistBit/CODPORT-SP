/* GAME 52980, after a new shape has incremented the link counts. The
 * 4DAC0/4DB10 walk selects every active Actor. 5F2E0 carries one area
 * word forward. Validate that operation for every affected path before
 * committing any of them, without invoking scripts or movement. */
#include "../g_cod1_badplace_links.h"

int G_Cod1ActorsBadplace(const C1BPPlan *plan,uint64_t receipt){
 unsigned char next[C1PF_BYTES],drop[COD1_ACTOR_CAPACITY]={0};
 unsigned area[COD1_ACTOR_CAPACITY];
 if(!plan||!receipt||!plan->added||!G_Cod1BadplacePublishing(plan,receipt))return 0;
 for(unsigned i=0;i<COD1_ACTOR_CAPACITY;i++){
  const cod1ActorRecord_t *a=cod1Actors+i;
  const unsigned char *p=(const unsigned char*)a->defaults.pathWords;
  cod1ActorLease_t l;
  int blocked,count;
  if(a->activation<0||(count=C1PFShort(p,0x380))<=1)continue;
  if(!SentientLeaseForEntity(&a->owner,&l)||l.kind!=COD1_ACTOR_LEASE_ACTOR||
     l.actorIndex!=i||a->pathGraphReceipt!=receipt||a->pathPlanning)return 0;
  blocked=C1BPBlocked(plan,p,count,cod1Sentients[l.sentientIndex].defaults.team);
  if(blocked<0)return 0;
  if(!blocked)continue;
  if(!C1PFRetire(next,p,g_entities[l.entity.slot].r.currentOrigin))return 0;
  area[i]=C1PFWord(next,0x3b0);
  drop[i]=1;
 }
 if(!G_Cod1BadplacePublishing(plan,receipt))return 0;
 for(unsigned i=0;i<COD1_ACTOR_CAPACITY;i++)if(drop[i]){
  cod1ActorRecord_t *a=cod1Actors+i;
  unsigned char *p=(unsigned char*)a->defaults.pathWords;
  C1PFSetWord(p,0x3b0,area[i]);
  C1PFSetWord(p,0x380,0);
  a->pathGraphReceipt=0;
  a->defaults.cell0774=0;
 }
 return 1;
}
