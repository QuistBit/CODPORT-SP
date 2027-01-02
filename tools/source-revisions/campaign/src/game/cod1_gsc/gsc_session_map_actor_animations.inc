/* Explicit map lifetime, native host clock, copied immutable requests. */
#include "../../qcommon/cod1_exact_bytes_r242.h"
int gsc_session_select_map_actor_animations(GscSession*s,const GscActorAnimationHost*input,char*error,size_t cap){
 GscActorAnimationHost h;GscMapExecutionCertificate map;
 if(!s||!input||(cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||
    session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 h=*input;map=s->root_map;
 if(s->busy||s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||s->view.error[0]||s->abort_requested||
    !s->root_map_enabled||!s->map_actor_program_enabled||!s->actor_program_enabled||s->actor_bootstrap_enabled||
    !s->animation_namespace_enabled||!s->map_animation_names.count||strcmp(s->map_animation_names.names[0],"generic_human")||
    s->turret_animations_enabled||s->actor_animations_enabled||s->map_actor_animations_enabled||!h.validate||!h.invoke||
    !map.receipt||!map.current||map.receipt!=s->actor_program.epoch)return session_reject(error,cap,"map commands require idle same-map Actor program and generic namespace");
 if(!session_enter(s,error,cap))return 0;
 if(!session_animation_resources_current(s)||!session_actor_program_current(s)||!session_animation_resources_current(s)||
    memcmp(input,&h,sizeof(h))||memcmp(&s->root_map,&map,sizeof(map)))return session_failed(s,"map Actor animation resources retired",error,cap);
 s->actor_animations=h;s->actor_animations_enabled=s->map_actor_animations_enabled=1;s->busy=0;return 1;
}
int gsc_session_select_map_flagged_all(GscSession*s,char*error,size_t cap){
 if(!s||(cap&&!error)||session_animation_namespace_private(s,error,cap))return 0;
 if(s->busy||s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||s->view.error[0]||s->abort_requested||
    !s->map_actor_animations_enabled||!s->actor_animations_enabled||!s->root_map_enabled||!s->map_actor_program_enabled||
    !s->actor_animation_end_enabled||!s->event_payloads_enabled||s->map_flagged_all_enabled||s->flagged_all_method_enabled||s->flagged_all_restart_enabled)return 0;
 if(!session_enter(s,error,cap))return 0;
 if(!session_animation_resources_current(s)||!session_actor_program_current(s)||!session_animation_resources_current(s))
  return session_failed(s,"map named animation resources retired",error,cap);
 s->map_flagged_all_enabled=s->flagged_all_restart_enabled=1;s->busy=0;return 1;
}
typedef struct {
 GscSession*s;GscRuntime*r;uint64_t id,instance;int now,hostNow,checking,cancelled,taken,initialSetTaken;uintptr_t nonce;int64_t origin;
 GscMapExecutionCertificate map;GscActorAnimationHost host;int(*current)(void*);void*context;
 GscEntityRef owner,forwardedOwner;const GscEntityRef*input;
 GscActorAnimationRequest q,original,expected;const GscActorAnimationRequest*borrowed;
} SessionMapActorAnimationLease;
static int session_map_actor_animation_scope(const SessionMapActorAnimationLease*l){
 GscSession*s=l->s;
 return !l->cancelled&&s&&s->busy&&!s->abort_requested&&!s->view.error[0]&&s->view.state==GSC_SESSION_RUNNING&&
  s->runtime==l->r&&l->r&&s->view.session_id==l->id&&l->id&&s->view.logical_ms==l->now&&
  s->view.origin_host_ms==l->origin&&l->origin>=0&&l->origin<=INT32_MAX&&l->now>=0&&l->now<=INT32_MAX-l->origin&&
  l->hostNow==l->origin+l->now&&s->view.last_host_ms==l->hostNow&&
  gsc_runtime_instance_identity(l->r)==l->instance&&l->instance&&s->map_actor_animations_enabled&&s->actor_animations_enabled&&
  s->map_actor_program_enabled&&s->actor_program_enabled&&s->actor_bootstrap_enabled&&s->root_map_enabled&&
  !memcmp(&s->root_map,&l->map,sizeof(l->map))&&!memcmp(&s->actor_animations,&l->host,sizeof(l->host))&&
  !memcmp(l->input,&l->owner,sizeof(l->owner))&&!memcmp(&l->forwardedOwner,&l->owner,sizeof(l->owner))&&
  (!l->borrowed||(R242ExactATRBytesEqual(l->borrowed,&l->original,sizeof(l->original))&&R242ExactATRBytesEqual(&l->q,&l->expected,sizeof(l->q))));
}
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
static int session_actor_program_native_read(GscSession*);
static int session_actor_native_pair(GscSession*);
static int session_actor_map_current(GscSession*);
#endif
static int session_map_actor_animation_resources(const SessionMapActorAnimationLease*l,int entered){
 int native=0,ok;
 if(!entered&&!session_map_actor_animation_scope(l))return 0;
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
 int pair=session_actor_native_pair(l->s);
#endif
 if(!session_r237_frame_resources_current(l->s)||!session_map_actor_animation_scope(l))return 0;
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
 extern int G_Cod1NativeProgramReader(int (*)(void *,uint64_t,uint64_t),void *);
 /* Identify the actual reader AFTER the frame callback. The native
  * reader takes two scalars, has no user data and changes neither the
  * request nor Session. A replacement still needs its own exit check. */
 GscSession *s=l->s;
 native=G_Cod1NativeProgramReader(s->actor_program.current,s->actor_program.user);
 /* The immediately preceding scope already proved running Session,
  * enabled actor program, bootstrap and root map. Only this identity
  * comparison intervenes. Keep the general path for re-entry, owner
  * mismatch or a foreign reader. Both Actor map reads remain ordered. */
 if(native&&!s->actor_program_busy&&s->actor_program.epoch==s->root_map.receipt&&
    s->actor_program.receipt==s->actor_bootstrap.map_certificate.receipt){
  ok=session_actor_program_native_read(s);
  /* No script, cvar write or foreign callback occurred between these
   * checks. Keep the second map read and its complete request fence. */
  if(ok&&pair)return session_actor_map_current(s)&&session_map_actor_animation_scope(l);
 }else
#endif
  ok=session_actor_program_current(l->s);
 return ok&&(native||session_map_actor_animation_scope(l))&&
  session_r237_frame_resources_current(l->s)&&session_map_actor_animation_scope(l);
}
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
static int session_map_ordinary_invoke(const SessionMapActorAnimationLease*,int (**)(void *));
#endif
static int session_map_actor_animation_current(void*u){
 SessionMapActorAnimationLease*l=u;int ok,entered;
 if(!session_map_actor_animation_scope(l))return 0;
 if(l->checking){l->cancelled=1;return 0;}l->checking=1;
 /* Only checking changed since entry. Repeat the check if that write
  * can be observed through either borrowed span. */
 entered=!session_animation_namespace_overlap(&l->checking,sizeof(l->checking),l->input,sizeof(*l->input))&&
         !session_animation_namespace_overlap(&l->checking,sizeof(l->checking),l->borrowed,sizeof(*l->borrowed));
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
 /* Identify the entire live call before either reader runs. Only this
  * exact spawner-only Session and its own VM can complete both reads
  * without a provider, dispatch or mutation of the checked resources.
  * There is no carry through host.invoke, even to another query inside
  * the same command. Keep the final request and Session comparison. */
 int (*frame)(void *)=NULL;
 int ordinary=entered&&l->borrowed&&l->input==&l->borrowed->entity&&
    session_map_ordinary_invoke(l,&frame);
#if !COD1_ACTOR_FRAME_REFERENCE
 extern int G_Cod1ProgramValuesActive(void);
 int validating=entered&&!l->borrowed&&session_map_ordinary_invoke(l,&frame);
 if((ordinary||validating)&&frame&&G_Cod1ProgramValuesActive()==1){
  ok=session_map_actor_animation_resources(l,entered)&&frame(l->context)==1;
#if COD1_VERIFY_ACTOR_FRAME
  if(ok&&!(session_map_actor_animation_resources(l,0)&&l->current(l->context)==1&&
      (validating?session_map_actor_animation_resources(l,0):session_map_actor_animation_scope(l)))){
   l->s->abort_requested=1;
   session_terminal(l->s,"Actor frame verifier rejected animation read");
   ok=0;
  }
#endif
  /* No command is admitted by a validation-only read. */
  if(validating){
   ok=ok&&session_map_actor_animation_scope(l);
   l->checking=0;
   return ok;
  }
 }else
#endif
#endif
 ok=session_map_actor_animation_resources(l,entered)&&l->current(l->context)==1;
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
 if(ok&&ordinary){
  ok=session_map_actor_animation_scope(l);
 }else
#endif
 if(ok)ok=session_map_actor_animation_resources(l,0);
 l->checking=0;return ok;
}
static int session_map_actor_animation_begin(GscSession*s,const GscEntityRef*input,uint64_t identity,int now,
 SessionMapActorAnimationLease*l,char*error,size_t cap,int(*current)(void*),void*ctx){
 if(!s||!input||!current||(cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||
    session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 memset(l,0,sizeof(*l));l->s=s;l->r=s->runtime;l->id=s->view.session_id;l->instance=gsc_runtime_instance_identity(l->r);l->now=s->view.logical_ms;
 l->origin=s->view.origin_host_ms;if(l->origin<0||l->origin>INT32_MAX||now<0||now>INT32_MAX-l->origin)return 0;
 l->hostNow=(int)(l->origin+now);l->map=s->root_map;l->host=s->actor_animations;l->current=current;l->context=ctx;
 l->input=input;l->owner=l->forwardedOwner=*input;
 return identity==l->instance&&now==l->now&&session_map_actor_animation_scope(l);
}
/* A fresh nonce instead of an address that can recur on the next call.
 * The receiver check expires before invoke. An ordinary invocation uses a fresh pair. */
extern GscActorCatalogView R232MapValidationData(const GscRuntime*,const GscAnimationCatalog*,
 GscMapExecutionCertificate,const GscEntityRef*,int(*)(void*),void*,const GscActorPresenceHost*,uint64_t,const GscActorAnimationRequest*);
static SessionMapActorAnimationLease *sessionMapValidation;
static uintptr_t sessionMapValidationSerial;
static int session_map_look_private(const void*,size_t);
int MapSessionLookCaller(int(*)(void*));
static int session_map_validation_private(const void*p,size_t n){
 return session_map_look_private(p,n)||session_animation_namespace_overlap(p,n,&sessionMapValidation,sizeof(sessionMapValidation))||
  session_animation_namespace_overlap(p,n,&sessionMapValidationSerial,sizeof(sessionMapValidationSerial))||
  (sessionMapValidation&&session_animation_namespace_overlap(p,n,sessionMapValidation,sizeof(*sessionMapValidation)));
}
static int session_map_validation_current(void*ctx){
 SessionMapActorAnimationLease*l=sessionMapValidation;
 if(!l||l->nonce!=(uintptr_t)ctx)return 0;
 if(!session_map_actor_animation_current(l)){l->cancelled=1;return 0;}
 return 1;
}
int MapSessionValidationCaller(int(*current)(void*)){
 return current==session_map_validation_current||sessionMapValidation!=NULL;
}
/* -1 offered, 0 exact forwarded request claimed, 1 open, 2 complete.
 * No host callback or permission to write here. */
int MapSessionBeginCommand(const GscActorAnimationRequest*q,int(*current)(void*),void*ctx){
 SessionMapActorAnimationLease*l=sessionMapValidation;
 if(!l||!l->borrowed||l->taken!=-1||l->checking||q!=&l->q||
    current!=session_map_validation_current||l->nonce!=(uintptr_t)ctx||
    !session_map_actor_animation_scope(l))return 0;
 l->taken=0;
 return 1;
}
/* A completed validation pair is not write authority. Claim a separate,
 * exact startup SetAnim, map knob, SetProneAnimNodes or UpdateProne at most once while the original invoke owns it.
 * The initial zero bucket is not a partial step or an open frame. */
int MapSessionInitialSet(const GscActorAnimationRequest*q,int(*current)(void*),void*ctx,int take){
 SessionMapActorAnimationLease*l=sessionMapValidation;
 GscR237FrameView v;
 if(!l||l->initialSetTaken||!l->borrowed||l->taken!=2||l->checking||
    q!=&l->q||(q->method!=GSC_ACTOR_ANIMATION_SET&&q->method!=GSC_ACTOR_ANIMATION_KNOB&&
    q->method!=GSC_ACTOR_ANIMATION_KNOB_RESTART&&q->method!=GSC_ACTOR_ANIMATION_UPDATE_PRONE&&
    q->method!=GSC_ACTOR_ANIMATION_PRONE_NODES)||
    current!=session_map_validation_current||
    l->nonce!=(uintptr_t)ctx||(take!=0&&take!=1)||!session_map_actor_animation_scope(l)||
    l->now||!l->s->actor_construct_complete||!l->s->r237_frame_buckets_enabled||
    !gsc_runtime_r237_frame_view(l->r,&v)||v.frame_open||v.frame_generation||
    v.host_now_ms||v.vm_bucket_ms)return 0;
 if(take)l->initialSetTaken=1;
 return 1;
}
/* A single map certificate and a single program own both kinds of
 * request. The caller still has to prove its own VM and Session borrows. */
static int MapSessionResources(const GscSession*s,uint64_t early,GscMapExecutionCertificate map,
 GscMapExecutionCertificate owner,const GscActorPresenceHost*presence){
 if(!s->actor_admission_attempted||
    s->animation_namespace_map_busy||s->actor_program_busy||!s->actor_cache_ready||
    !s->script_roots_ready||!s->animation_namespace_enabled||!s->map_animation_names.count||
    !early||early!=s->actor_program.receipt||early!=s->actor_bootstrap.map_certificate.receipt||
    s->actor_program.epoch!=map.receipt||owner.receipt!=map.receipt||owner.current!=map.current||
    s->animation_namespace_map.receipt!=map.receipt||s->animation_namespace_map.current!=map.current)return 0;
 if(!presence||!s->actor_presence_enabled||!s->map_actor_presence_enabled||
    presence->read!=s->actor_presence.read||presence->current!=s->actor_presence.current||
    presence->user!=s->actor_presence.user)return 0;
 return 1;
}
static GscActorCatalogView MapSessionLookView(GscSession*s,uint64_t id,uint64_t early,
 GscMapExecutionCertificate map,const GscEntityRef*input,uint64_t instance,int now,
 int(*current)(void*),void*ctx,int finish,const GscActorPresenceHost*presence,uint64_t serial);
GscActorCatalogView MapSessionValidationView(GscSession*s,uint64_t id,uint64_t early,
 GscMapExecutionCertificate map,const GscEntityRef*input,uint64_t instance,int now,
 int(*current)(void*),void*ctx,int finish,const GscActorPresenceHost*presence,uint64_t serial){
 SessionMapActorAnimationLease*l=sessionMapValidation;
 GscActorCatalogView none={0},v;
 if(MapSessionLookCaller(current))
  return MapSessionLookView(s,id,early,map,input,instance,now,current,ctx,finish,presence,serial);
 if(!l||!s||l->s!=s||l->id!=id||l->checking||
    l->nonce!=(uintptr_t)ctx||current!=session_map_validation_current||input!=(l->borrowed?&l->q.entity:&l->forwardedOwner)||
    (finish!=0&&finish!=1&&!(finish==2&&l->borrowed))||l->taken!=finish||instance!=l->instance||now!=l->hostNow||
    !session_map_actor_animation_scope(l)||!MapSessionResources(s,early,map,l->map,presence))return none;
 v=R232MapValidationData(l->r,s->animation_namespace_catalogs[0],map,l->input,l->current,l->context,presence,serial,l->borrowed);
 if(!v.program||v.instance!=l->instance||v.program!=s->actor_cache_program||
    v.program!=s->script_roots_program||v.program!=gsc_program_identity(s->program))return none;
 /* A command may recheck its completed pair while still inside the
  * exact host invocation. A validation-only lease never has a request. */
 if(finish!=2)++l->taken;
 return v;
}
static int session_map_actor_animation_validate(void*u,const GscEntityRef*input,uint64_t identity,int32_t now,
 char*error,size_t cap,int(*current)(void*),void*ctx){
 SessionMapActorAnimationLease l;int ok;
 if(!session_map_actor_animation_begin(u,input,identity,now,&l,error,cap,current,ctx)||!session_map_actor_animation_current(&l))return 0;
 if(MapSessionLookCaller(NULL)||sessionMapValidation||sessionMapValidationSerial==UINTPTR_MAX)return 0;
 l.nonce=++sessionMapValidationSerial;sessionMapValidation=&l;
 ok=l.host.validate(l.host.user,&l.forwardedOwner,identity,l.hostNow,error,cap,session_map_validation_current,(void*)l.nonce);
 sessionMapValidation=NULL;
 return ok==1&&l.taken==2&&session_map_actor_animation_current(&l);
}
static SessionMapActorAnimationLease*sessionMapCommandActive;
static uintptr_t sessionMapCommandNonce;
static int session_map_command_current(void*ctx){
 SessionMapActorAnimationLease*l=sessionMapCommandActive;
 return l&&(uintptr_t)ctx==l->nonce&&l->s->map_flagged_all_enabled&&l->s->actor_animation_end_enabled&&
  l->borrowed&&l->original.method==GSC_ACTOR_ANIMATION_FLAGGED_ALL&&
  R243CommandExactCurrent(l->borrowed,l->current,l->context)&&session_map_actor_animation_current(l);
}
int MapCommandSessionTake(const GscActorAnimationRequest*q,int(*current)(void*),void*ctx){
 SessionMapActorAnimationLease*l=sessionMapCommandActive;
 if(!l||!q||l->taken||q!=&l->q||current!=session_map_command_current||(uintptr_t)ctx!=l->nonce||
    memcmp(q,&l->expected,sizeof(*q))||!session_map_command_current(ctx))return 0;
 l->taken=1;return 1;
}
extern uint64_t R232MapModeFrame(const GscRuntime *,const GscActorAnimationRequest *,int (*)(void *),void *);
static SessionMapActorAnimationLease *sessionMapModeActive;
/* A failed take in a map call must not fall through to a different owner. */
int MapModeSessionTake(const GscActorAnimationRequest *q,int (*current)(void *),void *ctx,
                       const void **session,uint64_t *frame) {
    SessionMapActorAnimationLease *l=sessionMapModeActive;
    if(!l)return current==session_map_actor_animation_current?-1:0;
    if(!q || q!=&l->q || ctx!=l || l->taken || l->checking ||
       current!=session_map_actor_animation_current || !session_map_actor_animation_scope(l) ||
       !(*frame=R232MapModeFrame(l->r,l->borrowed,l->current,l->context)))return -1;
    *session=l->s;
    l->taken=1;
    return 1;
}
extern int R232MapPathMode(const GscRuntime*,const GscActorAnimationRequest*,int(*)(void*),void*);
extern int R243MapPathFlagged(const GscActorAnimationRequest*,int(*)(void*),void*);
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
/* Only for the ordinary, unmodified call. The exact Session, program,
 * spawner and VM readers cannot change any game owner on success.
 * On failure the sole entry fence still runs before any handoff. */
static int session_map_ordinary_invoke(const SessionMapActorAnimationLease *l,int (**frame)(void *)){
 extern int R232MapOrdinaryRead(const GscRuntime *,const GscActorAnimationRequest *,const GscEntityRef *,
    int,int (*)(void *),void *,const GscEntityHost *,int (**)(void *));
 extern int G_Cod1NativeProgramReader(int (*)(void *,uint64_t,uint64_t),void *);
 GscSession *s=l->s;
 return (l->borrowed?(l->q.method!=GSC_ACTOR_ANIMATION_ANIM_MODE&&l->q.method!=GSC_ACTOR_ANIMATION_FLAGGED_ALL):frame!=NULL)&&
    s->actor_program.epoch==s->root_map.receipt&&
    s->actor_program.receipt==s->actor_bootstrap.map_certificate.receipt&&
    G_Cod1NativeProgramReader(s->actor_program.current,s->actor_program.user)&&
    R232MapOrdinaryRead(l->r,l->borrowed,l->input,l->taken==0,l->current,l->context,&s->entities,frame)&&
    session_actor_native_pair(s);
}
#endif
/* GAME has the Session copy. Only a command which has entered through
 * MapSessionBeginCommand can name the original on-stack VM invocation. */
uint64_t MapSessionSideTask(const GscActorAnimationRequest*q,int(*current)(void*),
 void*ctx,uint64_t serial,int take){
 extern uint64_t R232MapSideTask(const GscRuntime*,const GscActorAnimationRequest*,
  int(*)(void*),void*,uint64_t);
 SessionMapActorAnimationLease*l=sessionMapValidation;
 uint64_t task;
 if(!l||(take!=0&&take!=1)||q!=&l->q||(q->method!=GSC_ACTOR_ANIMATION_KNOB_ALL&&
    q->method!=GSC_ACTOR_ANIMATION_PRONE_NODES&&q->method!=GSC_ACTOR_ANIMATION_ENTER_PRONE)||
    current!=session_map_validation_current||!ctx||l->nonce!=(uintptr_t)ctx||
    l->taken!=2||l->checking||l->initialSetTaken||!l->borrowed||
    q->now_ms!=l->hostNow||!session_map_actor_animation_scope(l))return 0;
 task=R232MapSideTask(l->r,l->borrowed,l->current,l->context,serial);
 if(task&&take)l->initialSetTaken=1;
 return task;
}
static int session_map_actor_animation_invoke(void*u,const GscActorAnimationRequest*input,char*error,size_t cap,int(*current)(void*),void*ctx){
 SessionMapActorAnimationLease l;int ok,command,pathFlag=0,pathMode=0,ordinary=0;int(*fence)(void*)=session_map_actor_animation_current;void*fenceContext=&l;GscSession*s=u;
 if(!s||!input||(cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||
    session_animation_namespace_overlap(input,sizeof(*input),error,cap)||
    !session_map_actor_animation_begin(s,&input->entity,input->runtime_identity,input->now_ms,&l,error,cap,current,ctx))return 0;
 l.borrowed=input;l.original=*input;l.q=l.original;l.q.now_ms=l.hostNow;l.expected=l.q;
 if(!l.q.catalog_identity)return 0;
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
 ordinary=session_map_ordinary_invoke(&l,NULL);
#endif
 /* On an ordinary call only method tests separate this fence from the
  * identical one in !command. Defer the full check to that site. */
 if(!ordinary&&!session_map_actor_animation_current(&l))return 0;
 command=l.q.method==GSC_ACTOR_ANIMATION_FLAGGED_ALL;
 if(command){
  if(!s->map_flagged_all_enabled||!s->actor_animation_end_enabled||sessionMapCommandActive||sessionMapCommandNonce==UINTPTR_MAX||
     !R243CommandExactCurrent(input,current,ctx))return 0;
  pathFlag=R243MapPathFlagged(input,current,ctx);
  /* A named movement blend borrows both facades at once. Allocate a
   * nonce fresh in both domains and require the separate write claim. */
  if(pathFlag){
   if(MapSessionLookCaller(NULL)||sessionMapValidation||sessionMapValidationSerial==UINTPTR_MAX)return 0;
   if(sessionMapCommandNonce<sessionMapValidationSerial)sessionMapCommandNonce=sessionMapValidationSerial;
   sessionMapValidationSerial=sessionMapCommandNonce+1;
  }
  l.nonce=++sessionMapCommandNonce;sessionMapCommandActive=&l;fence=session_map_command_current;fenceContext=(void*)l.nonce;
 }
 if(l.q.method==GSC_ACTOR_ANIMATION_ANIM_MODE)pathMode=R232MapPathMode(l.r,input,current,ctx);
 if(l.q.method==GSC_ACTOR_ANIMATION_ANIM_MODE&&!pathMode){
  if(sessionMapModeActive||!R232MapModeFrame(l.r,input,current,ctx)||!fence(fenceContext))return 0;
  sessionMapModeActive=&l;
  ok=l.host.invoke(l.host.user,&l.q,error,cap,fence,fenceContext)==1&&l.taken;
  sessionMapModeActive=NULL;
  ok=ok&&fence(fenceContext);
 }else if(pathFlag){
  ok=fence(fenceContext);
  if(ok&&!sessionMapValidation&&!MapSessionLookCaller(NULL)){
   l.taken=-1;sessionMapValidation=&l;
   ok=l.host.invoke(l.host.user,&l.q,error,cap,session_map_validation_current,(void*)l.nonce)==1&&
      l.taken==2&&l.initialSetTaken&&sessionMapCommandActive==&l&&sessionMapValidation==&l;
   sessionMapValidation=NULL;
   ok=ok&&fence(fenceContext);
  }else ok=0;
 }else if(!command){
  if(!fence(fenceContext)||MapSessionLookCaller(NULL)||sessionMapValidation||sessionMapValidationSerial==UINTPTR_MAX)return 0;
  l.nonce=++sessionMapValidationSerial;l.taken=-1;sessionMapValidation=&l;
  ok=l.host.invoke(l.host.user,&l.q,error,cap,session_map_validation_current,(void*)l.nonce)==1&&
     l.taken==2&&(!pathMode||l.initialSetTaken);
  sessionMapValidation=NULL;
  ok=ok&&fence(fenceContext);
 }else ok=fence(fenceContext)&&l.host.invoke(l.host.user,&l.q,error,cap,fence,fenceContext)==1&&fence(fenceContext)&&l.taken;
 if(command)sessionMapCommandActive=NULL;
 if(ok&&s->actor_animation_end_enabled&&l.original.method!=GSC_ACTOR_ANIMATION_ORIENT_ERROR_PREFIX){
  s->actor_animation_end_runtime=l.instance;s->actor_animation_end_catalog=l.original.catalog_identity;
 }
 return ok;
}
