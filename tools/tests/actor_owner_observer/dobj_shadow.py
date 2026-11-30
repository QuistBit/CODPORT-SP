"""Install a read-only dense pose reference in an isolated GAME source copy."""
from pathlib import Path


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError("Expected one instrumentation point: " + old[:80])
    return text.replace(old, new)


def install(root):
    host = Path(root) / "src/game/gsc_host"
    tags = host / "g_cod1_actor_face_tags.inc"
    text = tags.read_text(encoding="utf-8")
    text = replace_once(text, " int now;\n int (*current)", " int now;\n unsigned shadowCount,shadowing;\n int (*current)")
    # The ordinary query keeps its original callback count. The reference
    # only reads the already validated actor while no external code runs.
    text = replace_once(text, " return ActorFaceTagCurrent(c)&&c->current", " if(c->shadowing)return ActorFaceTagCurrent(c);\n return ActorFaceTagCurrent(c)&&c->current")
    text = replace_once(text, " if(plan.count){", " c->shadowCount=plan.count;\n if(plan.count){")
    ref_start = " if(c->sourcePose){if(!ActorSourceTagSample(c,r,accum,&bones))goto done;}"
    ref_end = "if(!C1AD14_Build(r->full,accum,bones,&pose)||!C1AW584_TagMatrix(&pose,c->origin,c->angles,(unsigned)bone,matrix))goto done;"
    begin = text.index(ref_start)
    legacy = text[begin:text.index(ref_end, begin)+len(ref_end)].replace("goto done;", "return 0;")
    helper = r"""
static int DObjShadowDense(C1FActorTagCall *c,C1FActorTagResource *r,int bone,
                           const float facial[2][25],c1aw14Pose_t *dense,float world[16]){
 const c1ast14Bank_t *bank;
 c1ast14Node_t nodes[C1ASB14_NODES];
 c1ab14Accumulator_t accum[128];
 unsigned bones=0;
 DENSE_BODY
 return 1;
}
static void DObjShadowCompare(C1FActorTagCall *c,C1FActorTagResource *r,int bone,
                              const float facial[2][25],int ok,const float matrix[16]){
 C1ActorBoneOwner *owner=cod1ActorServerBones+c->lease.actorIndex;
 c1aw14Pose_t dense;
 float world[16],maxWorld=0;
 unsigned b,k,ready=0,badModel=0;
 int ref,badWorld=-1;
 c->shadowing=1;
 ref=DObjShadowDense(c,r,bone,facial,&dense,world);
 c->shadowing=0;
 if(ok&&ref){
  badWorld=memcmp(world,matrix,sizeof(world))!=0;
  for(k=0;k<16;k++){float d=fabsf(world[k]-matrix[k]);if(d>maxWorld)maxWorld=d;}
  for(b=0;b<dense.bones;b++)if(C1DObjBoneReady(&owner->bones,b)){
   ready++;
   if(memcmp(dense.q[b],owner->bones.pose.q[b],sizeof(dense.q[b])) ||
      memcmp(dense.matrix[b],owner->bones.pose.matrix[b],sizeof(dense.matrix[b])))badModel++;
  }
 }
 G_Printf("[DObj shadow] owner=%u/%u tick=%d tag=%s provider=%d plan=%u ready=%u total=%u new=%d old=%d model=%u world=%d max=%.9g\n",
  c->actor.slot,c->actor.generation,c->now,c->copiedName,c->sourcePose?2:c->scripted?1:0,
  c->shadowCount,ready,(unsigned)r->full->assembly->topology.boneCount,ok,ref,badModel,badWorld,maxWorld);
}
""".replace("DENSE_BODY", legacy.replace("&pose","dense").replace("bone,matrix","bone,world"))
    anchor = "int G_Cod1ActorFaceTagMatrix("
    text = replace_once(text, anchor, helper+"\n"+anchor)
    anchor = "  if(!ActorFaceQueryBones(c,r,(unsigned)bone,facial,matrix))goto done;"
    text = replace_once(text, anchor, "  int nativeOK=ActorFaceQueryBones(c,r,(unsigned)bone,facial,matrix);\n  DObjShadowCompare(c,r,bone,facial,nativeOK,matrix);\n  if(!nativeOK)goto done;")
    tags.write_text(text,encoding="utf-8")
    # Once the native pass has returned, the reference may only reuse the
    # resource mappings/caches it prepared. Never populate a shared cache.
    p = host / "g_cod1_actor_source_tags.inc"
    s = p.read_text(encoding="utf-8")
    s = replace_once(s,"if(r->sourceRevision!=c->sourceRevision){","if(r->sourceRevision!=c->sourceRevision){if(c->shadowing)return 0;")
    s = replace_once(s,"if(!r->sourceMapped[id]){","if(!r->sourceMapped[id]){if(c->shadowing)return 0;")
    p.write_text(s,encoding="utf-8")
    p = host / "g_cod1_actor_generic_host.inc"
    s = p.read_text(encoding="utf-8")
    anchor = ' cod1NativeDObjEnabled=cod1NativeAnimEnabled&&trap_Cvar_VariableIntegerValue("g_cod1NativeDObj")!=0;'
    s = replace_once(s, anchor, anchor+'\n G_Printf("[DObj modes] nativeTree=%d nativeDObj=%d\\n",cod1NativeAnimEnabled,cod1NativeDObjEnabled);')
    p.write_text(s,encoding="utf-8")
