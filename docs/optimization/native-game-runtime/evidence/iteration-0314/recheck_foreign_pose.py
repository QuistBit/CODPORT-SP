"""Qualify the target row independently of a live issued controller window."""
import foreign_pose_sources as proposal
import recheck_completion as earlier

asb=earlier.asb
asb.phase.files=proposal.all_sources()
change=proposal.change


def session_fixture(directory, tests):
    earlier.session_fixture(directory,tests)
    file=directory/"tools/tests/actor_main_owned_test.c"
    text=change(file.read_text(encoding="utf-8"),"int main(void){",
                "void actor_matrix_check_closed_targets(void);\nint main(void){")
    text=change(text," actor_matrix_cleanup();",
                " actor_matrix_check_closed_targets();\n actor_matrix_cleanup();")
    asb.write(file,text)


def actor_fixture(directory, tests):
    earlier.actor_fixture(directory,tests)
    file=tests/"matrix_actor.c"
    text=file.read_text(encoding="utf-8")
    text+="""\n
void actor_matrix_check_closed_targets(void){
 C1ActorPoseRead read={0},own={0},invalid;
 C1GARecord *issuer=cod1GenericActors,*target=issuer+1;
 C1FaceFrame *from=cod1FaceFrames,*row=from+1;
 C1FaceFrame stable[2];
 uint64_t world;
 float first[16];
 const int now=1500;
 unsigned index;
 EFWorld(2);
 level.time=now;level.previousTime=now-50;level.framenum=703;
 for(index=0;index<2;index++){
  C1GARecord *actor=issuer+index;
  C1FaceFrame *frame=from+index;
  CHECK(C1AGT14_Clear(cod1GenericDefinitions,actor->nodes,C1GA_COUNT,0,0));
  CHECK(C1AGT14_SetAnim(cod1GenericDefinitions,actor->nodes,C1GA_COUNT,1647,1,0,1,0));
  actor->nodes[1647].phase=.25f;ActorXAnimRetire(index);++actor->revision;
  actor->tick=now;frame->tick=now;frame->frame=9;frame->gameFrame=703;
  frame->selected=frame->scripted=frame->done=1;
  CHECK(ActorScriptedReady(77)&&ActorSourcePoseSelection(actor)==0&&ActorFaceFrameClosure(actor));
 }
 CHECK(EFQuery(0,1)&&efMatrixValid);
 memcpy(first,efMatrix,sizeof(first));
 CHECK(EFQuery(1,1)&&efMatrixValid&&memcmp(first+12,efMatrix+12,12));
 memset(cod1ActorEyes,0,sizeof(cod1ActorEyes));
 ++target->catalog;row->catalog=target->catalog;
 CHECK(issuer->catalog!=target->catalog);
 /* This test models a target row, never a successful native owner. The
  * issuer needs a real AnimationStep to grant an actual borrow. */
 read.controller.controller.owner=issuer->lease.entity;
 read.controller.controller.actor_serial=issuer->lease.serial;
 read.controller.controller.catalog_identity=issuer->catalog;
 read.controller.generation=9;read.controller.runtime=target->runtime;
 read.controller.now=now;read.controller.previousTime=now-50;read.controller.gameFrame=703;
 read.header=*target;read.identity=target->notify->ownerIdentity;read.frame=row->frame;
 read.gameFrame=row->gameFrame;read.scripted=row->scripted;
 read.faceRevision=cod1FaceResources.revision;read.scriptedRevision=cod1ScriptedResources.revision;
 read.readIteration=1;
 memcpy(stable,from,sizeof(stable));world=EFWorldState();
 CHECK(ActorPoseReadClosedTargetAllowed(target,now,&read));
 CHECK(!ActorPoseReadClosedRowAllowed(target,now,&read));
 CHECK(!ActorPoseReadClosedTargetAllowed(issuer,now,&read));
 CHECK(!ActorPoseReadClosedTargetAllowed(target,now-50,&read));
 invalid=read;--invalid.scriptedRevision;
 CHECK(!ActorPoseReadClosedTargetAllowed(target,now,&invalid));
 invalid=read;++invalid.identity;
 CHECK(!ActorPoseReadClosedTargetAllowed(target,now,&invalid));
 --row->frame;
 CHECK(!ActorPoseReadClosedTargetAllowed(target,now,&read));
 *row=stable[1];row->open=1;row->done=0;
 CHECK(!ActorPoseReadClosedTargetAllowed(target,now,&read));
 *row=stable[1];row->poisoned=1;
 CHECK(!ActorPoseReadClosedTargetAllowed(target,now,&read));
 *row=stable[1];row->nextNote=1;
 CHECK(!ActorPoseReadClosedTargetAllowed(target,now,&read));
 *row=stable[1];++row->lease.serial;
 CHECK(!ActorPoseReadClosedTargetAllowed(target,now,&read));
 *row=stable[1];
 own=read;own.header=*issuer;own.identity=issuer->notify->ownerIdentity;
 own.controller.controller.catalog_identity=issuer->catalog;
 from->open=1;from->done=0;
 CHECK(ActorPoseReadClosedTargetAllowed(issuer,now,&own));
 CHECK(!ActorPoseReadClosedRowAllowed(issuer,now,&own));
 *from=stable[0];
 CHECK(!ActorPoseReadClosedTargetAllowed(issuer,now,&own));
 CHECK(!memcmp(from,stable,sizeof(stable))&&EFWorldState()==world);
 CHECK(!cod1ActorEyes[0].valid&&!cod1ActorEyes[1].valid);
 puts("CLOSED_TARGET_RESULT current_foreign=1 own_partial_shape=1 rejected_target_shapes=9 no_live_window=2 bytes_preserved=1");
}
"""
    asb.write(file,text)


asb.session_fixture=session_fixture
asb.actor_fixture=actor_fixture
if __name__=="__main__":
    asb.main()
