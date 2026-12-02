"""Extend the isolated dense reference to all composed generic tag providers."""
from pathlib import Path
from dobj_shadow import replace_once,install as install_face

def install(root):
    root=Path(root)
    install_face(root)
    host=root/'src/game/gsc_host'
    p=host/'g_cod1_actor_group_bones.inc'
    t=p.read_text()
    anchor="static int ActorGroupQueryBones("
    helper=r"""
static unsigned shadowGroupPlan;
static void DObjShadowGroup(const cod1ActorLease_t *lease,int now,const char *tag,unsigned provider,
        int ok,int ref,const c1aw14Pose_t *dense,const float matrix[16],const float world[16],unsigned total){
 c1DObjBones_t *cache=&cod1ActorServerBones[lease->actorIndex].bones;
 unsigned b,k,ready=0,badModel=0;
 int badWorld=-1;float maxWorld=0;
 if(ok&&ref){
  badWorld=memcmp(world,matrix,16*sizeof(float))!=0;
  for(k=0;k<16;k++){float delta=fabsf(world[k]-matrix[k]);if(delta>maxWorld)maxWorld=delta;}
  for(b=0;b<dense->bones;b++)if(C1DObjBoneReady(cache,b)){
   ready++;
   if(memcmp(dense->q[b],cache->pose.q[b],sizeof(dense->q[b])) ||
      memcmp(dense->matrix[b],cache->pose.matrix[b],sizeof(dense->matrix[b])))badModel++;
  }
 }
 G_Printf("[DObj shadow] owner=%u/%u tick=%d tag=%s provider=%u plan=%u ready=%u total=%u new=%d old=%d model=%u world=%d max=%.9g\n",
  lease->entity.slot,lease->entity.generation,now,tag,provider,shadowGroupPlan,ready,total,ok,ref,badModel,badWorld,maxWorld);
}
"""
    t=replace_once(t,anchor,helper+"\n"+anchor)
    t=replace_once(t,"    if(!look || !record->used", "    shadowGroupPlan=0;\n    if(!look || !record->used")
    t=replace_once(t,"    if(plan.count){","    shadowGroupPlan=plan.count;\n    if(plan.count){")
    p.write_text(t)
    p=host/'g_cod1_actor_unmounted_tags.inc'
    t=p.read_text()
    t=replace_once(t,"  if(!ActorGroupQueryBones(","  int ref,ok;float refWorld[16];\n  ok=ActorGroupQueryBones(")
    tail="(unsigned)bone,c.origin,c.angles,matrix))goto done;"
    t=replace_once(t,"      "+tail,"      (unsigned)bone,c.origin,c.angles,matrix);\n"+r"""  ref=ActorUnmountedPose(&c,r->full,&pose)&&C1AW584_TagMatrix(&pose,c.origin,c.angles,(unsigned)bone,refWorld);
  DObjShadowGroup(&c.lease,now,c.copiedName,detached?C1BONE_DISMOUNT:C1BONE_UNMOUNTED,ok,ref,&pose,matrix,refWorld,
                  r->full->assembly->topology.boneCount);
  if(!ok)goto done;""")
    p.write_text(t)
    p=host/'g_cod1_turret_actor_tags.inc'
    t=p.read_text()
    t=replace_once(t,"  if(!ActorGroupQueryBones(","  float refWorld[16];int ref,ok;\n  const c1ab14Clip_t *shadowClips[2][21];c1ast14Bank_t shadowBank;c1ast14Node_t shadowNodes[98];\n  ok=ActorGroupQueryBones(")
    t=replace_once(t,"      c.animation.treeSerial,"+tail,"      c.animation.treeSerial,(unsigned)bone,c.origin,c.angles,matrix);\n"+r"""  for(g=0;g<2;g++)for(i=0;i<21;i++)shadowClips[g][i]=cod1TurretBodies[g][20-i];
  ref=look&&C1ALT14_Bank(resource->full,shadowClips,look,&shadowBank)&&C1ALT14_Nodes(c.genericCurrent,phases,shadowNodes)&&
      C1AST14_Sample(&shadowBank,shadowNodes,98,accum,128)&&C1AD14_Build(resource->full,accum,shadowBank.bones,&body)&&
      C1AW584_TagMatrix(&body,c.origin,c.angles,(unsigned)bone,refWorld);
  DObjShadowGroup(&c.lease,now,c.copiedName,C1BONE_MOUNTED_GENERIC,ok,ref,&body,matrix,refWorld,
                  resource->full->assembly->topology.boneCount);
  if(!ok)goto done;""")
    p.write_text(t)


if __name__ == '__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path,help='Separate source snapshot to instrument')
    install(parser.parse_args().source)
