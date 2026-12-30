from pathlib import Path
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
HOST="src/game/gsc_host/"
prior=runpy.run_path(str(DOCS/"iteration-0331/build_prone_command.py"))
selected=prior["all_sources"](True)

def replace(path,old,new):
    path=HOST+path
    text=selected.get(path)
    if text is None:
        text=(ROOT/path).read_text(encoding="utf-8")
    assert text.count(old)==1,(path,old[:150],text.count(old))
    selected[path]=text.replace(old,new)

phase="g_cod1_native_thread_frame.inc"
replace(phase," GscR237FrameView view;\n GscSessionSnapshot session;", " GscR237FrameView view={0};\n GscSessionSnapshot session={0};")
replace(phase,''' if(!gscTestTurret.programSelected || gscTestTurret.instructorStopped)return !resume;
 if(!resume && !GscTestResolveInstructor())return 0;''',r''' if(!gscTestTurret.programSelected || gscTestTurret.instructorStopped){
  if(resume)G_Printf("[E0335 COURSE] gate=resume selector=%d stopped=%d tick=%d\n",gscTestTurret.programSelected,gscTestTurret.instructorStopped,now);
  return !resume;
 }
 if(!resume && !GscTestResolveInstructor()){
  G_Printf("[E0335 COURSE] gate=instructor tick=%d\n",now);return 0;
 }''')
replace(phase,'''    now-session.origin_host_ms!=session.logical_ms || actor->epoch!=gscTestTurret.epoch)return 0;''',r'''    now-session.origin_host_ms!=session.logical_ms || actor->epoch!=gscTestTurret.epoch){
  G_Printf("[E0335 COURSE] gate=session tick=%d last=%d logical=%d busy=%d state=%d open=%d error=%s\n",
   now,session.last_host_ms,session.logical_ms,session.busy,session.state,view.frame_open,session.error);
  return 0;
 }''')
course="g_cod1_turret_host.inc"
replace(course,''' int result=TrainingCourseClockStepsCore(cursor,instructor,now,frame,current,ctx,expired);
 if(result!=2)''',r''' int result=TrainingCourseClockStepsCore(cursor,instructor,now,frame,current,ctx,expired);
 if(!result)G_Printf("[E0335 COURSE] gate=clock_steps stage=%u next=%u count=%u tick=%d\n",cursor->stage,cursor->next,cursor->count,now);
 if(result!=2)''')
replace(course,"  if(!CourseClockBegin46(&l->entity,now,frame,current,ctx))return 0;",r'''  if(!CourseClockBegin46(&l->entity,now,frame,current,ctx)){
   G_Printf("[E0335 COURSE] gate=runner_begin actor=%u/%u tick=%d frame=%llu\n",l->entity.slot,l->entity.generation,now,(unsigned long long)frame);
   return 0;
  }''')
replace(course,'''  if(!resume || cursor.stage!=4 || !FoleySameBucketRetirement(instructor,&cursor.instructorLease)){memset(&cursor.continuation,0,sizeof(cursor.continuation));return 0;}''',r'''  if(!resume || cursor.stage!=4 || !FoleySameBucketRetirement(instructor,&cursor.instructorLease)){
   G_Printf("[E0335 COURSE] gate=allocation tick=%d resume=%d stage=%u\n",now,resume,cursor.stage);
   memset(&cursor.continuation,0,sizeof(cursor.continuation));return 0;
  }''')
face="g_cod1_actor_face_frame.inc"
replace(face,''' C1FaceFrameCall*c=ActorFaceFrameRead(input,now,current,ctx);C1FaceFrame next;c1ClockChanges_t changes;float dt;int ok=0;if(!c)return 0;
 if(!c->frame.selected||c->frame.open||c->frame.count||!generation||generation<=c->frame.frame||c->saved.tick!=c->frame.tick||!ActorFrameCadence(&c->frame,now,generation)||!ActorGenericDt(50,&dt))goto done;''',r''' C1FaceFrameCall*c=ActorFaceFrameRead(input,now,current,ctx);C1FaceFrame next;c1ClockChanges_t changes;float dt;int ok=0,admitted=0;
 if(!c){
  if(input)G_Printf("[E0335 FRAME_BEGIN] gate=read actor=%u/%u tick=%d frame=%llu\n",input->slot,input->generation,now,(unsigned long long)generation);
  return 0;
 }
 if(!c->frame.selected||c->frame.open||c->frame.count||!generation||generation<=c->frame.frame||c->saved.tick!=c->frame.tick||!ActorFrameCadence(&c->frame,now,generation)||!ActorGenericDt(50,&dt))goto done;
 admitted=1;''')
replace(face,''' done:ActorFaceFrameLeave(c);return ok;
}
static int ActorFaceFrameAdvanceLeaf''',r''' done:
 if(!ok)G_Printf("[E0335 FRAME_BEGIN] gate=%s actor=%u/%u tick=%d tree=%d clock=%d frame=%llu old_frame=%llu selected=%d open=%d count=%u\n",
  admitted?"provider":"admission",c->owner.slot,c->owner.generation,now,c->saved.tick,c->frame.tick,
  (unsigned long long)generation,(unsigned long long)c->frame.frame,c->frame.selected,c->frame.open,c->frame.count);
 ActorFaceFrameLeave(c);return ok;
}

static int ActorFaceFrameAdvanceLeaf''')

sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
