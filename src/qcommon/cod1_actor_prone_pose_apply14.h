#ifndef COD1_ACTOR_PRONE_POSE_APPLY14_H
#define COD1_ACTOR_PRONE_POSE_APPLY14_H
#include "cod1_actor_source_pose14.h"
#include "cod1_actor_dobj_pose14.h"
/* The original controller claims tag_origin before ordinary bone sampling.
 * This root has no parent/attachment/duplicate. Its owned numeric projection
 * replaces that local channel before world composition. weight1 here selects
 * an explicit local channel in C1AD14; native controller's unused word is0. */
static int C1APP14_Root(const c1ad14Resource_t*r,const float v[6],c1ab14Accumulator_t *out){
 c1ab14Accumulator_t root;
 if(!r||!r->assembly||!C1ASP14_ControllerValid(v))return 0;
 if(!C1ASP14_Bits(v[0]))return 1;
 if(C1AT14_Find(r->assembly,"tag_origin")!=0||r->assembly->topology.bones[0].parentBone!=-1||
    r->assembly->topology.bones[0].duplicateBone>=0)return 0;
 if(out){
  memset(&root,0,sizeof(root));memcpy(root.q,v+1,16);root.weight=1;root.t[2]=v[5];*out=root;
 }
 return 1;
}
static int C1APP14_Apply(const c1ad14Resource_t*r,const float v[6],c1ab14Accumulator_t*a,unsigned count){
 return r && r->assembly && a && count==r->assembly->topology.boneCount && C1APP14_Root(r,v,a);
}
#endif
