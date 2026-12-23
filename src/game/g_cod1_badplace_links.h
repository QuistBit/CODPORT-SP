#ifndef G_COD1_BADPLACE_LINKS_H
#define G_COD1_BADPLACE_LINKS_H
#include "bg_cod1_badplace.h"
#include "g_cod1_dynamic_path_core.h"
#include <limits.h>
#include <stdio.h>

/* GAME 578F0/57960/57A10/57AD0/57EA0. A name is a case-sensitive
 * interned script string. Keep its bytes, never borrow a VM string slot. */
enum { C1BP_LIMIT=32,C1BP_NAME=128 };
typedef struct {
 C1BPShape shape;
 char name[C1BP_NAME];
 int end;
 unsigned teams;
} C1BPSlot;
typedef struct { C1BPSlot slot[C1BP_LIMIT]; } C1BPPool;
typedef struct {
 const C1DPNode *nodes;
 const C1DPLink *links;
 unsigned count,linkCount;
} C1BPGraph;
typedef struct {
 C1BPPool next;
 C1BPGraph graph;
 uint32_t *counters;
 int added,changed;
} C1BPPlan;

int G_Cod1BadplacePublishing(const C1BPPlan *,uint64_t);
int G_Cod1ActorsBadplace(const C1BPPlan *,uint64_t);
static int C1BPDue(const C1BPPool *pool,int now){
 for(unsigned i=0;i<C1BP_LIMIT;i++)
  if(pool->slot[i].teams&&now>=pool->slot[i].end)return 1;
 return 0;
}
/* Work on just the four team bytes of every physical link. Even a link
 * on the disconnected side of a dynamic owner may become active later. */
static int C1BPBegin(C1BPPlan *plan,const C1BPPool *pool,const C1BPGraph *g){
 unsigned end=0;
 memset(plan,0,sizeof(*plan));
 if(!g||!pool||g->count>2048||(g->count&&!g->nodes)||g->linkCount>32767u*g->count||
    (g->linkCount&&!g->links))return 0;
 for(unsigned i=0;i<g->count;i++){
  const C1DPNode *n=g->nodes+i;
  if(n->first!=end||n->count>32767||n->active>n->count||
     n->count>g->linkCount-end||!C1BPVector(n->origin))return 0;
  for(unsigned j=0;j<n->count;j++){
   const C1DPLink *link=g->links+end+j;
   if(link->target>=g->count||(j<n->active?link->blockers!=0:link->blockers==0))return 0;
  }
  end+=n->count;
 }
 if(end!=g->linkCount)return 0;
 if(end){
  plan->counters=malloc((size_t)end*sizeof(uint32_t));
  if(!plan->counters)return 0;
  for(unsigned i=0;i<end;i++)plan->counters[i]=g->links[i].payload[0];
 }
 plan->graph=*g;
 plan->next=*pool;
 return 1;
}
static void C1BPEnd(C1BPPlan *plan){
 free(plan->counters);
 plan->counters=NULL;
}
static int C1BPAdjust(C1BPPlan *plan,const C1BPSlot *slot,int change){
 C1BPVolume v;
 const C1BPGraph *g=&plan->graph;
 if(!slot->teams||(slot->teams&~14u)||!C1BPPrepare(&v,&slot->shape))return 0;
 for(unsigned i=0;i<g->count;i++){
  const C1DPNode *n=g->nodes+i;
  C1BPSource from;
  if(!n->count||!C1BPSourceNear(&v,n->origin,&from))continue;
  for(unsigned j=n->first;j<n->first+n->count;j++){
   const float *b=g->nodes[g->links[j].target].origin;
   unsigned char *p=(unsigned char*)&plan->counters[j];
   if(!C1BPEnters(&v,&from,n->origin,b))continue;
   for(unsigned team=1;team<4;team++)if(slot->teams&(1u<<team)){
    int value=p[team]+change;
    if(value<0||value>255)return 0;
    p[team]=(unsigned char)value;
    plan->changed=1;
   }
  }
 }
 return 1;
}
static int C1BPRemove(C1BPPlan *plan,C1BPSlot *slot){
 if(!C1BPAdjust(plan,slot,-1))return 0;
 memset(slot,0,sizeof(*slot));
 return 1;
}
static int C1BPExpire(C1BPPlan *plan,int now){
 for(unsigned i=0;i<C1BP_LIMIT;i++){
  C1BPSlot *slot=plan->next.slot+i;
  if(slot->teams&&now>=slot->end&&!C1BPRemove(plan,slot))return 0;
 }
 return 1;
}
/* Delete has no shape. Replacing an existing entry releases its contribution
 * first, then allocates the lowest free slot, even in a full pool. */
static int C1BPChange(C1BPPlan *plan,const char *name,int now,int duration,
                      const C1BPShape *shape,unsigned teams){
 size_t len;
 if(!name||!memchr(name,0,C1BP_NAME))return 0;
 len=strlen(name);
 if(!len&&(!shape||duration<=0))return 0;
 if(len)for(unsigned i=0;i<C1BP_LIMIT;i++){
  C1BPSlot *slot=plan->next.slot+i;
  if(slot->teams&&!strcmp(slot->name,name)){
   if(!C1BPRemove(plan,slot))return 0;
   break;
  }
 }
 if(!shape)return 1;
 for(unsigned i=0;i<C1BP_LIMIT;i++){
  C1BPSlot *slot=plan->next.slot+i;
  if(!slot->teams){
   uint32_t stop=duration>0?(uint32_t)now+(uint32_t)duration:INT_MAX;
   memcpy(&slot->end,&stop,4);
   slot->shape=*shape;
   slot->teams=teams;
   memcpy(slot->name,name,len+1);
   if(!C1BPAdjust(plan,slot,1))return 0;
   plan->added=1;
   return 1;
  }
 }
 return 0;
}
/* GAME 63680 -> 6F2D0. Path rows run backwards from the goal. Ignore
 * synthetic points and absent links. Only the first matching link counts. */
static int C1BPBlocked(const C1BPPlan *plan,const unsigned char *path,int count,unsigned team){
 const C1BPGraph *g=&plan->graph;
 if(count<0||count>32||team>3||(count&&!path))return -1;
 for(int k=count-1;k>0;k--){
  int32_t source,target;
  const C1DPNode *n;
  memcpy(&source,path+28*k+24,4);
  memcpy(&target,path+28*(k-1)+24,4);
  if(source<0||target<0)continue;
  if((unsigned)source>=g->count||(unsigned)target>=g->count)return -1;
  n=g->nodes+source;
  for(unsigned j=n->first;j<n->first+n->count;j++){
   if(g->links[j].target==target){
    if(((const unsigned char*)&plan->counters[j])[team])return 1;
    break;
   }
  }
 }
 return 0;
}
/* No calls back into GAME while publishing. The same graph pin covers
 * the path retirement and this last store. */
static void C1BPPublish(C1BPPlan *plan,C1BPPool *pool,C1DPLink *links){
 if(plan->changed)for(unsigned i=0;i<plan->graph.linkCount;i++)
  links[i].payload[0]=plan->counters[i];
 *pool=plan->next;
}
#endif
