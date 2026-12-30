#ifndef BG_COD1_ACTOR_REACQUIRE_H
#define BG_COD1_ACTOR_REACQUIRE_H
#include "bg_cod1_path_follow.h"
/* 5A670. The two offsets share the original eye and origin. Each
 * candidate uses a fresh visibility and movement query. */
typedef struct {
 float origin[3],enemy[3],eye[3],target[3],goal[3];
 float radiusSquared,fogSquared,maxSquared;
} C1RAView;
typedef struct {
 int (*sight)(void*,const float*,const float*,int*);
 int (*reach)(void*,const float*,const float*,C1PRResult*);
 int (*route)(void*,const float*,int*);
 void*ctx;
} C1RAServices;
static int C1RADirection(const float*origin,const float*enemy,float dir[2]){
 double d;
 if(!C1MMP14_Vec(origin)||!C1MMP14_Vec(enemy))return -1;
 dir[0]=(float)((double)enemy[0]-origin[0]);dir[1]=(float)((double)enemy[1]-origin[1]);
 d=(double)dir[0]*dir[0]+(double)dir[1]*dir[1];
 if(!isfinite((float)d))return -1;
 if(d<1.0)return 0;
 C1PFNormalize2(dir);
 return 1;
}
/* 69E90 performs both comparisons on the unrounded squared distance.
 * With no maximum distance, that entire range test is skipped. */
static int C1RAInSight(const C1RAView*v,const float*eye){
 double x=(double)v->target[0]-eye[0],y=(double)v->target[1]-eye[1],z=(double)v->target[2]-eye[2];
 double d=(z*z+y*y)+x*x;
 return v->maxSquared==0||(d<=v->maxSquared&&d<=v->fogSquared);
}
static int C1RAPlan(const C1RAView*v,const float*dir,int action,unsigned draw,
 const C1RAServices*s,int*next){
 int k;
 if(!v||!dir||!s||!s->sight||!s->reach||!s->route||!next||action<202||action>204||
    !C1MMP14_Vec(v->origin)||!C1MMP14_Vec(v->eye)||!C1MMP14_Vec(v->target)||
    !C1MMP14_Vec(v->goal)||!isfinite(dir[0])||!isfinite(dir[1])||
    !isfinite(v->radiusSquared)||v->radiusSquared<0||
    !isfinite(v->maxSquared)||v->maxSquared<0||
    !isfinite(v->fogSquared)||v->fogSquared<0)return 0;
 for(k=0;k<2;k++){
  C1PRResult reached={0};
  const float distance=(float)((action-201)*32)*((k^(draw&1))?1.f:-1.f);
  const float dx=(float)((double)dir[1]*distance),dy=(float)((double)-dir[0]*distance);
  float eye[3]={(float)((double)v->eye[0]+dx),(float)((double)v->eye[1]+dy),v->eye[2]};
  float step[3]={(float)((double)v->origin[0]+dx),(float)((double)v->origin[1]+dy),v->origin[2]};
  int visible=-1,built=-1;
  if(!C1MMP14_Vec(eye)||!C1MMP14_Vec(step))return 0;
  if(!C1RAInSight(v,eye))continue;
  if(!s->sight(s->ctx,eye,v->target,&visible)||(unsigned)visible>1u)return 0;
  if(!visible)continue;
  if(!s->reach(s->ctx,v->origin,step,&reached)||(unsigned)reached.reachable>1u)return 0;
  if(!reached.reachable)continue;
  if(!C1MMP14_Vec(reached.end))return 0;
  if(!C1MMP14_RangeInner(v->goal,v->radiusSquared,reached.end))continue;
  if(!s->route(s->ctx,reached.end,&built)||(unsigned)built>1u)return 0;
  if(built){*next=211;return 1;}
 }
 *next=action+1;return 1;
}
#endif
