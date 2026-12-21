#ifndef BG_COD1_ACTOR_COVER14_H
#define BG_COD1_ACTOR_COVER14_H
#include <float.h>
#include "bg_cod1_path_search.h"
#include "bg_cod1_node_reachable.h"
/* The XY tree returns at most 256 records. Native 51B70 retains the
 * best ten in reverse order. A later think can pop the next one without
 * another query. Slots are physical and only meaningful on one graph. */
enum { C1AC14_HITS=256, C1AC14_MAX=10 };
typedef struct {
 unsigned index,kind;
 float position[3],yaw;
} C1AC14Node;
typedef struct {
 float origin[3],last[3],plane[4][3];
 unsigned lastSlot,planes; /* lastSlot is physical+1, zero means none */
 unsigned retrySlot; /* current physical + 1, only for the 58E10 retry */
} C1AC14Score;
typedef struct { C1AC14Node node; int available,penalty; } C1AC14Hit;
typedef struct { C1AC14Node nodes[C1AC14_MAX]; unsigned count; } C1AC14List;
static int C1AC14Position(const float*v){
 return v&&isfinite(v[0])&&isfinite(v[1])&&isfinite(v[2])&&
    fabsf(v[0])<=1000000&&fabsf(v[1])<=1000000&&fabsf(v[2])<=1000000;
}
static int C1AC14Valid(const C1AC14Node*n){
 return n&&n->index<2048&&n->kind>=2&&n->kind<=12&&C1AC14Position(n->position)&&
    isfinite(n->yaw)&&fabsf(n->yaw)<=1000000;
}
static double C1AC14Squared(const float*a,const float*b){
 double x=(double)a[0]-b[0],y=(double)a[1]-b[1],z=(double)a[2]-b[2];
 return (z*z+y*y)+x*x;
}
/* 58190 retains the weighted distance, prior node and suppression
 * contributions at double precision until the sort key is stored. */
static float C1AC14Weight(const C1AC14Score*s,const C1AC14Hit*h){
 static const float weights[10]={1,1,1,.4f,.4f,.5f,.5f,4,3,2};
 const float*p=h->node.position;
 double w,delta;
 unsigned j;
 if(h->node.kind==12)return FLT_MAX;
 w=weights[h->node.kind-2];
 if(s->lastSlot==h->node.index+1)w*=.3f;
 for(j=0;j<s->planes;j++){
  const float*f=s->plane[j];
  if((double)f[1]*p[1]+(double)f[0]*p[0]>f[2])w*=9;
 }
 delta=h->penalty?262144:0;
 if(s->lastSlot)delta-=2*C1AC14Squared(p,s->last);
 return (float)((C1AC14Squared(p,s->origin)+delta)*w);
}
/* 5A4D0. Reacquire nodes never enter the directional cover table.
 * Each delta is stored in single precision before the squared sum. */
static int C1AC14ReacquireNode(const C1AC14Node*n){
 return n&&n->kind==13&&n->index<2048&&C1AC14Position(n->position)&&
    isfinite(n->yaw)&&fabsf(n->yaw)<=1000000;
}
static float C1AC14ReacquireWeight(const float*a,const float*b){
 float x=(float)((double)a[0]-b[0]),y=(float)((double)a[1]-b[1]),z=(float)((double)a[2]-b[2]);
 return (float)(((double)z*z+(double)y*y)+(double)x*x);
}
static int C1AC14RankNodes(const C1AC14Score*s,const C1AC14Hit*h,unsigned count,
 int reacquire,C1AC14List*out){
 C1AC14List result={0};
 C1NQCandidate order[C1AC14_HITS];
 unsigned i,n=count;
 unsigned char used[2048]={0};
 if((unsigned)reacquire>1||!s||!out||(!h&&n)||count>C1AC14_HITS||!C1AC14Position(s->origin)||
    s->retrySlot>2048||(reacquire&&s->retrySlot)||
    s->lastSlot>2048||(s->lastSlot&&!C1AC14Position(s->last))||s->planes>4)return 0;
 for(i=0;i<s->planes;i++)if(!C1AC14Position(s->plane[i]))return 0;
 for(i=0;i<count;i++){
  const C1AC14Hit*x=h+i;
  if(!(reacquire?C1AC14ReacquireNode(&x->node):C1AC14Valid(&x->node))||
     used[x->node.index]++||(unsigned)x->available>1||
     (unsigned)x->penalty>1)return 0;
  order[i].node=i;
 }
 for(i=0;i<n;){
  const C1AC14Hit*x=h+order[i].node;
  /* 58E10 supplies the 51D90 filter to 51B70. Exclude the current
   * claim and the open sphere of radius 16 before selecting the ten
   * best candidates. Ordinary entry can still choose its own cover. */
  if(!x->available||(s->retrySlot&&(s->retrySlot==x->node.index+1||
     C1AC14Squared(s->origin,x->node.position)<256.0))){
   order[i].node=order[--n].node;
   continue;
  }
  order[i].distanceSquared=reacquire?C1AC14ReacquireWeight(s->origin,x->node.position):C1AC14Weight(s,x);
  if(!isfinite(order[i].distanceSquared))return 0;
  ++i;
 }
 C1NRSort(order,n,NULL);
 result.count=n>C1AC14_MAX?C1AC14_MAX:n;
 for(i=0;i<result.count;i++)result.nodes[result.count-1-i]=h[order[i].node].node;
 *out=result;
 return 1;
}
static int C1AC14Rank(const C1AC14Score*s,const C1AC14Hit*h,unsigned count,C1AC14List*out){
 return C1AC14RankNodes(s,h,count,0,out);
}
/* 57F40. Type-specific minimum distance and inclusive, wrapping arc.
 * Return -1 on invalid input, 0 on rejection, or a one-based entry in
 * the game's global script roots. Type 12 has no directional source. */
static int C1AC14Arc(const C1AC14Node*n,const float*enemy){
 static const struct {int root;float low,high;} arcs[10]={
  {9,315,45},{5,315,45},{7,330,30},{8,315,30},{6,330,45},
  {11,315,30},{10,330,45},{4,315,45},{2,315,45},{3,330,30}};
 float x,y,z,yaw,rel;
 unsigned i;
 if(!C1AC14Valid(n)||!C1AC14Position(enemy))return -1;
 if(n->kind==12)return 0;
 x=(float)((double)enemy[0]-n->position[0]);y=(float)((double)enemy[1]-n->position[1]);
 z=(float)((double)enemy[2]-n->position[2]);
 if(((double)z*z+(double)y*y)+(double)x*x<(n->kind==4?640000:81225))return 0;
 yaw=(float)(atan2((double)y,(double)x)*57.29577791868205);
 rel=(float)(((unsigned)(int)(((double)yaw-n->yaw)*182.0444488525390625)&65535u)*.0054931640625);
 i=n->kind-2;
 return rel>=arcs[i].low||rel<=arcs[i].high?arcs[i].root:0;
}
/* Physical slots use index+1. Serial identifies a Sentient on this
 * publication and remains private to the GAME thread. */
int G_Cod1CoverSearch(uint64_t,int,int,uint64_t,const float*,float,const C1AC14Score*,C1AC14List*);
int G_Cod1ReacquireSearch(uint64_t,int,int,uint64_t,const float*,float,const float*,C1AC14List*);
int G_Cod1CoverAvailable(uint64_t,int,int,uint64_t,const C1AC14Node*,int*);
int G_Cod1CoverUnderFire(uint64_t,int,uint64_t,unsigned);
int G_Cod1CoverInvalid(uint64_t,int,int,uint64_t,const C1AC14Node*);
int G_Cod1CoverChange(uint64_t,int,int,uint64_t,unsigned,const C1AC14Node*);
C1AC14Node G_Cod1CoverOwned(uint64_t,int,int,uint64_t,unsigned);
#endif
