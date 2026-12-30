/* A map interrupt can borrow the read-only graph while its GSC thread
 * is inside the native call. The Session remains busy. Only this
 * receiver, request nonce, host tick and graph can be used. */
static int session_interrupt_route_owner(GscSession*s,uint64_t id,const GscEntityRef*row){
 const SessionMapActorAnimationLease*l=sessionMapValidation;
 if(s&&s->actor_graph_query==4){
  const SessionActorMethodLease*m=s->actor_method_active;
  return id&&m&&m->session==s&&m->session_id==id&&!m->checking&&
     s->actor_graph_serial==(uint64_t)(uintptr_t)&m->forwarded&&
     !s->actor_graph_cancelled&&!s->actor_bootstrap_running&&!s->actor_construct_running&&
     !s->node_script_map_busy&&!s->node_program_busy&&
     (!s->node_program_enabled||s->node_program_admitted)&&m->host_now==s->actor_graph_host&&
     m->forwarded.method==GSC_ACTOR_CANT_ATTACK_FROM_COVER&&!m->forwarded.initializing&&
     !m->forwarded.invalid_operands&&session_actor_method_scope(m)&&
     session_actor_ref_same(&m->forwarded.entity,row)&&session_actor_ref_same(row,&s->actor_graph_row);
 }
 return s&&id&&l&&l->nonce&&l->nonce==s->actor_graph_serial&&
    s->actor_graph_query==3&&!s->actor_graph_cancelled&&!s->actor_bootstrap_running&&
    !s->actor_construct_running&&s->actor_graph_host==l->hostNow&&
    MapSessionInterruptOwner(&l->q,session_map_validation_current,(void*)l->nonce,id)==s&&
    session_actor_ref_same(&l->q.entity,row)&&session_actor_ref_same(row,&s->actor_graph_row);
}
int MapSessionInterruptGraphRow(GscSession*s,uint64_t id,uint64_t receipt,int now,GscEntityRef*row){
 if(!s||!row||!receipt||s->node_graph_pin!=receipt||s->node_graph_pin_id!=id||
    s->node_graph_receipt!=receipt||s->node_graph_id!=id||!s->node_graph_retire||
    s->actor_graph_host!=now||!s->node_scripts_enabled||s->node_script_phase!=3||
    !session_interrupt_route_owner(s,id,&s->actor_graph_row)||
    s->actor_graph_program!=gsc_runtime_program_identity(s->runtime))return 0;
 *row=s->actor_graph_row;return 1;
}
int MapSessionInterruptGraphBegin(GscSession*s,uint64_t id,uint64_t receipt,
 const GscActorAnimationRequest*q,int(*current)(void*),void*ctx){
 const SessionMapActorAnimationLease*l=sessionMapValidation;
 if(!s||!q||!receipt||!l||!l->nonce||MapSessionInterruptOwner(q,current,ctx,id)!=s||
    s->actor_graph_query||s->actor_graph_check_busy||s->actor_graph_cancelled||
    s->node_graph_pin||s->node_graph_pin_id||s->actor_bootstrap_running||s->actor_construct_running||
    s->node_graph_id!=id||s->node_graph_receipt!=receipt||!s->node_graph_retire||
    !s->node_scripts_enabled||s->node_script_phase!=3||!s->program||
    !gsc_runtime_program_identity(s->runtime))return 0;
 s->actor_graph_query=3;s->actor_graph_row=q->entity;s->actor_graph_host=q->now_ms;
 s->actor_graph_serial=l->nonce;s->actor_graph_program=gsc_runtime_program_identity(s->runtime);
 s->node_graph_pin=receipt;s->node_graph_pin_id=id;
 return 1;
}
/* 58E10 can call 52270 from the same live Actor method. Pin only the
 * forwarded request, and only for this synchronous route read. */
int MapSessionCoverGraphBegin(GscSession*s,uint64_t id,uint64_t receipt,const GscActorMethodRequest*q){
 if(!s||!q||!session_method_graph_bound(s,id,receipt,q,s->node_graph_retire,GSC_ACTOR_CANT_ATTACK_FROM_COVER)||
    s->actor_graph_check_busy||s->actor_graph_cancelled||s->actor_bootstrap_running||s->actor_construct_running||
    !gsc_runtime_program_identity(s->runtime))return 0;
 s->actor_graph_query=4;s->actor_graph_row=q->entity;s->actor_graph_host=q->now_ms;
 s->actor_graph_serial=(uint64_t)(uintptr_t)q;s->actor_graph_program=gsc_runtime_program_identity(s->runtime);
 s->node_graph_pin=receipt;s->node_graph_pin_id=id;
 return 1;
}
int MapSessionInterruptGraphEnd(GscSession*s,uint64_t id,uint64_t receipt,const GscEntityRef*row){
 GscEntityRef owned;
 int valid;
 if(!s||(s->actor_graph_query!=3&&s->actor_graph_query!=4)||!receipt||s->node_graph_pin!=receipt||
    s->node_graph_pin_id!=id||s->actor_graph_check_busy)return 0;
 valid=row&&MapSessionInterruptGraphRow(s,id,receipt,s->actor_graph_host,&owned)&&
    session_actor_ref_same(&owned,row);
 s->actor_graph_query=s->actor_graph_host=s->actor_graph_cancelled=0;
 s->actor_graph_serial=s->actor_graph_program=s->node_graph_pin=s->node_graph_pin_id=0;
 memset(&s->actor_graph_row,0,sizeof(s->actor_graph_row));
 return valid;
}
/* Exact stack-facade service, independent node map/cache/resource authority.
 * busy stays set for the entire operation; the old generic graph APIs refuse. */
/* The two scopes share only a read-only graph pin. The placed scope
 * still requires the live startup facade at logical zero. The dynamic scope
 * requires the certificate already issued by the actual aitype return. */
static int session_actor_graph_scope(GscSession*s,uint64_t id,const GscEntityRef*row){
 GscEntityRef source;
 if(s->actor_graph_query==3||s->actor_graph_query==4)return session_interrupt_route_owner(s,id,row);
 if(s->actor_graph_query==1)return s->actor_bootstrap_running&&!s->actor_construct_running&&!s->view.logical_ms;
 if(s->actor_graph_query!=2||s->actor_bootstrap_running||s->actor_construct_running||
    !s->actor_graph_serial||s->actor_graph_cancelled||!s->actor_graph_program)return 0;
 source=s->actor_graph_source;
 return s->view.last_host_ms==s->actor_graph_host&&
    gsc_session_running_at(s,id,s->view.logical_ms,s->actor_graph_host)&&
    gsc_session_spawn_issued_owner_program(s,id,&source,row,s->actor_graph_serial)==s->actor_graph_program;
}
int gsc_session_actor_graph_current(GscSession*s,uint64_t id,uint64_t receipt,const GscEntityRef*row){
 GscRuntime*r;GscProgram*p;int ok;
 if(!s||!row||session_animation_namespace_private(s,row,sizeof(*row))||!id||!receipt||
    !s->busy||!session_actor_graph_scope(s,id,row)||
    s->abort_requested||s->view.error[0]||s->view.state!=GSC_SESSION_RUNNING||
    id!=s->view.session_id||id!=s->node_graph_id||receipt!=s->node_graph_receipt||
    s->node_graph_pin!=receipt||s->node_graph_pin_id!=id||!s->node_graph_retire||
    !s->node_scripts_enabled||s->node_script_phase!=3||!s->runtime||!s->program||
    !session_actor_ref_same(row,&s->actor_graph_row)||
    s->actor_graph_program!=gsc_runtime_program_identity(s->runtime))return 0;
 if(s->actor_graph_check_busy){s->abort_requested=1;session_terminal(s,"placed graph owner check reentered");return 0;}
 r=s->runtime;p=s->program;s->actor_graph_check_busy=1;
 ok=session_actor_map_current(s)&&session_actor_program_current(s)&&session_node_scripts_current(s);
 s->actor_graph_check_busy=0;
 return ok&&!s->abort_requested&&!s->view.error[0]&&s->runtime==r&&s->program==p&&
  s->busy&&session_actor_graph_scope(s,id,row)&&s->view.state==GSC_SESSION_RUNNING&&
  id==s->view.session_id&&id==s->node_graph_id&&receipt==s->node_graph_receipt&&
  s->node_graph_pin==receipt&&s->node_graph_pin_id==id&&session_actor_ref_same(row,&s->actor_graph_row)&&
  s->actor_graph_program==gsc_runtime_program_identity(r)&&!gsc_runtime_error(r)[0];
}
int gsc_session_actor_graph_map_matches(GscSession*s,uint64_t id,uint64_t receipt,const GscEntityRef*row,const GscMapExecutionCertificate*map){
 GscMapExecutionCertificate copy;
 if(!s||!map||session_animation_namespace_private(s,map,sizeof(*map)))return 0;copy=*map;
 return copy.receipt==s->node_script_selection.map_certificate.receipt&&copy.current==s->node_script_selection.map_certificate.current&&
  gsc_session_actor_graph_current(s,id,receipt,row);
}
int gsc_session_actor_graph_script_current(GscSession*s,uint64_t id,uint64_t receipt,const GscEntityRef*row,GscNodeScriptRef ref){
 return gsc_session_actor_graph_current(s,id,receipt,row)&&gsc_runtime_node_script_current(s->runtime,ref)&&
  gsc_session_actor_graph_current(s,id,receipt,row);
}
static int session_actor_node_target(void*context,const GscEntityRef*input,const char*name,GscActorBootstrapNodeTarget*out,char*error,size_t cap){
 SessionActorBootstrapLease*l=context;GscSession*s;GscEntityRef row,owned;GscActorBootstrapNodeTarget value,reply;
 char text[128],expected[128],original[128];uint64_t receipt;int ok,called=0,finished;
 if(!session_actor_scope(l,1))return 0;s=l->session;
 if(!input||!name||!out||!session_actor_external(l,input,sizeof(*input))||!session_actor_external(l,name,128)||
    !session_actor_external(l,out,sizeof(*out))||!session_actor_external(l,error,cap)||
    session_actor_overlap(out,sizeof(*out),input,sizeof(*input))||session_actor_overlap(out,sizeof(*out),name,128)||
    session_actor_overlap(out,sizeof(*out),error,cap)||session_actor_overlap(error,cap,input,sizeof(*input))||
    session_actor_overlap(error,cap,name,128))return session_actor_bad_service(l,NULL,0,"placed node query aliases private or borrowed storage");
 if(!l->split||l->construct_only||l->failed||l->service_busy||!l->hooks_returned||!l->prepared||l->prepared>l->constructed||
    (!s->actor_bootstrap.node_target||!s->actor_bootstrap.node_target_end)||s->node_graph_pin||s->actor_graph_query||!session_actor_name(name,text))
  return session_actor_bad_service(l,error,cap,"placed node query outside returned split row");
 row=*input;owned=row;memcpy(expected,text,sizeof(text));
 if(!session_actor_ref_same(&row,&l->constructed_entries[l->prepared-1].entity))return session_actor_bad_service(l,error,cap,"placed node query row changed");
 receipt=s->node_graph_receipt;if(!receipt||s->node_graph_id!=l->id)return session_actor_bad_service(l,error,cap,"placed target requires this Session's published graph");
 l->service_busy=1;s->node_graph_pin=receipt;s->node_graph_pin_id=l->id;
 s->actor_graph_query=1;s->actor_graph_row=row;s->actor_graph_program=gsc_runtime_program_identity(l->runtime);
 memset(&reply,0,sizeof(reply));
 ok=gsc_session_actor_graph_current(s,l->id,receipt,&row)&&
  (called=1,s->actor_bootstrap.node_target(s->actor_bootstrap.user,s,l->id,receipt,&row,text,&reply))==1;
 memcpy(&value,&reply,sizeof(value));
 ok=ok&&
  !memcmp(text,expected,sizeof(text))&&session_actor_name(name,original)&&!memcmp(original,expected,sizeof(original))&&session_actor_scope(l,1)&&
  gsc_session_actor_graph_current(s,l->id,receipt,&row)&&session_actor_ref_same(&row,input)&&
  !memcmp(&value,&reply,sizeof(value));
 /* This paired finish invokes NO callbacks. GAME retains its busy/cancelled
  * operation through the preceding map/program/cache checks. No authority
  * callback may follow finish and precede copying the owned DATA result. */
 finished=called?s->actor_bootstrap.node_target_end(s->actor_bootstrap.user,s,l->id,receipt,&owned,ok):0;
 ok=ok&&finished==1&&!memcmp(&value,&reply,sizeof(value))&&session_actor_ref_same(&owned,&row)&&
  !memcmp(text,expected,sizeof(text))&&!s->abort_requested&&!s->view.error[0]&&s->runtime==l->runtime&&
  s->view.session_id==l->id&&s->actor_graph_query&&s->busy&&s->actor_bootstrap_running;
 s->actor_graph_query=0;s->actor_graph_program=0;memset(&s->actor_graph_row,0,sizeof(s->actor_graph_row));
 s->node_graph_pin=s->node_graph_pin_id=0;l->service_busy=0;
 if(!ok||(value.status!=1&&value.status!=2))return session_actor_bad_service(l,error,cap,"placed graph target owner retired or query failed");
 *out=value;return 1;
}

/* No scheduler entry, no graph mutation or new owner grant. GAME supplies
 * this pair at bootstrap admission. It is not a script-selected callback. */
int gsc_session_spawn_node_target(GscSession*s,uint64_t id,const GscEntityRef*source,
 const GscEntityRef*owner,uint64_t serial,int host,const char*name,GscActorBootstrapNodeTarget*out){
 GscEntityRef src,row,owned;GscActorBootstrapNodeTarget value={0},reply={0};GscRuntime*runtime;
 char text[128],expected[128],original[128];uint64_t receipt,program;
 int called=0,ok,finished;
 if(!s)return 0;
 if(s->actor_graph_query==2){s->actor_graph_cancelled=1;return 0;}
 if(!source||!owner||!serial||host<0||!name||!out||
    !gsc_session_spawn_entry_storage_separate(s,source,sizeof(*source))||
    !gsc_session_spawn_entry_storage_separate(s,owner,sizeof(*owner))||
    !gsc_session_spawn_entry_storage_separate(s,name,128)||
    !gsc_session_spawn_entry_storage_separate(s,out,sizeof(*out))||
    session_actor_overlap(out,sizeof(*out),source,sizeof(*source))||
    session_actor_overlap(out,sizeof(*out),owner,sizeof(*owner))||
    session_actor_overlap(out,sizeof(*out),name,128))return 0;
 src=*source;row=*owner;owned=row;
 if(!s->actor_bootstrap_enabled||s->actor_bootstrap_running||s->actor_construct_running||
    !s->actor_bootstrap.spawn_target||!s->actor_bootstrap.spawn_target_end||
    s->node_graph_pin||s->actor_graph_query||s->actor_graph_check_busy||
    !(receipt=s->node_graph_receipt)||s->node_graph_id!=id||!s->node_graph_retire||
    s->view.last_host_ms!=host||!gsc_session_running_at(s,id,s->view.logical_ms,host)||
    !(program=gsc_session_spawn_issued_owner_program(s,id,&src,&row,serial))||
    !session_actor_name(name,text))return 0;
 runtime=s->runtime;memcpy(expected,text,sizeof(text));
 s->node_graph_pin=receipt;s->node_graph_pin_id=id;
 s->actor_graph_query=2;s->actor_graph_row=row;s->actor_graph_program=program;
 s->actor_graph_source=src;s->actor_graph_serial=serial;s->actor_graph_host=host;s->actor_graph_cancelled=0;
 ok=gsc_session_actor_graph_current(s,id,receipt,&row)&&
    (called=1,s->actor_bootstrap.spawn_target(s,id,receipt,&row,text,&reply))==1;
 /* The provider never receives the owned copy. Verify its borrowed
  * value through all later validation and the paired cancellation. */
 memcpy(&value,&reply,sizeof(value));
 ok=ok&&
    (value.status==1||value.status==2)&&gsc_session_actor_graph_current(s,id,receipt,&row)&&
    !memcmp(&value,&reply,sizeof(value))&&
    !memcmp(text,expected,sizeof(text))&&session_actor_name(name,original)&&!memcmp(original,expected,sizeof(original))&&
    session_actor_ref_same(&row,&owned)&&session_actor_ref_same(&row,owner)&&session_actor_ref_same(&src,source);
 /* End receives the original identity even when a borrowed argument was
  * mutated. Only pure checks follow the final GAME cancellation fence. */
 finished=called?s->actor_bootstrap.spawn_target_end(s,id,receipt,&owned,ok):0;
 ok=ok&&finished==1&&!memcmp(&value,&reply,sizeof(value))&&!s->abort_requested&&!s->view.error[0]&&s->runtime==runtime&&s->busy&&
    s->node_graph_pin==receipt&&s->node_graph_pin_id==id&&s->node_graph_receipt==receipt&&
    s->node_graph_id==id&&session_actor_ref_same(&owned,&row)&&session_actor_ref_same(&row,owner)&&
    session_actor_ref_same(&src,source)&&!memcmp(text,expected,sizeof(text))&&
    session_actor_name(name,original)&&!memcmp(original,expected,sizeof(original))&&
    session_actor_graph_scope(s,id,&row);
 s->actor_graph_query=s->actor_graph_host=s->actor_graph_cancelled=0;
 s->actor_graph_serial=s->actor_graph_program=s->node_graph_pin=s->node_graph_pin_id=0;
 memset(&s->actor_graph_row,0,sizeof(s->actor_graph_row));memset(&s->actor_graph_source,0,sizeof(s->actor_graph_source));
 if(!ok)return 0;
 *out=value;return 1;
}
