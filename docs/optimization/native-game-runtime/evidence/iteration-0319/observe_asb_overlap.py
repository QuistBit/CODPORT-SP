"""Prepare a cold ASB receiver through ordinary GSC before the issued Step."""
import importlib.util
from pathlib import Path
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
spec=importlib.util.spec_from_file_location("e0320_observer",DOCS/"iteration-0318/observe_asb_window.py")
parent=importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)
HOST=parent.HOST
LOOK=parent.LOOK
SESSION="src/game/cod1_gsc/gsc_session.c"
ENTRY="src/game/cod1_gsc/gsc_session_actor_goal.inc"


def all_sources():
    files=parent.all_sources()

    def change(name,before,after):
        old=files.get(name)
        if old is None:
            old=(ROOT/name).read_text(encoding="utf-8")
        files[name]=parent.parent.earlier.previous.change(old,before,after)

    change(LOOK,'return trap_Cvar_VariableIntegerValue("g_cod1DiagPartialEye")==5;',
        'return trap_Cvar_VariableIntegerValue("g_cod1DiagPartialEye")==6;')
    change(SESSION,'            "probe(target){ source = self geteye(); chosen = target geteye(); again = target geteye(); return again; }";',
        r'''            "#using_animtree(\"generic_human\"); "
            "probe(target){ source = self geteye(); chosen = target geteye(); again = target geteye(); return again; } "
            "prepare(){ self clearanim(%training_guy_practicejump, 0); "
            "self setflaggedanimknobrestart(\"diag_asb_face\", %Training_facial_Foley_01_listenup, 1, 0, 1); }";''')
    change(ENTRY,"int gsc_session_course_anim_entry(",
        """/* This private entry is admitted only by the diagnostic GAME caller.
 * Run its two ordinary GSC commands with the selected actor's real
 * certificate and the existing course animation-map entry service. */
int gsc_session_diag_asb_prepare(GscSession*s,uint64_t id,uint64_t generation,
 const GscEntityExecutionCertificate*owner,char*error,size_t cap){
 GscEntityScriptEntry entry={0};
 GscEntityScriptRun run={0};
 GscR237FrameView frame;
 int ok;
 if(!s||!owner||!owner->current||!owner->serial||!session_enter(s,error,cap))return 0;
 if(!session_id_matches(s,id)||s->view.state!=GSC_SESSION_RUNNING||!s->runtime||
    !s->script_roots_ready||!session_script_roots_cache_current(s)||
    !gsc_runtime_r237_frame_view(s->runtime,&frame)||!frame.frame_open||
    generation!=frame.frame_generation||frame.host_now_ms!=s->view.logical_ms||
    !owner->current(&owner->owner,owner->serial))
  return session_leave_rejected(s,"diagnostic lacks a current open frame and actor",error,cap);
 entry.entity=owner->owner;
 strcpy(entry.module,"diag/partial_eye");strcpy(entry.function,"prepare");
 ok=gsc_execute_course_anim_entry(s->runtime,&entry,owner,0,&run);
 if(!session_after_vm(s,ok,error,cap))return 0;
 return run.task_serial&&run.status==GSC_ENTITY_ENTRY_RETURNED;
}
int gsc_session_course_anim_entry(""")
    change(LOOK,"void G_Cod1DiagAsbOpen(uint64_t generation){",
        """int G_Cod1DiagAsbPreparationCheck(const GscEntityRef*ref,uint64_t generation,int stage){
 cod1ActorLease_t lease;
 const C1GARecord*r;const C1FaceFrame*frame;const C1ActorEyeCache*cache;
 int route,hit;
 if(!G_Cod1DiagPartialEyeEnabled()||!ref||!TrainingJumperAllocation(ref)||
    !ActorGoalLease(ref,&lease)||!ActorScriptedClockSelected(lease.actorIndex))return 0;
 r=cod1GenericActors+lease.actorIndex;frame=cod1FaceFrames+lease.actorIndex;
 cache=cod1ActorEyes+lease.actorIndex;
 if(!r->used||!r->nodes||!r->notify||cod1Actors[lease.actorIndex].turretMount.mounted||
    !frame->selected||!frame->scripted||!frame->done||frame->open||frame->poisoned||frame->count||frame->nextNote||
    frame->tick!=level.time||r->tick!=level.time||frame->frame!=generation||
    frame->gameFrame!=level.framenum||frame->runtime!=r->runtime||frame->catalog!=r->catalog||
    frame->identity!=r->notify->ownerIdentity||memcmp(&lease,&frame->lease,sizeof(lease)))return 0;
 route=ActorJumperSourceTagSelectedRead(r,1);
 hit=cache->valid&&cache->tick==level.time&&!memcmp(&cache->lease,&lease,sizeof(lease));
 G_Printf("[E0321 %s] receiver=%u generation=%u frame=%llu tick=%d path=%d hit=%d jump=%d jump_goal=%d facial1647=%d facial_goal=%d\\n",
  stage==0?"PREPARE":stage==1?"COMMANDED":"READY",ref->slot,ref->generation,(unsigned long long)generation,level.time,
  route,hit,r->nodes[892].currentWeight>0,r->nodes[892].goalWeight>0,
  r->nodes[1647].currentWeight>0,r->nodes[1647].goalWeight>0);
 if(stage==1)return !r->nodes[892].goalWeight&&r->nodes[1647].goalWeight>0;
 if(stage==2)return !hit&&route==0&&r->nodes[1647].currentWeight>0&&!r->nodes[892].currentWeight;
 return route==1&&r->nodes[892].currentWeight>0;
}
void G_Cod1DiagAsbOpen(uint64_t generation){""")
    change(parent.NATIVE,"void G_Cod1DiagAsbOpen(uint64_t);",
        """void G_Cod1DiagAsbOpen(uint64_t);
int G_Cod1DiagPartialEyeEnabled(void);
int G_Cod1DiagAsbPreparationCheck(const GscEntityRef*,uint64_t,int);
int gsc_session_diag_asb_prepare(GscSession*,uint64_t,uint64_t,const GscEntityExecutionCertificate*,char*,size_t);
static int GscTestDiagAsbBeforeCurrent(uint64_t generation,char*error,size_t cap){
 static GscEntityRef prepared;
 GscEntityRef target;
 GscEntityExecutionCertificate certificate={0};
 const GscThreadEntityAuthorityHost*authority;
 /* ClearGoal preserves a live current weight until the next real Step.
  * Issue the commands on 60, then verify the committed row on 61. */
 if(!G_Cod1DiagPartialEyeEnabled()||(generation!=60&&generation!=61))return 1;
 if(generation==61){
  if(!G_Cod1DiagAsbPreparationCheck(&prepared,generation,2))
   return GscTestNativeFrameError(error,cap,"diagnostic needs the committed cold ASB row after normal Step");
  return 1;
 }
 if(!TrainingJumperRead(&target))return GscTestNativeFrameError(error,cap,"diagnostic needs the live jumper");
 if(!memcmp(&prepared,&target,sizeof(target)))return 1;
 if(!G_Cod1DiagAsbPreparationCheck(&target,generation,0))
  return GscTestNativeFrameError(error,cap,"diagnostic needs the current jumper with its real body clock");
 authority=G_Cod1ActorThreadAuthorityHost();
 if(!authority||!authority->resolve(authority->user,&target,&certificate,error,cap)||
    !gsc_session_diag_asb_prepare(gscTestSession,gscTestId,generation,&certificate,error,cap))return 0;
 if(!G_Cod1DiagAsbPreparationCheck(&target,generation,1))
  return GscTestNativeFrameError(error,cap,"diagnostic stock commands did not publish the expected goals");
 prepared=target;
 return 1;
}""")
    change(parent.NATIVE,"    if(gscFrameCursor.nativeStage==NATIVE_CURRENT)G_Cod1DiagAsbOpen(generation);",
        """    if(gscFrameCursor.nativeStage==NATIVE_CURRENT){
     if(!GscTestDiagAsbBeforeCurrent(generation,error,cap)){result=0;break;}
     G_Cod1DiagAsbOpen(generation);
    }""")
    return files


if __name__=="__main__":
    selected=all_sources()
    if len(sys.argv)>1 and sys.argv[1]=="build":
        del sys.argv[1]
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
        runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
    else:
        parent.parent.earlier.previous.previous.initial.prior.prior.prior.write_patch(Path(sys.argv[1]),selected)
