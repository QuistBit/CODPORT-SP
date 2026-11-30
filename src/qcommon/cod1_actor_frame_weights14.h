#ifndef COD1_ACTOR_FRAME_WEIGHTS14_H
#define COD1_ACTOR_FRAME_WEIGHTS14_H
/* Server numeric projection of ENGINE47B190/47B090. An inactive ancestor
 * snaps descendant current weights to goals without copying their old phases.
 * This does NOT allocate/free native slots, clear notify ownership, or prove a
 * runtime node absent. Opposite-half lifetime remains with its actual owner. */
#include "cod1_actor_generic_tree14.h"
#include "cod1_actor_clock_changes.h"

static int C1AFW14_Project(c1ClockChanges_t *changes,c1atl14Node_t *nodes,unsigned i,float dt,int *prune){
 c1atl14Node_t value=nodes[i];
 if(*prune){value.remaining=0;value.currentWeight=value.goalWeight;}
 else{
  value.oldPhase=value.phase;value.oldCycle=value.cycle;
  if(!C1ATL14_AdvanceWeightInner(&value,dt,&value))return 0;
  *prune=!value.currentWeight&&!value.goalWeight;
 }
 return C1ClockWriteNode(changes,nodes,i,&value);
}
typedef struct {c1atl14Node_t*n;unsigned*first,*next;float dt;c1ClockChanges_t*changes;} c1afw14Context_t;
static int C1AFW14_Node(c1afw14Context_t*c,unsigned i,int prune){
 unsigned child;
 if(!C1AFW14_Project(c->changes,c->n,i,c->dt,&prune))return 0;
 for(child=c->first[i];child!=~0u;child=c->next[child])if(!C1AFW14_Node(c,child,prune))return 0;
 return 1;
}
#if defined(_MSC_VER)
__declspec(noinline)
#endif
static int C1AFW14_Unordered(const c1agt14Definition_t*d,c1atl14Node_t*n,unsigned count,float dt,c1ClockChanges_t *changes){
 c1afw14Context_t c;c1atl14Node_t*stage=NULL;unsigned*topology=NULL,*last,i;int ok=0;
 if(!C1AGT14_Valid(d,n,count)||!C1ATL14_Finite(dt)||dt<0||dt>60)return 0;
 topology=malloc(3*count*sizeof(*topology));if(!topology)goto done;
 if(!changes){stage=malloc(count*sizeof(*stage));if(!stage)goto done;memcpy(stage,n,count*sizeof(*stage));}
 memset(topology,0xff,3*count*sizeof(*topology));
 c.n=changes?n:stage;c.changes=changes;c.first=topology;c.next=topology+count;c.dt=dt;last=topology+count*2;
 for(i=1;i<count;i++){unsigned p=d[i].parent;if(last[p]==~0u)c.first[p]=i;else c.next[last[p]]=i;last[p]=i;}
 if(!C1AFW14_Node(&c,0,0))goto done;
 if(!changes)memcpy(n,stage,count*sizeof(*stage));ok=1;
done:free(stage);free(topology);return ok;
}
static int C1AFW14_Inner(const c1agt14Definition_t*d,c1atl14Node_t*n,unsigned count,float dt){
 return C1AFW14_Unordered(d,n,count,dt,NULL);
}
static int C1AFW14_Advance(const c1agt14Definition_t*d,c1atl14Node_t*n,unsigned count,float dt){
 int ok;
#if defined(_MSC_VER)&&defined(_M_IX86)
 unsigned char saved[108],discard[108];uint32_t mx,nearMx=0x1f80;const unsigned short cw=0x027f;
 __asm fnsave saved
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearMx
 ok=C1AFW14_Inner(d,n,count,dt);
 __asm fnsave discard
 __asm ldmxcsr mx
 __asm frstor saved
#else
 ok=C1AFW14_Inner(d,n,count,dt);
#endif
 return ok;
}
/* Siblings share no mutable state in the native weight pass. The prune
 * bit is the only parent result used by a child. */
static int C1AFW601_ProjectInner(const c1agt14Definition_t*d,c1atl14Node_t*n,unsigned count,float dt,c1ClockChanges_t *changes){
 unsigned char prune[C1_CLOCK_MAX_NODES];unsigned i;
 if(!count||count>C1_CLOCK_MAX_NODES||!C1AGT14_Valid(d,n,count)||!C1ATL14_Finite(dt)||dt<0||dt>60)return 0;
 for(i=1;i<count;i++)if(d[i].parent>=i)return C1AFW14_Unordered(d,n,count,dt,changes);
 for(i=0;i<count;i++){
  int inactive=i&&prune[d[i].parent];
  if(!C1AFW14_Project(changes,n,i,dt,&inactive))return 0;
  prune[i]=(unsigned char)inactive;
 }
 return 1;
}
static int C1AFW601_Project(const c1agt14Definition_t*d,c1atl14Node_t*n,unsigned count,float dt,c1ClockChanges_t *changes){
 int ok;
#if defined(_MSC_VER)&&defined(_M_IX86)
 unsigned char saved[108],discard[108];uint32_t mx,nearMx=0x1f80;const unsigned short cw=0x027f;
 __asm fnsave saved
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearMx
 ok=C1AFW601_ProjectInner(d,n,count,dt,changes);
 __asm fnsave discard
 __asm ldmxcsr mx
 __asm frstor saved
#else
 ok=C1AFW601_ProjectInner(d,n,count,dt,changes);
#endif
 return ok;
}
static int C1AFW601_Private(const c1agt14Definition_t*d,c1atl14Node_t*n,unsigned count,float dt){
 return C1AFW601_Project(d,n,count,dt,NULL);
}
#endif
