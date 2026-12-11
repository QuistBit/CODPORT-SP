"""Build the actual GAME with a parked, actor-owned runanim diagnostic."""
from pathlib import Path
import runpy
import sys
import types

ROOT=Path.cwd()
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
HOST="src/game/gsc_host/"
VM="src/game/cod1_gsc/"
SESSION=VM+"gsc_session.c"
SESSION_ENTRY=VM+"gsc_session_actor_goal.inc"
NATIVE=HOST+"g_cod1_native_thread_frame.inc"
GENERIC=HOST+"g_cod1_actor_generic_host.inc"
FRAME=HOST+"g_cod1_actor_face_frame.inc"
ANIM=VM+"gsc_vm_r232_actor_animations.inc"
EVENT=VM+"gsc_vm_event_payloads.inc"


def all_sources():
    files={}

    def update(name,old,new):
        text=files.get(name)
        if text is None:
            text=(ROOT/name).read_text(encoding="utf-8")
        assert text.count(old)==1,(name,old[:120],text.count(old))
        files[name]=text.replace(old,new)

    update(SESSION,
        "    if(s->owned_wait_delivery_enabled&&!gsc_program_select_owned_wait_delivery(s->program))",
        r'''    {
        extern int G_Cod1DiagRunanimEnabled(void);
        static const char probe[] =
            "#using_animtree(\"generic_human\"); "
            "probe(){ wait 0.05; "
            "self setflaggedanimknoball(\"runanim\", %combatrun, %body, 1, 0.20, 1); "
            "self waittill(\"runanim\", payload); return payload; }";
        if(G_Cod1DiagRunanimEnabled()&&
           !gsc_module_compile(s->program,"diag/runanim",probe,why,sizeof(why)))
            return session_failed(s,why[0]?why:"runanim diagnostic module refused",err,cap);
    }
    if(s->owned_wait_delivery_enabled&&!gsc_program_select_owned_wait_delivery(s->program))''')
    update(SESSION_ENTRY,"int gsc_session_course_anim_entry(",
        r'''int gsc_session_diag_runanim_arm(GscSession*s,uint64_t id,uint64_t generation,
 const GscEntityExecutionCertificate*owner,uint64_t*task,char*error,size_t cap){
 GscEntityScriptEntry entry={0};
 GscEntityScriptRun run={0};
 GscR237FrameView frame;
 int ok;
 if(!s||!owner||!owner->current||!owner->serial||!task||!session_enter(s,error,cap))return 0;
 if(!session_id_matches(s,id)||s->view.state!=GSC_SESSION_RUNNING||!s->runtime||
    !s->script_roots_ready||!session_script_roots_cache_current(s)||
    !gsc_runtime_r237_frame_view(s->runtime,&frame)||!frame.frame_open||
    generation!=frame.frame_generation||frame.host_now_ms!=s->view.logical_ms||
    s->view.logical_ms!=6950||!owner->current(&owner->owner,owner->serial))
  return session_leave_rejected(s,"runanim diagnostic lacks a current open frame and actor",error,cap);
 entry.entity=owner->owner;
 strcpy(entry.module,"diag/runanim");strcpy(entry.function,"probe");
 ok=gsc_execute_course_anim_entry(s->runtime,&entry,owner,0,&run);
 if(!session_after_vm(s,ok,error,cap))return 0;
 if(!run.task_serial||run.status!=GSC_ENTITY_ENTRY_SLEEPING)return 0;
 *task=run.task_serial;
 return 1;
}
int gsc_session_course_anim_entry(''')
    update(NATIVE,"static int GscTestNativeFrameAdvance(int now,int*advanced,int (*expired)(void),char*error,size_t cap){",
        r'''int G_Cod1DiagRunanimEnabled(void);
int G_Cod1DiagRunanimSelect(const GscEntityRef*,int,uint64_t,GscEntityRef*);
int gsc_session_diag_runanim_arm(GscSession*,uint64_t,uint64_t,const GscEntityExecutionCertificate*,uint64_t*,char*,size_t);
static int GscTestDiagRunanimArm(int now,uint64_t generation,char*error,size_t cap){
 static uint64_t armedEpoch;
 GscEntityExecutionCertificate certificate={0};
 GscEntityRef target={0};
 GscSessionSnapshot view;
 const GscThreadEntityAuthorityHost*authority;
 uint64_t task=0,epoch=G_Cod1EntityMapEpoch();
 if(!G_Cod1DiagRunanimEnabled()||!epoch||armedEpoch==epoch||
    !gsc_session_snapshot(gscTestSession,&view)||view.logical_ms!=6950)return 1;
 armedEpoch=epoch;
 if(!G_Cod1DiagRunanimSelect(&gscTestTurret.instructor,now,generation,&target)){
  G_Printf("[E0329 ARM_MISSING] host=%d logical=%d frame=%llu\n",now,view.logical_ms,(unsigned long long)generation);
  return 1;
 }
 authority=G_Cod1ActorThreadAuthorityHost();
 if(!authority||!authority->resolve(authority->user,&target,&certificate,error,cap)||
    !gsc_session_diag_runanim_arm(gscTestSession,gscTestId,generation,&certificate,&task,error,cap))return 0;
 G_Printf("[E0329 ARM] slot=%u birth=%u logical=%d host=%d frame=%llu task=%llu\n",target.slot,target.generation,
  view.logical_ms,now,(unsigned long long)generation,(unsigned long long)task);
 return 1;
}
static int GscTestNativeFrameAdvance(int now,int*advanced,int (*expired)(void),char*error,size_t cap){''')
    update(NATIVE,
        "   case NATIVE_CURRENT:\n   case NATIVE_EXCLUSIVE:",
        """   case NATIVE_CURRENT:
    if(!GscTestDiagRunanimArm(now,generation,error,cap)){result=0;break;}
    /* The parked task wakes through the next native trigger-wave current pass. */
   case NATIVE_EXCLUSIVE:""")
    update(GENERIC,"static int ActorGenericTransactionCore(",
        r'''typedef struct {
 GscEntityRef owner;
 uint64_t registration,identity;
 int host;
} C1DiagRunanim;
static C1DiagRunanim cod1DiagRunanim;
int G_Cod1DiagRunanimEnabled(void){return trap_Cvar_VariableIntegerValue("g_cod1DiagRunanim")==1;}
static int ActorDiagRunanimCommand(const GscActorAnimationRequest*q){
 return q&&q->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL&&q->animation[0].ordinal==164&&
  !memcmp(q->notify,"runanim",8)&&G_Cod1DiagRunanimEnabled();
}
static int ActorGenericTransactionCore(''')
    update(GENERIC,
        " const int animationCommand=user&&(mutate==ActorGenericMutate||mutate==ActorScriptedMutate||mutate==ActorFaceMutate);",
        """ const int animationCommand=user&&(mutate==ActorGenericMutate||mutate==ActorScriptedMutate||mutate==ActorFaceMutate);
 const int diag=mutate==ActorGenericMutate&&ActorDiagRunanimCommand(user);""")
    update(GENERIC,
        "     (lookNodes&&!ActorLookCommandPreservesNamed(old,&stage)))goto done;\n  goto currentFence;",
        r'''     (lookNodes&&!ActorLookCommandPreservesNamed(old,&stage)))goto done;
  if(diag&&phaseOwner.phase.logical==7000){
   G_Printf("[E0329 CLOSURE] slot=%u host=%d previous=%d tree_tick=%d phase=%d frame=%llu full=1\n",
    owner.slot,now,phaseOwner.phase.previousTime,stage.tick,phaseOwner.phase.nativeStage,
    (unsigned long long)phaseOwner.phase.generation);
  }
  goto currentFence;''')
    update(GENERIC,
        " if(compatReason)G_Printf(",
        r''' if(diag&&ok&&phaseCommand&&phaseOwner.phase.logical==7000){
  cod1DiagRunanim.owner=owner;cod1DiagRunanim.registration=old->notify->generation[164];
  cod1DiagRunanim.identity=old->notify->ownerIdentity;cod1DiagRunanim.host=now;
  G_Printf("[E0329 COMMIT] slot=%u birth=%u host=%d tree_tick=%d frame=%llu identity=%llu token=%u registration=%llu cursor=%d leaf=%u pending=%llu event=%s\n",
   owner.slot,owner.generation,now,old->tick,(unsigned long long)phaseOwner.phase.generation,
   (unsigned long long)cod1DiagRunanim.identity,old->notify->flags[164].token,
   (unsigned long long)cod1DiagRunanim.registration,old->notify->flags[164].cursor,old->notify->flags[164].descendant,
   (unsigned long long)old->notify->pending[164],ActorGenericName(old,164));
 }
 if(compatReason)G_Printf(''')
    update(GENERIC,
        " if(ActorLocomotionTarget(n)||((ActorAimTarget(n)||ActorAimFaceLeaf(n))&&ActorScriptedClockSelected(stage->lease.actorIndex)&&!cod1Actors[stage->lease.actorIndex].turretMount.mounted)||ActorGeneralClockActive(stage))return ActorLocomotionMutate(stage,q);",
        r''' if(ActorLocomotionTarget(n)||((ActorAimTarget(n)||ActorAimFaceLeaf(n))&&ActorScriptedClockSelected(stage->lease.actorIndex)&&!cod1Actors[stage->lease.actorIndex].turretMount.mounted)||ActorGeneralClockActive(stage)){
  int ok=ActorLocomotionMutate(stage,q);
  if(ActorDiagRunanimCommand(q))
   G_Printf("[E0329 LOCO] slot=%u host=%d tree_tick=%d stop=%u result=%d\n",
    stage->lease.entity.slot,q->now_ms,stage->tick,q->animation[1].ordinal,ok);
  return ok;
 }''')
    update(FRAME,"int G_Cod1ActorFaceFrameBegin(",
        r'''static int ActorLocomotionReady(uint64_t);
static int ActorDiagRunanimReady(const GscEntityRef*ref,int now,uint64_t generation){
 cod1ActorLease_t lease;const C1GARecord*r;const C1FaceFrame*f;
 if(!ActorGoalLease(ref,&lease)||!ActorScriptedClockSelected(lease.actorIndex)||
    !ActorLocomotionReady(ref->epoch)||cod1Actors[lease.actorIndex].turretMount.mounted)return 0;
 r=cod1GenericActors+lease.actorIndex;f=cod1FaceFrames+lease.actorIndex;
 return r->used&&!r->detachedMG&&r->nodes&&r->notify&&r->names&&r->tick==now&&
  f->selected&&f->scripted&&f->done&&!f->open&&!f->poisoned&&!f->count&&!f->nextNote&&
  f->tick==now&&f->frame==generation&&f->gameFrame==level.framenum&&
  f->identity==r->notify->ownerIdentity&&f->runtime==r->runtime&&f->catalog==r->catalog&&
  !memcmp(&f->lease,&lease,sizeof(lease))&&!r->notify->flags[164].token&&
  !ActorGenericNamedPending(r)&&ActorFaceFrameClosure(r);
}
int G_Cod1DiagRunanimSelect(const GscEntityRef*preferred,int now,uint64_t generation,GscEntityRef*out){
 unsigned i;const GscEntityRef*ref=preferred;
 if(!out||!preferred)return 0;
 if(!ActorDiagRunanimReady(ref,now,generation)){
  for(i=0;i<COD1_ACTOR_CAPACITY;i++)
   if(ActorDiagRunanimReady(&cod1Actors[i].owner,now,generation))break;
  if(i==COD1_ACTOR_CAPACITY)return 0;
  ref=&cod1Actors[i].owner;
 }
 *out=*ref;
 G_Printf("[E0329 READY] slot=%u birth=%u host=%d frame=%llu preferred=%d\n",
  ref->slot,ref->generation,now,(unsigned long long)generation,ref==preferred);
 return 1;
}
static void ActorDiagRunanimClock(const C1FaceFrameCall*c,const char*stage,int ok){
 const C1DiagRunanim*d=&cod1DiagRunanim;
 const C1GARecord*r;const C1FaceFrame*f;
 if(!ok||!d->registration||c->now<d->host||c->now>d->host+3000||
    !ActorRefEqual(&c->owner,&d->owner))return;
 r=cod1GenericActors+c->lease.actorIndex;f=cod1FaceFrames+c->lease.actorIndex;
 if(!r->notify||r->notify->ownerIdentity!=d->identity)return;
 if(c->now==d->host||f->count){
  G_Printf("[E0329 %s] slot=%u host=%d frame=%llu tree_tick=%d registration=%llu cursor=%d count=%u open=%d done=%d\n",
   stage,c->owner.slot,c->now,(unsigned long long)f->frame,r->tick,
   (unsigned long long)r->notify->generation[164],r->notify->flags[164].cursor,f->count,f->open,f->done);
 }
}
int G_Cod1ActorFaceFrameBegin(''')
    update(FRAME,
        " done:ActorFaceFrameLeave(c);return ok;\n}\nstatic int ActorFaceFrameAdvanceLeaf(",
        ' done:ActorDiagRunanimClock(c,"BEGIN",ok);ActorFaceFrameLeave(c);return ok;\n}\nstatic int ActorFaceFrameAdvanceLeaf(')
    update(FRAME,
        " done:ActorFaceFrameLeave(c);return ok;\n}\nstatic void ActorFaceFramePoison(",
        ' done:ActorDiagRunanimClock(c,"STEP",ok);ActorFaceFrameLeave(c);return ok;\n}\nstatic void ActorFaceFramePoison(')
    update(FRAME,
        "  /* Accepted receipts are consumed immediately. A later external refusal must",
        r'''  if(packet.ordinal==164&&packet.generation==cod1DiagRunanim.registration&&
     packet.owner_identity==cod1DiagRunanim.identity&&ActorRefEqual(&packet.entity,&cod1DiagRunanim.owner))
   G_Printf("[E0329 DRAIN] slot=%u host=%d frame=%llu registration=%llu cursor=%u event=%s has_payload=%d\n",
    packet.entity.slot,now,(unsigned long long)generation,(unsigned long long)packet.generation,i,packet.event,packet.payload[0]!=0);
  /* Accepted receipts are consumed immediately. A later external refusal must''')
    update(ANIM,"    error[0]=0;ok=host.invoke(host.user,&q,error,sizeof(error),call_current,call_context);error[sizeof(error)-1]=0;",
        r'''    if(kind==GSC_ACTOR_ANIMATION_FLAGGED_ALL&&q.animation[0].ordinal==164&&q.now_ms==7000&&
       !strcmp(q.notify,"runanim")&&find_module(r->program,"diag/runanim")>=0&&l.task&&l.task->depth){
        const Func *fn=r->program->funcs+l.task->frames[l.task->depth-1].fn;
        fprintf(stderr,"[E0329 VM] slot=%u birth=%u task=%llu logical=%d bucket=%d frame=%llu open=%d source=%d method=%d ordinal=%u root=%u rate=%x line=%d module=%s\n",
          q.entity.slot,q.entity.generation,(unsigned long long)l.serial,q.now_ms,r237_bucket(r),
          (unsigned long long)r->r237_frame_generation,r->r237_frame_open,source,kind,q.animation[0].ordinal,
          q.animation[1].ordinal,(unsigned)q.scalar_bits[2],line,r->program->modules[fn->module]);
        fflush(stderr);
    }
    error[0]=0;ok=host.invoke(host.user,&q,error,sizeof(error),call_current,call_context);error[sizeof(error)-1]=0;''')
    update(EVENT,"        task->status=TASK_READY;stack_event_delivery_commit(r,task);awakened++;",
        r'''        task->status=TASK_READY;stack_event_delivery_commit(r,task);awakened++;
        if(owner&&!strcmp(event,"runanim")&&task->depth>0){
            const Func *fn=r->program->funcs+task->frames[0].fn;
            if(!strcmp(r->program->modules[fn->module],"diag/runanim")){
                fprintf(stderr,"[E0329 WAKE] slot=%u birth=%u task=%llu logical=%d frame=%llu\n",
                  owner->slot,owner->generation,(unsigned long long)task->serial,r->now_ms,
                  (unsigned long long)r->r237_frame_generation);
                fflush(stderr);
            }
        }''')
    return files


if __name__=="__main__":
    selected=all_sources()
    if sys.argv[1]=="build":
        del sys.argv[1]
        sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:selected)
        runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"),run_name="__main__")
