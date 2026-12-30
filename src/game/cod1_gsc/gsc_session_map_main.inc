extern GscActorCatalogView R243MapMainBindings(GscRuntime*,const GscAnimationCatalog*,
 GscMapExecutionCertificate,GscMapExecutionCertificate,const GscActorScriptedPrefixRequest*,
 int(*)(void*),void*,const GscActorPresenceHost*,uint64_t,uint64_t,uint64_t);
/* The direct call has already been consumed. Only a separate, live controller
 * call with the same physical time and owner can borrow queued bindings. */
GscActorCatalogView MapSessionControllerStart(GscSession*s,uint64_t id,uint64_t early,GscMapExecutionCertificate map,
 GscEntityClock key,const GscActorPresenceHost*presence,const GscActorScriptedStartHost*provider,
 const GscActorScriptedPrefixRequest*q,int(*current)(void*),void*token,int claim,
 uint64_t serial,uint64_t selection,uint64_t generation){
 const SessionMapControllerCall*c=sessionMapControllerCall;
 SessionMapScripted*l=session_active_start;
 GscActorCatalogView none={0},v;
 if(!l||!c||sessionMapSelector||!s||!q||!serial||!generation||!selection||!presence||
    (claim!=0&&claim!=1)||l->recordTaken==claim||!l->base.taken||
    s!=c->s||s!=l->base.s||s->runtime!=c->r||l->base.r!=s->runtime||id!=c->id||id!=l->base.id||
    early!=c->bootstrap.receipt||generation!=c->generation||serial!=c->serial||
    q->now_ms!=c->hostNow||s->view.origin_host_ms!=c->origin||q->argc!=6||
    memcmp(&q->entity,&c->owner,sizeof(c->owner))||memcmp(&key,&c->key,sizeof(key))||
    memcmp(&s->actor_animations,&c->actor,sizeof(c->actor))||
    session_map_start_serial(provider,q,current,token,0)!=serial||
    !MapSessionResources(s,early,map,l->base.map,presence)||
    !MapSessionResources(s,early,c->root,s->root_map,&c->presence))return none;
 v=R243MapMainBindings(c->r,s->animation_namespace_catalogs[0],map,c->bootstrap,l->input,
      l->base.current,l->base.context,presence,serial,selection,generation);
 if(!v.source||v.instance!=key.runtime||v.space!=key.catalog||v.program!=key.program||
    v.program!=s->actor_cache_program||v.program!=s->script_roots_program||
    v.program!=gsc_program_identity(s->program)||v.nodes!=key.nodes||v.definition!=key.definition||
    !v.command[0].index||!v.command[1].index)return none;
 if(claim)l->recordTaken=1;
 return v;
}
extern int R243MapPathCommand(GscRuntime*,const GscActorAnimationRequest*,
 int(*)(void*),void*,uint64_t,uint64_t,uint64_t,int);
extern int R243MapPathResume(GscRuntime*,const GscActorAnimationRequest*,
 int(*)(void*),void*,uint64_t,uint64_t,uint64_t,int,uint64_t,GscMapExecutionCertificate);
int MapSessionPathCommand(const GscActorAnimationRequest*q,int(*current)(void*),void*ctx,
 uint64_t serial,uint64_t selection,uint64_t frame,int source,int take,uint64_t selected){
 SessionMapActorAnimationLease*l=sessionMapValidation;
 const SessionMapControllerCall*c=sessionMapControllerCall;
 if(!l||!q||q!=&l->q||!l->borrowed||l->taken!=2||l->checking||l->initialSetTaken||
    (take!=0&&take!=1)||current!=session_map_validation_current||l->nonce!=(uintptr_t)ctx||
    !session_map_actor_animation_scope(l)||q->now_ms!=l->hostNow||
    (q->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL&&
     (sessionMapCommandActive!=l||!l->s->map_flagged_all_enabled||!l->s->actor_animation_end_enabled||
      !R243MapPathFlagged(l->borrowed,l->current,l->context))))return 0;
 if(c){
  if(selected!=frame||l->s!=c->s||l->r!=c->r||l->id!=c->id||l->hostNow!=c->hostNow||
     l->origin!=c->origin||c->generation!=frame||c->serial!=serial||
     memcmp(&q->entity,&c->owner,sizeof(c->owner))||
     c->key.runtime!=q->runtime_identity||c->key.catalog!=q->catalog_identity||
     !R243MapPathCommand(c->r,l->borrowed,l->current,l->context,serial,selection,frame,source))return 0;
 }else{
  GscSession*s=l->s;
  if(!s->r243_controller_enabled||!s->r237_frame_buckets_enabled||!s->actor_construct_complete||
     !s->actor_cache_ready||!s->script_roots_ready||s->actor_cache_program!=s->script_roots_program||
     !R243MapPathResume(l->r,l->borrowed,l->current,l->context,serial,selection,frame,source,
        selected,s->actor_bootstrap.map_certificate))return 0;
 }
 if(take)l->initialSetTaken=1;
 return 1;
}
/* An active scripted clip can wake the actor's note handler before the
 * next controller selection. Its ordinary receiver and operand checks
 * are already pinned by R232MapValidationData. Consume one command in
 * that same open VM frame. No locomotion MAIN or startup claim here. */
int MapSessionScriptedProne(const GscActorAnimationRequest*q,int(*current)(void*),void*ctx,
 uint64_t frame,int take){
 SessionMapActorAnimationLease*l=sessionMapValidation;
 GscR237FrameView v;
 if(!l||!q||!frame||q!=&l->q||!l->borrowed||l->taken!=2||l->checking||l->initialSetTaken||
    current!=session_map_validation_current||l->nonce!=(uintptr_t)ctx||(take!=0&&take!=1)||
    !session_map_actor_animation_scope(l)||q->now_ms!=l->hostNow||
    !l->s->actor_construct_complete||!l->s->r237_frame_buckets_enabled||!l->s->r243_controller_enabled||
    !gsc_runtime_r237_frame_view(l->r,&v)||!v.frame_open||v.frame_generation!=frame||
    v.host_now_ms!=l->now||v.vm_bucket_ms<0||v.vm_bucket_ms>l->now)return 0;
 switch(q->method){
  case GSC_ACTOR_ANIMATION_PRONE_NODES:case GSC_ACTOR_ANIMATION_ENTER_PRONE:
  case GSC_ACTOR_ANIMATION_EXIT_PRONE:case GSC_ACTOR_ANIMATION_UPDATE_PRONE:break;
  default:return 0;
 }
 if(take)l->initialSetTaken=1;
 return 1;
}
/* A combat interrupt runs inside the current animation invocation, before
 * the next controller visit. Only the consumed command can borrow the
 * associated session to validate the navigation graph. */
GscSession*MapSessionInterruptOwner(const GscActorAnimationRequest*q,
 int(*current)(void*),void*ctx,uint64_t id){
 SessionMapActorAnimationLease*l=sessionMapValidation;
 if(!l||!q||q!=&l->q||q->method!=GSC_ACTOR_INTERRUPT_POINT||l->id!=id||
    !l->borrowed||l->checking||l->taken!=2||!l->initialSetTaken||
    current!=session_map_validation_current||l->nonce!=(uintptr_t)ctx||
    q->now_ms!=l->hostNow||!session_map_actor_animation_scope(l))return NULL;
 return l->s;
}
extern int R243MapPathAim(GscRuntime*,const GscActorLookRequest*,
 int(*)(void*),void*,uint64_t,uint64_t,uint64_t,int,uint64_t,GscMapExecutionCertificate);
int MapSessionPathAim(const GscActorLookRequest*q,int(*current)(void*),void*ctx,
 uint64_t serial,uint64_t selection,uint64_t frame,int source,int take,uint64_t selected){
 SessionMapActorLookLease*l=sessionMapLookValidation;
 const SessionMapControllerCall*c=sessionMapControllerCall;
 GscSession*s;
 if(!l||!q||q!=&l->q||q->method!=GSC_ACTOR_LOOK_AIM_AT_POS||!l->borrowed||
    l->taken!=2||l->checking||l->committed||(take!=0&&take!=1)||
    current!=session_map_look_nodes_current||l->nonce!=(uintptr_t)ctx||
    !session_map_actor_look_scope(l)||q->now_ms!=l->hostNow)return 0;
 s=l->s;
 if(c){
  if(selected!=frame||s!=c->s||l->r!=c->r||l->id!=c->id||l->hostNow!=c->hostNow||
     l->origin!=c->origin||c->generation!=frame||c->serial!=serial||
     memcmp(&q->entity,&c->owner,sizeof(c->owner))||
     c->key.runtime!=q->runtime_identity||c->key.catalog!=q->catalog_identity)return 0;
 }else if(selected>=frame||!s->r243_controller_enabled||!s->r237_frame_buckets_enabled||
    !s->actor_construct_complete||!s->actor_cache_ready||!s->script_roots_ready||
    s->actor_cache_program!=s->script_roots_program)return 0;
 if(!R243MapPathAim(l->r,l->borrowed,l->current,l->context,serial,selection,frame,source,
    selected,s->actor_bootstrap.map_certificate))return 0;
 if(take)l->committed=1;
 return 1;
}
extern int R243MapPrediction(GscRuntime*,const GscActorMethodRequest*,
 int(*)(void*),void*,uint64_t,uint64_t,uint64_t,uint64_t,uint64_t,GscMapExecutionCertificate);
/* Stay inside the synchronous Actor invocation. The physical clock is
 * checked against host time here and against logical time in the VM. */
int64_t MapSessionPrediction(GscSession*s,uint64_t id,uint64_t early,GscEntityClock key,
 const GscActorMethodRequest*q,int(*current)(void*),void*ctx,
 uint64_t serial,uint64_t selection,uint64_t frame,uint64_t selected){
 const SessionActorMethodLease*l=s?s->actor_method_active:NULL;
 const SessionMapControllerCall*c=sessionMapControllerCall;
 if(!q||!l||l->session!=s||l->session_id!=id||!id||
    !gsc_session_actor_method_bound(s,q,current,ctx)||q->now_ms!=l->host_now||
    q->entity.epoch!=l->map.receipt||q->runtime_identity!=key.runtime||
    !s->map_actor_animations_enabled||!s->r243_controller_enabled||!s->r237_frame_buckets_enabled||
    !s->actor_construct_complete||!s->root_map_enabled||!key.program||!key.catalog||
    key.program!=s->actor_cache_program||key.program!=s->script_roots_program||
    !MapSessionResources(s,early,l->map,s->root_map,&s->actor_presence))return -1;
 if(c){
  if(selected!=frame||s!=c->s||l->runtime!=c->r||id!=c->id||l->host_now!=c->hostNow||
     l->origin!=c->origin||c->generation!=frame||c->serial!=serial||
     memcmp(&q->entity,&c->owner,sizeof(c->owner))||memcmp(&key,&c->key,sizeof(key))||
     !MapSessionResources(s,early,c->root,s->root_map,&c->presence))return -1;
 }else if(selected>=frame)return -1;
 return R243MapPrediction(l->runtime,l->input,l->vm_current,l->vm_context,key.catalog,
    serial,selection,frame,selected,s->actor_bootstrap.map_certificate)?l->origin:-1;
}
