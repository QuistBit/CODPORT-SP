/* Early metadata admission and a late, real map-owned item field provider.
 * Actor field delegation depends on actual bootstrap, never on this grant. */
static int session_declaration_items_current(GscSession*s){
 return s&&s->busy&&!s->abort_requested&&!s->view.error[0]&&s->declaration_items_enabled&&
  s->declaration_namespace_enabled&&s->animation_namespace_enabled&&!s->root_map_enabled&&
  !s->grenade_items_enabled&&!s->carbine_items_enabled&&session_animation_resources_current(s);
}
int gsc_session_select_declaration_items(GscSession*s,const GscEntityFieldHost*input,char*error,size_t cap){
 GscEntityFieldHost copy;
 if(!s||!input||(cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||
    session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 copy=*input;if(!session_enter(s,error,cap))return 0;
 if(s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||s->declaration_items_enabled||
    s->grenade_items_enabled||s->carbine_items_enabled||s->composed_map_items_enabled||
    !s->declaration_namespace_enabled||!s->animation_namespace_enabled||s->root_map_enabled||
    !s->execution_extensions||!s->state_enabled||!s->scalar_switch_enabled||!s->names_enabled||
    !s->entities_enabled||!s->entities.spawn||!s->entities.spawn_with_flags||
    !copy.classify||!copy.read||!copy.write)
  return session_leave_rejected(s,"item calls require idle independent declaration Session and real providers",error,cap);
 if(!session_animation_resources_current(s)||s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||
    s->declaration_items_enabled||memcmp(input,&copy,sizeof(copy)))
  return session_leave_rejected(s,"item declaration owner or provider retired",error,cap);
 s->grenade_item_fields=copy;s->declaration_items_enabled=1;s->busy=0;return 1;
}
typedef struct {uint64_t id;int now,actor;GscRuntime*runtime;GscEntityFieldHost host;GscMapExecutionCertificate map;}SessionDeclarationItemLease;
static SessionDeclarationItemLease session_declaration_item_lease(GscSession*s){
 SessionDeclarationItemLease l;l.id=s->view.session_id;l.now=s->view.logical_ms;l.actor=s->actor_bootstrap_enabled;
 l.runtime=s->runtime;l.host=s->grenade_item_fields;l.map=s->animation_namespace_map;return l;
}
static int session_declaration_item_scope(GscSession*s,const SessionDeclarationItemLease*l){
 return s&&s->busy&&!s->abort_requested&&!s->view.error[0]&&s->declaration_items_enabled&&
  l->id&&s->view.session_id==l->id&&s->view.logical_ms==l->now&&s->runtime==l->runtime&&l->runtime&&
  s->actor_bootstrap_enabled==l->actor&&!memcmp(&s->grenade_item_fields,&l->host,sizeof(l->host))&&
  !memcmp(&s->animation_namespace_map,&l->map,sizeof(l->map))&&
  (s->view.state==GSC_SESSION_RUNNING||(l->actor&&s->view.state==GSC_SESSION_PREPARED&&s->actor_construct_running&&s->actor_bootstrap_running));
}
static int session_declaration_item_current(GscSession*s,const SessionDeclarationItemLease*l){
 return session_declaration_item_scope(s,l)&&session_declaration_items_current(s)&&session_declaration_item_scope(s,l);
}
static int session_declaration_item_classify(void*u,const GscEntityRef*input,const char*name,char*error,size_t cap){
 GscSession*s=u;SessionDeclarationItemLease l;GscEntityRef ref;char field[128];int result;
 if(!s||!input||!name)return -1;l=session_declaration_item_lease(s);ref=*input;
 if(!session_actor_name(name,field)||!session_declaration_item_current(s,&l))return -1;
 result=session_map_item_count(field)?session_grenade_item_classify(s,&ref,field,error,cap):
  l.actor?session_actor_classify(s,&ref,field,error,cap):0;
 return session_declaration_item_current(s,&l)&&!memcmp(input,&ref,sizeof(ref))&&!memcmp(name,field,strlen(field)+1)?result:-1;
}
static int session_declaration_item_read(void*u,const GscEntityRef*input,const char*name,GscStringCastValue*out,char*error,size_t cap){
 GscSession*s=u;SessionDeclarationItemLease l;GscEntityRef ref;GscStringCastValue result;char field[128];int ok;
 if(!s||!input||!name||!out)return 0;l=session_declaration_item_lease(s);ref=*input;memset(&result,0,sizeof(result));
 if(!session_actor_name(name,field)||!session_declaration_item_current(s,&l))return 0;
 ok=session_map_item_count(field)?session_grenade_item_read(s,&ref,field,&result,error,cap):
  l.actor?session_actor_read(s,&ref,field,&result,error,cap):0;
 if(ok!=1||!session_declaration_item_current(s,&l)||memcmp(input,&ref,sizeof(ref))||memcmp(name,field,strlen(field)+1))return 0;
 *out=result;return 1;
}
static int session_declaration_item_read_reference(void *user,const GscEntityRef *ref,
    const char *name,GscEntityRef *out,char *error,size_t cap) {
    GscSession *s=user;
    SessionDeclarationItemLease lease;
    GscEntityRef result;

    if(!s || !ref || !name || !out || session_map_item_count(name))return 0;
    lease=session_declaration_item_lease(s);
    if(!lease.actor || !session_declaration_item_current(s,&lease) ||
       !session_actor_read_reference(s,ref,name,&result,error,cap) ||
       !session_declaration_item_current(s,&lease))return 0;
    *out=result;
    return 1;
}
static int session_declaration_item_write_reference(void *user,const GscEntityRef *ref,
    const char *name,const GscEntityRef *target,char *error,size_t cap) {
    GscSession *s=user;
    SessionDeclarationItemLease lease;
    if(!s || !ref || !name || !target || session_map_item_count(name))return 0;
    lease=session_declaration_item_lease(s);
    return lease.actor && session_declaration_item_current(s,&lease) &&
           session_actor_write_reference(s,ref,name,target,error,cap) &&
           session_declaration_item_current(s,&lease);
}
static int session_declaration_item_write(void*u,const GscEntityRef*input,const char*name,const GscStringCastValue*value,char*error,size_t cap){
 GscSession*s=u;SessionDeclarationItemLease l;GscEntityRef ref;char field[128];int ok;
 if(!s||!input||!name||!value)return 0;l=session_declaration_item_lease(s);ref=*input;
 if(!session_actor_name(name,field)||!session_declaration_item_current(s,&l))return 0;
 ok=session_map_item_count(field)?session_grenade_item_write(s,&ref,field,value,error,cap):
  l.actor?session_actor_write(s,&ref,field,value,error,cap):0;
 return ok==1&&session_declaration_item_current(s,&l)&&!memcmp(input,&ref,sizeof(ref))&&!memcmp(name,field,strlen(field)+1);
}
