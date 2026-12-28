#ifndef BG_COD1_PATH_SEARCH_H
#define BG_COD1_PATH_SEARCH_H
#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
/* GAME 636E0, ordinary graph search. Physical node order, active link order,
 * team blocking bytes and distances are inputs, never reconstructed here.
 * Separate scratch owns the native temporary node fields 5c..70. The caller
 * must certify graph/actor lifetime before and after using this DATA result.
 * -1 is NULL, -2 is the native stack sentinel. This does not build a path,
 * choose a nearest node, notify GSC or authorize collision-free movement. */
typedef struct { unsigned first,active; float origin[3]; } C1PSNode;
typedef struct { unsigned target; unsigned char blocked[4]; float distance; } C1PSLink;
typedef struct { int seen,next,previous,parent; float cost,heuristic; } C1PSScratch;
typedef struct { int found; unsigned expanded,relaxed,reopened; } C1PSResult;
static int C1PSOverlap(const void*a,size_t an,const void*b,size_t bn){
 uintptr_t x=(uintptr_t)a,y=(uintptr_t)b;return x<=y?y-x<an:x-y<bn;
}
static int C1PSPlanesValid(const float (*normals)[2],const float*limits,unsigned count){
 for(unsigned i=0;i<count;i++){
  if(!isfinite(normals[i][0])||fabsf(normals[i][0])>1000000||
     !isfinite(normals[i][1])||fabsf(normals[i][1])>1000000||
     !isfinite(limits[i])||fabsf(limits[i])>1000000)return 0;
 }
 return 1;
}
static int C1PSOutsidePlanes(const float (*normals)[2],const float*limits,unsigned count,const float*xy){
 for(unsigned i=0;i<count;i++){
  if((double)normals[i][1]*xy[1]+(double)normals[i][0]*xy[0]>limits[i])return 1;
 }
 return 0;
}
/* 64F00 uses the same ordered frontier, but visits by cost alone and
 * stops on the first visible node. Build the mask from the pinned graph
 * outside this numeric operation. A missing result is represented by -1. */
typedef struct { unsigned char visible[2048]; int selected; } C1PSInterest;
/* 607F0 and 60920 build a five-float request. In both paths the
 * squared radius is reused as the height reference and the XY bound.
 * Only the link targets see these limits. Test the start directly. */
typedef struct {float distanceSquared,x,y,radiusSquared,heightSquared;} C1PSRegion;
static int C1PSRegionGoal(const C1PSRegion*r,const float*goal,const float*point){
 float x=(float)((double)goal[0]-point[0]),y=(float)((double)goal[1]-point[1]);
 float z=(float)((double)goal[2]-point[2]);
 return ((double)z*z+(double)y*y)+(double)x*x<r->distanceSquared;
}
static int C1PSRegionOutside(const C1PSRegion*r,const float*point,unsigned planes){
 double x=(double)point[0]-r->x,y=(double)point[1]-r->y,z=(double)point[2]-r->radiusSquared;
 if(!planes){x=(float)x;y=(float)y;z=(float)z;}
 return z*z>r->heightSquared||y*y+x*x>r->radiusSquared;
}
/* 0x49742400 is the inclusive binary32 bound 1000000. A sign-cleared
 * word below it excludes every infinity and NaN. For distances retain
 * the sign bit so even -0 and negative subnormals take the original
 * floating-point path under the caller's current denormal mode. */
static int C1PSOrdinary(const float*p,uint32_t mask){
 uint32_t bits;memcpy(&bits,p,4);
 return (bits&mask)<=0x49742400u;
}
static int C1PSRunQuery(const C1PSNode*nodes,unsigned count,const C1PSLink*links,
 unsigned linkCount,unsigned start,unsigned goal,unsigned team,const float target[3],
 const float (*normals)[2],const float*limits,unsigned planeCount,
 C1PSScratch*out,C1PSResult*result,C1PSInterest*interest,const C1PSRegion*region,int*selected){
 C1PSScratch*s;C1PSResult r={0};int head,current,at,before,after;unsigned i,j;
 size_t ns=(size_t)count*sizeof(*nodes),ls=(size_t)linkCount*sizeof(*links),os=(size_t)count*sizeof(*out);
 if(!nodes||!count||count>2048||(linkCount&&!links)||!out||!result||!target||
    start>=count||goal>=count||team>3||linkCount>count*32767u||
    planeCount>4||(planeCount&&(!normals||!limits||!C1PSPlanesValid(normals,limits,planeCount))))return 0;
 if(C1PSOverlap(out,os,nodes,ns)||(linkCount&&C1PSOverlap(out,os,links,ls))||
    C1PSOverlap(out,os,target,12)||C1PSOverlap(out,os,result,sizeof(*result))||
    C1PSOverlap(result,sizeof(*result),nodes,ns)||
    (linkCount&&C1PSOverlap(result,sizeof(*result),links,ls))||C1PSOverlap(result,sizeof(*result),target,12)||
    (planeCount&&(C1PSOverlap(out,os,normals,planeCount*8)||C1PSOverlap(out,os,limits,planeCount*4)||
      C1PSOverlap(result,sizeof(*result),normals,planeCount*8)||C1PSOverlap(result,sizeof(*result),limits,planeCount*4))))
  return 0;
 if(region&&(!selected||interest||!isfinite(region->distanceSquared)||region->distanceSquared<0||
    !isfinite(region->x)||!isfinite(region->y)||!isfinite(region->radiusSquared)||region->radiusSquared<0||
    !isfinite(region->heightSquared)||region->heightSquared<0||
    C1PSOverlap(region,sizeof(*region),out,os)||C1PSOverlap(region,sizeof(*region),result,sizeof(*result))||
    C1PSOverlap(selected,sizeof(*selected),out,os)||C1PSOverlap(selected,sizeof(*selected),result,sizeof(*result))||
    C1PSOverlap(selected,sizeof(*selected),region,sizeof(*region))||
    C1PSOverlap(selected,sizeof(*selected),nodes,ns)||C1PSOverlap(selected,sizeof(*selected),target,12)||
    (linkCount&&C1PSOverlap(selected,sizeof(*selected),links,ls))||
    (planeCount&&(C1PSOverlap(selected,sizeof(*selected),normals,planeCount*8)||
     C1PSOverlap(selected,sizeof(*selected),limits,planeCount*4)))))return 0;
 if(interest&&(planeCount||C1PSOverlap(interest,sizeof(*interest),out,os)||
    C1PSOverlap(interest,sizeof(*interest),nodes,ns)||C1PSOverlap(interest,sizeof(*interest),target,12)||
    (linkCount&&C1PSOverlap(interest,sizeof(*interest),links,ls))||
    C1PSOverlap(interest,sizeof(*interest),result,sizeof(*result))))return 0;
 for(i=0;i<3;i++)if(!isfinite(target[i])||fabsf(target[i])>1000000)return 0;
 for(i=0;i<count;i++){
  if(interest&&interest->visible[i]>1)return 0;
  if(nodes[i].first>linkCount||nodes[i].active>32767||nodes[i].active>linkCount-nodes[i].first)return 0;
  for(j=0;j<3;j++)if(!C1PSOrdinary(nodes[i].origin+j,0x7fffffffu)&&
      (!isfinite(nodes[i].origin[j])||fabsf(nodes[i].origin[j])>1000000))return 0;
  for(j=0;j<nodes[i].active;j++){const C1PSLink*l=links+nodes[i].first+j;
   if(l->target>=count||(!C1PSOrdinary(&l->distance,0xffffffffu)&&
      (!isfinite(l->distance)||l->distance<0||l->distance>1000000)))return 0;
  }
 }
 /* All failure paths precede this point; out is certified disjoint. */
 s=out;memset(s,0,os);
 for(i=0;i<count;i++)s[i].next=s[i].previous=s[i].parent=-1;
 s[start].seen=1;s[start].previous=s[start].parent=-2;head=(int)start;
 while(head>=0){
  current=head;
  if(region?C1PSRegionGoal(region,target,nodes[current].origin):
     ((unsigned)current==goal||(interest&&interest->visible[current]))){r.found=1;break;}
  head=s[current].next;if(head>=0)s[head].previous=-2;r.expanded++;
  for(j=0;j<nodes[current].active;j++){
   const C1PSLink*l=links+nodes[current].first+j;double cost;float priority;
   if(l->blocked[team]||(region&&C1PSRegionOutside(region,nodes[l->target].origin,planeCount))||
      C1PSOutsidePlanes(normals,limits,planeCount,nodes[l->target].origin))continue;
   at=(int)l->target;cost=(double)l->distance+s[current].cost;
   if(region)cost=(float)cost;
   if(s[at].seen){
    if(!(cost<s[at].cost))continue;
    before=s[at].previous;after=s[at].next;
    if(before!=-1){if(before==-2)head=after;else s[before].next=after;if(after>=0)s[after].previous=before;}
    else r.reopened++;
   }else if(interest)s[at].seen=1;
   else{
    double dx=(double)nodes[at].origin[0]-target[0],dy=(double)nodes[at].origin[1]-target[1];
    if(region){dx=(float)dx;dy=(float)dy;}
    s[at].seen=1;s[at].heuristic=(float)sqrt(dy*dy+dx*dx);
   }
   s[at].cost=(float)cost;s[at].parent=current;priority=(float)(cost+s[at].heuristic);
   before=-2;after=head;
   while(after>=0&&(double)s[after].heuristic+s[after].cost<priority){before=after;after=s[after].next;}
   s[at].previous=before;s[at].next=after;if(before==-2)head=at;else s[before].next=at;
   if(after>=0)s[after].previous=at;r.relaxed++;
  }
  s[current].previous=-1;
 }
 if(interest)interest->selected=r.found?head:-1;
 if(region)*selected=r.found?head:-1;
 *result=r;return 1;
}
static int C1PSRun(const C1PSNode*nodes,unsigned count,const C1PSLink*links,
 unsigned linkCount,unsigned start,unsigned goal,unsigned team,const float target[3],
 const float (*normals)[2],const float*limits,unsigned planeCount,
 C1PSScratch*out,C1PSResult*result,C1PSInterest*interest){
 return C1PSRunQuery(nodes,count,links,linkCount,start,goal,team,target,normals,limits,planeCount,
    out,result,interest,NULL,NULL);
}
/* 638D0 adds ordered Actor planes after the team link check, before relaxation. */
static int C1PSSearchWithPlanes(const C1PSNode*nodes,unsigned count,const C1PSLink*links,
 unsigned linkCount,unsigned start,unsigned goal,unsigned team,const float target[3],
 const float (*normals)[2],const float*limits,unsigned planeCount,
 C1PSScratch*out,C1PSResult*result){
 return C1PSRun(nodes,count,links,linkCount,start,goal,team,target,normals,limits,planeCount,out,result,NULL);
}
static int C1PSSearch(const C1PSNode*nodes,unsigned count,const C1PSLink*links,
 unsigned linkCount,unsigned start,unsigned goal,unsigned team,const float target[3],
 C1PSScratch*out,C1PSResult*result){
 return C1PSSearchWithPlanes(nodes,count,links,linkCount,start,goal,team,target,NULL,NULL,0,out,result);
}
#endif
