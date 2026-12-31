/* One ledger per published graph. A slot identifies a physical node,
 * not a GSC goal. A lease serial cannot be reused in the same epoch. */
#include "bg_cod1_actor_cover14.h"
typedef struct {
 uint64_t owner;
 int globalUntil,rejected[3],penaltyUntil[3];
 unsigned short overlaps;
 unsigned char team,valid;
} Cod1CoverEntry;
static struct {
 uint64_t epoch,receipt;
 Cod1CoverEntry rows[2048];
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
static Cod1CoverEntry Cod1CoverRead(uint64_t receipt,unsigned index,const unsigned char*r){
 Cod1CoverEntry row={0};
 if(cod1Cover.epoch==cod1NodeEpoch&&cod1Cover.receipt==receipt&&cod1Cover.rows[index].valid)
  return cod1Cover.rows[index];
 /* The publication has no live Sentient pointers. */
 if(!C1NQU32(r)){
  row.globalUntil=(int32_t)C1NQU32(r+4);
  row.rejected[1]=(int32_t)C1NQU32(r+8);row.rejected[2]=(int32_t)C1NQU32(r+12);
  row.penaltyUntil[1]=(int32_t)C1NQU32(r+0x14);row.penaltyUntil[2]=(int32_t)C1NQU32(r+0x18);
  row.overlaps=C1NQU16(r+0x22);row.valid=1;
 }
 return row;
}
static int Cod1CoverOpen(const Cod1CoverEntry*row,int team,int now,uint64_t serial){
 return row->valid&&serial&&(row->owner==serial||
    (now>row->globalUntil&&now>row->rejected[team]));
}
static int Cod1CoverFree(uint64_t receipt,unsigned index,const unsigned char*r,int team,int now,uint64_t serial){
 Cod1CoverEntry row=Cod1CoverRead(receipt,index,r);
 return Cod1CoverOpen(&row,team,now,serial);
}
/* At most the old and new nodes and their two overlaps can change.
 * Check both ends of a switch before publishing any counter or timer. */
typedef struct {
 const C1DPGraphCandidate*g;
 uint64_t receipt;
 unsigned count,indices[6];
 Cod1CoverEntry rows[6];
} Cod1CoverChange;
static Cod1CoverEntry*Cod1CoverEdit(Cod1CoverChange*c,unsigned index){
 unsigned i;
 if(index>=c->g->count)return NULL;
 for(i=0;i<c->count;i++)if(c->indices[i]==index)return c->rows+i;
 if(i>=6)return NULL;
 c->rows[i]=Cod1CoverRead(c->receipt,index,c->g->records+116*index);
 if(!c->rows[i].valid)return NULL;
 c->indices[i]=index;++c->count;return c->rows+i;
}
static int Cod1CoverCommit(const Cod1CoverChange*c,int team,int now){
 unsigned i;
 if(!Cod1CoverGraph(c->receipt,team,now)||c->g!=cod1GraphStaged)return 0;
 if(cod1Cover.receipt!=c->receipt||cod1Cover.epoch!=cod1NodeEpoch){
  memset(&cod1Cover,0,sizeof(cod1Cover));
  cod1Cover.receipt=c->receipt;cod1Cover.epoch=cod1NodeEpoch;
 }
 for(i=0;i<c->count;i++)cod1Cover.rows[c->indices[i]]=c->rows[i];
 return 1;
}
static int Cod1CoverPhysical(const C1DPGraphCandidate*g,const C1AC14Node*n){
 C1AC14Node current;
 if(!n||(!C1AC14Valid(n)&&!C1AC14ReacquireNode(n))||n->index>=g->count)return 0;
 Cod1CoverRow(g->records+116*n->index,n->index,&current);
 return !memcmp(n,&current,sizeof(current));
}
static void Cod1CoverForget(Cod1CoverEntry*row,int team){
 if(row->team==team){row->owner=0;row->team=0;}
}
/* 71EE0, 720B0 and 72110. An overlap is released only by the last
 * occupant. Both exits share the original owner's five-second grace. */
static int Cod1CoverAdjacent(Cod1CoverChange*c,unsigned index,int action,int team){
 const unsigned char*r=c->g->records+116*index;
 const Cod1CoverEntry*base=Cod1CoverEdit(c,index);
 unsigned i;
 if(!base)return 0;
 for(i=0;i<2;i++){
  int j=(int16_t)C1NQU16(r+0x4c+2*i);
  Cod1CoverEntry*row;
  if(j<0)break;
  if((unsigned)j==index||!(row=Cod1CoverEdit(c,(unsigned)j)))return 0;
  if(action>0){
   if(row->overlaps==UINT16_MAX||(row->owner&&row->globalUntil==INT_MAX))return 0;
   ++row->overlaps;row->owner=0;row->team=0;row->globalUntil=INT_MAX;
  }else if(action<0){
   if(!row->overlaps||row->globalUntil!=INT_MAX||row->owner)return 0;
   if(!--row->overlaps){
    row->owner=base->owner;row->team=base->team;row->globalUntil=base->globalUntil;
   }
  }else if(!row->overlaps&&row->globalUntil<INT_MAX){
   Cod1CoverForget(row,team);row->globalUntil=0;
  }
 }
 return 1;
}
/* 53270, 72060 and 71F60. Relinquish any previous player claim without
 * the Actor's grace period. Stage the outgoing Actor's release and the
 * player acquisition together, including neighbors shared by both nodes. */
int G_Cod1CoverGive(uint64_t receipt,int team,int now,uint64_t serial,unsigned slot,
 uint64_t player,unsigned previous,int reject){
 Cod1CoverChange c={0};
 Cod1CoverEntry*row;
 if(!serial||!player||serial==player||!slot||slot==previous||now>INT_MAX-5000||
    !Cod1CoverGraph(receipt,team,now))return 0;
 c.g=cod1GraphStaged;c.receipt=receipt;
 if(previous){
  row=Cod1CoverEdit(&c,previous-1);
  if(!row||row->overlaps||row->owner!=player||row->team!=team||row->globalUntil!=INT_MAX)return 0;
  row->owner=0;row->team=0;row->globalUntil=0;
  if(!Cod1CoverAdjacent(&c,previous-1,-1,team))return 0;
 }
 row=Cod1CoverEdit(&c,slot-1);
 if(!row||row->overlaps||row->owner!=serial||row->team!=team||row->globalUntil!=INT_MAX)return 0;
 row->globalUntil=now+5000;
 if(!Cod1CoverAdjacent(&c,slot-1,-1,team))return 0;
 if(reject)row->rejected[team]=now+5000;
 row->owner=player;row->team=(unsigned char)team;row->globalUntil=INT_MAX;
 if(!Cod1CoverAdjacent(&c,slot-1,1,team))return 0;
 return Cod1CoverCommit(&c,team,now);
}
/* A script can make an actor neutral before its pending animation
 * suspends cover. Only the exact existing occupant may read or release
 * that claim. Keep the original team for the adjacent grace intervals.
 * Team 3 never indexes the two combat teams' timers. */
static int Cod1CoverClaimTeam(uint64_t receipt,int team,uint64_t serial,unsigned slot){
 const Cod1CoverEntry*row;
 if(team!=3)return team;
 if(!serial||!slot||slot>2048||!receipt||cod1Cover.receipt!=receipt||
    cod1Cover.epoch!=cod1NodeEpoch)return 0;
 row=cod1Cover.rows+slot-1;
 return row->valid&&row->owner==serial&&!row->overlaps&&row->globalUntil==INT_MAX&&
    (row->team==1||row->team==2)?row->team:0;
}
int G_Cod1CoverChange(uint64_t receipt,int team,int now,uint64_t serial,unsigned previous,
 const C1AC14Node*n){
 Cod1CoverChange c={0};
 Cod1CoverEntry*row;
 if(!n)team=Cod1CoverClaimTeam(receipt,team,serial,previous);
 if(!serial||now>INT_MAX-5000||!Cod1CoverGraph(receipt,team,now))return 0;
 c.g=cod1GraphStaged;c.receipt=receipt;
 if(n&&!Cod1CoverPhysical(c.g,n))return 0;
 if(previous){
  row=Cod1CoverEdit(&c,previous-1);
  if(!row||row->overlaps||row->owner!=serial||row->globalUntil!=INT_MAX)return 0;
  if(n&&n->index==previous-1)return 1;
  row->globalUntil=now+5000;
  if(!Cod1CoverAdjacent(&c,previous-1,-1,team))return 0;
 }
 if(n){
  row=Cod1CoverEdit(&c,n->index);
  if(!row||row->overlaps||!Cod1CoverOpen(row,team,now,serial))return 0;
  row->owner=serial;row->team=(unsigned char)team;row->globalUntil=INT_MAX;
  if(!Cod1CoverAdjacent(&c,n->index,1,team))return 0;
 }
 return Cod1CoverCommit(&c,team,now);
}
C1AC14Node G_Cod1CoverOwned(uint64_t receipt,int team,int now,uint64_t serial,unsigned slot){
 C1AC14Node n={0};
 team=Cod1CoverClaimTeam(receipt,team,serial,slot);
 if(serial&&slot&&Cod1CoverGraph(receipt,team,now)&&slot<=cod1GraphStaged->count){
  const unsigned char*r=cod1GraphStaged->records+116*(slot-1);
  Cod1CoverEntry row=Cod1CoverRead(receipt,slot-1,r);
  if(row.owner==serial&&row.globalUntil==INT_MAX&&!row.overlaps)Cod1CoverRow(r,slot-1,&n);
 }
 return n;
}
/* GAME 591F0 marks an occupied Axis position after an opposing or WORLD hit.
 * The score loses the bonus only until the deadline. The claim and both
 * availability clocks have separate lifetimes. */
int G_Cod1CoverUnderFire(uint64_t receipt,int now,uint64_t serial,unsigned slot){
 Cod1CoverChange c={0};
 Cod1CoverEntry*row;
 if(!serial||!slot||now>INT_MAX-5000||!Cod1CoverGraph(receipt,1,now))return 0;
 c.g=cod1GraphStaged;c.receipt=receipt;
 row=Cod1CoverEdit(&c,slot-1);
 if(!row||row->team!=1||row->owner!=serial||row->overlaps||row->globalUntil!=INT_MAX)return 0;
 row->penaltyUntil[1]=now+5000;
 return Cod1CoverCommit(&c,1,now);
}
static int Cod1SearchNodes(uint64_t receipt,int team,int now,uint64_t serial,const float*goal,float radius,
 const C1AC14Score*input,int reacquire,C1AC14List*out){
 C1AC14Hit hits[C1AC14_HITS];
 C1NQCandidate rows[C1AC14_HITS];
 C1AC14List result;
 C1AC14Score s;
 const C1DPGraphCandidate*g;
 unsigned i,count=0;
 if(!serial||!input||!out||!goal||!Cod1CoverGraph(receipt,team,now))return 0;
 g=cod1GraphStaged;s=*input;
 if(s.retrySlot){
  C1AC14Node held=G_Cod1CoverOwned(receipt,team,now,serial,s.retrySlot);
  if(reacquire||!C1AC14Valid(&held)||held.index+1!=s.retrySlot)return 0;
 }
 if(s.lastSlot){
  if(s.lastSlot>g->count)return 0;
  memcpy(s.last,g->records+116*(s.lastSlot-1)+0x38,12);
 }
 if(!C1NQQuery(g->records,g->count*116u,g->tree,goal,radius,80.0f,reacquire?0x2000u:0x1ffcu,rows,C1AC14_HITS,&count))return 0;
 for(i=0;i<count;i++){
  const unsigned index=rows[i].node;
  const unsigned char*p=g->records+116*index;
  Cod1CoverRow(p,index,&hits[i].node);
  {
   Cod1CoverEntry entry=Cod1CoverRead(receipt,index,p);
   hits[i].available=Cod1CoverOpen(&entry,team,now,serial);
   hits[i].penalty=entry.penaltyUntil[team]>now;
  }
 }
 if(!C1AC14RankNodes(&s,hits,count,reacquire,&result)||!Cod1CoverGraph(receipt,team,now)||g!=cod1GraphStaged)return 0;
 *out=result;
 return 1;
}
int G_Cod1CoverSearch(uint64_t receipt,int team,int now,uint64_t serial,const float*goal,float radius,
 const C1AC14Score*input,C1AC14List*out){
 return Cod1SearchNodes(receipt,team,now,serial,goal,radius,input,0,out);
}
int G_Cod1ReacquireSearch(uint64_t receipt,int team,int now,uint64_t serial,const float*goal,float radius,
 const float*origin,C1AC14List*out){
 C1AC14Score input={0};
 if(!C1AC14Position(origin))return 0;
 memcpy(input.origin,origin,sizeof(input.origin));
 return Cod1SearchNodes(receipt,team,now,serial,goal,radius,&input,1,out);
}
int G_Cod1CoverAvailable(uint64_t receipt,int team,int now,uint64_t serial,const C1AC14Node*n,int*available){
 const unsigned char*r;
 if(!serial||!available||!Cod1CoverGraph(receipt,team,now)||!Cod1CoverPhysical(cod1GraphStaged,n))return 0;
 r=cod1GraphStaged->records+116*n->index;
 *available=Cod1CoverFree(receipt,n->index,r,team,now,serial);
 return 1;
}
/* 71EB0 and 72110. A delayed candidate may have become unavailable.
 * Reject only after the current claim was released by the caller. */
int G_Cod1CoverInvalid(uint64_t receipt,int team,int now,uint64_t serial,const C1AC14Node*n){
 Cod1CoverChange c={0};
 Cod1CoverEntry*row;
 if(!serial||!C1AC14Valid(n)||now>INT_MAX-5000||!Cod1CoverGraph(receipt,team,now)||
    !Cod1CoverPhysical(cod1GraphStaged,n))return 0;
 c.g=cod1GraphStaged;c.receipt=receipt;
 row=Cod1CoverEdit(&c,n->index);
 if(!row)return 0;
 if(!Cod1CoverOpen(row,team,now,serial))return 1;
 if(row->owner&&row->globalUntil==INT_MAX)return 0;
 Cod1CoverForget(row,team);row->rejected[team]=now+5000;
 if(!row->overlaps){
  row->globalUntil=0;
  if(!Cod1CoverAdjacent(&c,n->index,0,team))return 0;
 }
 return Cod1CoverCommit(&c,team,now);
}
