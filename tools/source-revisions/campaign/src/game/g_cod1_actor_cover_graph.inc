/* Cover timers are shared by all Actors of the same team. Graph rows
 * remain immutable. A different publication always starts a new ledger. */
#include "bg_cod1_actor_cover14.h"
static struct {
 uint64_t epoch,receipt;
 int until[2048][3];
} cod1Cover;
static int Cod1CoverGraph(uint64_t receipt,int team,int now){
 return receipt&&receipt==cod1GraphReceipt&&cod1NodeEpoch&&
   (team==1||team==2)&&now>0&&now==level.time&&!level.spawning&&!level.restarted&&
   Cod1PlacedGraphCurrent()==1&&cod1GraphStaged&&cod1GraphStaged->count<=2048;
}
static void Cod1CoverRow(const unsigned char*r,unsigned index,C1AC14Node*n){
 n->index=index;n->kind=C1NQU32(r+0x24);
 memcpy(n->position,r+0x38,12);n->yaw=C1NQFloat(r+0x44);
}
static int Cod1CoverFree(uint64_t receipt,unsigned index,const unsigned char*r,int team,int now){
 return !C1NQU32(r)&&now>(int32_t)C1NQU32(r+4)&&now>(int32_t)C1NQU32(r+4+4*team)&&
    (cod1Cover.epoch!=cod1NodeEpoch||cod1Cover.receipt!=receipt||now>cod1Cover.until[index][team]);
}
static int Cod1SearchNodes(uint64_t receipt,int team,int now,const float*goal,float radius,
 const C1AC14Score*input,int reacquire,C1AC14List*out){
 C1AC14Hit hits[C1AC14_HITS];
 C1NQCandidate rows[C1AC14_HITS];
 C1AC14List result;
 C1AC14Score s;
 const C1DPGraphCandidate*g;
 unsigned i,count=0;
 if(!input||!out||!goal||!Cod1CoverGraph(receipt,team,now))return 0;
 g=cod1GraphStaged;s=*input;
 if(s.lastSlot){
  if(s.lastSlot>g->count)return 0;
  memcpy(s.last,g->records+116*(s.lastSlot-1)+0x38,12);
 }
 if(!C1NQQuery(g->records,g->count*116u,g->tree,goal,radius,80.0f,reacquire?0x2000u:0x1ffcu,rows,C1AC14_HITS,&count))return 0;
 for(i=0;i<count;i++){
  const unsigned index=rows[i].node;
  const unsigned char*p=g->records+116*index;
  Cod1CoverRow(p,index,&hits[i].node);
  hits[i].available=Cod1CoverFree(receipt,index,p,team,now);
  hits[i].penalty=(int32_t)C1NQU32(p+0x10+4*team)>now;
 }
 if(!C1AC14RankNodes(&s,hits,count,reacquire,&result)||!Cod1CoverGraph(receipt,team,now)||g!=cod1GraphStaged)return 0;
 *out=result;
 return 1;
}
int G_Cod1CoverSearch(uint64_t receipt,int team,int now,const float*goal,float radius,
 const C1AC14Score*input,C1AC14List*out){
 return Cod1SearchNodes(receipt,team,now,goal,radius,input,0,out);
}
int G_Cod1ReacquireSearch(uint64_t receipt,int team,int now,const float*goal,float radius,
 const float*origin,C1AC14List*out){
 C1AC14Score input={0};
 if(!C1AC14Position(origin))return 0;
 memcpy(input.origin,origin,sizeof(input.origin));
 return Cod1SearchNodes(receipt,team,now,goal,radius,&input,1,out);
}
int G_Cod1ReacquireAvailable(uint64_t receipt,int team,int now,const C1AC14Node*n,int*available){
 const unsigned char*r;
 C1AC14Node current;
 if(!available||!C1AC14ReacquireNode(n)||!Cod1CoverGraph(receipt,team,now)||
    n->index>=cod1GraphStaged->count)return 0;
 r=cod1GraphStaged->records+116*n->index;
 Cod1CoverRow(r,n->index,&current);
 if(memcmp(n,&current,sizeof(current)))return 0;
 *available=Cod1CoverFree(receipt,n->index,r,team,now);
 return 1;
}
/* 71EB0 and 72110. Pending candidates can have become unavailable.
 * Only reject nodes with no current claim or overlapping reservation. */
int G_Cod1CoverInvalid(uint64_t receipt,int team,int now,const C1AC14Node*n){
 const unsigned char*r;
 C1AC14Node current;
 if(!C1AC14Valid(n)||!Cod1CoverGraph(receipt,team,now)||n->index>=cod1GraphStaged->count||
    now>INT_MAX-5000)return 0;
 r=cod1GraphStaged->records+116*n->index;
 Cod1CoverRow(r,n->index,&current);
 if(memcmp(n,&current,sizeof(current)))return 0;
 if(!Cod1CoverFree(receipt,n->index,r,team,now))return 1;
 if(C1NQU16(r+0x22)||(int16_t)C1NQU16(r+0x4c)>=0)return 0;
 if(cod1Cover.receipt!=receipt||cod1Cover.epoch!=cod1NodeEpoch){
  memset(&cod1Cover,0,sizeof(cod1Cover));cod1Cover.epoch=cod1NodeEpoch;cod1Cover.receipt=receipt;
 }
 cod1Cover.until[n->index][team]=now+5000;
 return 1;
}
