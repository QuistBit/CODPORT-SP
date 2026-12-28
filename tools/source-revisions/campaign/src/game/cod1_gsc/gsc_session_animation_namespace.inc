/* R211 exactly three copied catalogs and one genuine GAME bank certificate.
 * No query/effect provider, native ID, or borrowed catalog is published. */
static int session_animation_namespace_overlap(const void *a,size_t na,
    const void *b,size_t nb) {
    uintptr_t x=(uintptr_t)a,y=(uintptr_t)b;
    return a&&b&&na&&nb&&(x<=y?y-x<na:x-y<nb);
}
static int session_map_validation_private(const void*,size_t);
static int session_animation_namespace_private(const GscSession *s,
    const void *p,size_t n) {
    return s&&(gsc_bound_map_overlap(s->boundMap,p,n)||session_map_validation_private(p,n)||r243_critical_session_private(p,n)||r243_command_session_private(p,n)||r243_move_delta_session_private(p,n)||r243_actor_float_session_private(p,n)||r243_stance_session_private(p,n)||r243_animtime_session_private(p,n)||session_animation_namespace_overlap(p,n,s,sizeof(*s))||session_source_private(s,p,n)||session_source_look_private(s,p,n)||
        session_animation_namespace_overlap(p,n,s->turret_program_bytes[0],s->turret_program_sizes[0])||
        session_animation_namespace_overlap(p,n,s->turret_program_bytes[1],s->turret_program_sizes[1])||
        session_animation_namespace_overlap(p,n,s->turret_program_bytes[2],s->turret_program_sizes[2])||
        session_animation_namespace_overlap(p,n,s->turret_program_bytes[3],s->turret_program_sizes[3]));
}
#include "../../qcommon/cod1_program_controls.h"
static int session_animation_namespace_call(GscSession *s,
    const GscMapExecutionCertificate *input,GscDeveloperAfterProgram after,cod1ProgramValues_t *values) {
    GscMapExecutionCertificate copy;GscRuntime *runtime;uint64_t id;
    int state,now,ok;
    if(!s||!s->busy||s->abort_requested||s->view.error[0]||!input)return 0;
    if(s->animation_namespace_map_busy) {
        s->abort_requested=1;session_terminal(s,"animation namespace certificate reentered");return 0;
    }
    copy=*input;if(!copy.receipt||!copy.current)return 0;
    runtime=s->runtime;id=s->view.session_id;state=s->view.state;now=s->view.logical_ms;
    s->animation_namespace_map_busy=1;
    ok=-1;
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    /* Both certificates retain their busy and post-call fences. No provider
     * can run between a successful native reply and the local VM binding
     * check below. A foreign provider receives only its ordinary arguments. */
    if(values){
        extern int G_Cod1NamespaceProgramValues(const GscSession *,uint64_t,
            GscMapExecutionCertificate,GscMapExecutionCertificate,cod1ProgramValues_t *);
        extern int G_Cod1NamespaceDeveloperValues(const GscSession *,uint64_t,
            GscMapExecutionCertificate,GscMapExecutionCertificate,GscDeveloperAfterProgram,const cod1ProgramValues_t *);
        if(!after&&input==&s->animation_namespace_map&&state==GSC_SESSION_RUNNING&&
           s->developer_selected&&s->map_developer_selected&&!s->turret_program_enabled)
            ok=G_Cod1NamespaceProgramValues(s,id,copy,s->developer.certificate,values);
        else if(after&&input==&s->developer.certificate&&values->bytes==sizeof(*values))
            ok=G_Cod1NamespaceDeveloperValues(s,id,s->animation_namespace_map,copy,after,values);
    }
#else
    (void)values;
#endif
    if(ok<0)ok=after?after(copy.receipt,s->animation_namespace_map.receipt,id):copy.current(copy.receipt);
    s->animation_namespace_map_busy=0;
    return ok==1&&s->busy&&!s->abort_requested&&!s->view.error[0]&&
        s->runtime==runtime&&s->view.session_id==id&&s->view.state==state&&
        s->view.logical_ms==now&&input->receipt==copy.receipt&&input->current==copy.current;
}
static int session_animation_namespace_certificate(GscSession *s,
    const GscMapExecutionCertificate *input) {
    return session_animation_namespace_call(s,input,NULL,NULL);
}
static int session_animation_namespace_map_read(GscSession *s,cod1ProgramValues_t *values) {
    int n;
    if(!s)return 0;
    if(!s->animation_namespace_enabled)return 1;
    if(s->required_declarations_enabled&&!s->map_animation_names.count)
        return !s->runtime&&s->view.state==GSC_SESSION_EMPTY&&
            session_animation_namespace_certificate(s,&s->animation_namespace_map);
    for(n=0;n<(s->map_animation_names.count?(int)s->map_animation_names.count:s->training_rigs?4:s->turret_animations_enabled?2:3);n++)if(!s->animation_namespace_catalogs[n])return 0;
    if(s->turret_program_enabled){
        if(!session_turret_program_current(s))return 0;
        if(!s->turret_program_admitted)return !s->runtime&&
            (s->view.state==GSC_SESSION_EMPTY||s->view.state==GSC_SESSION_COMPILED);
    }
    return session_animation_namespace_call(s,&s->animation_namespace_map,NULL,values);
}
static int session_animation_namespace_map_current(GscSession *s) {
    return session_animation_namespace_map_read(s,NULL);
}
/* Keep the program check FIRST. A bad developer token, a retired module
 * or a dormant frame must not hide a namespace error. In a running map
 * with an enabled namespace, success above required the actual certificate
 * and its complete post-callback fence. No other callback can intervene. */
extern GscDeveloperAfterProgram gsc_runtime_namespace_developer(const GscRuntime *r,
    const GscProgram *program,const void *session,int (*validate)(void *,const GscEntityRef *),
    const GscMapExecutionCertificate *map,const GscMapExecutionCertificate *animation,
    const GscMapExecutionCertificate *developer);
static int session_animation_resources_current(GscSession *s) {
    GscDeveloperAfterProgram after=NULL;
    cod1ProgramValues_t live={0};
    if(!session_start_origin_map_current(s)||!session_animation_namespace_map_read(s,&live))return 0;
    if(!s->developer_selected||(s->turret_program_enabled&&!s->turret_program_admitted))return 1;
    if(s->view.state==GSC_SESSION_RUNNING&&s->view.session_id&&s->runtime&&
       s->entities_enabled&&!s->turret_program_enabled&&s->actor_program_enabled&&
       s->map_actor_program_enabled&&s->actor_bootstrap_enabled&&s->map_developer_selected&&
       s->animation_namespace_enabled&&s->map_animation_names.count&&s->root_map_enabled&&
       s->root_map.current==s->animation_namespace_map.current&&
       s->root_map.receipt==s->animation_namespace_map.receipt)
        after=gsc_runtime_namespace_developer(s->runtime,s->program,s,session_entity_validate,
            &s->actor_bootstrap.map_certificate,&s->animation_namespace_map,&s->developer.certificate);
    return session_animation_namespace_call(s,&s->developer.certificate,after,&live);
}
static void session_animation_namespace_destroy(GscSession *s) {
    int n;
    if(!s)return;
    for(n=0;n<GSC_MAP_ANIMATION_CATALOGS;n++) {
        gsc_animation_catalog_free(s->animation_namespace_catalogs[n]);
        s->animation_namespace_catalogs[n]=NULL;
    }
    memset(&s->animation_namespace_map,0,sizeof(s->animation_namespace_map));
    s->animation_namespace_enabled=s->declaration_namespace_enabled=0;memset(&s->map_animation_names,0,sizeof(s->map_animation_names));
    s->required_declarations_enabled=s->linked_map_declarations_enabled=0;memset(&s->required_declaration_provider,0,sizeof(s->required_declaration_provider));
    for(n=0;n<4;n++){GSC_SESSION_FREE(s->turret_program_bytes[n]);s->turret_program_bytes[n]=NULL;s->turret_program_sizes[n]=0;}
    memset(&s->entity_tree,0,sizeof(s->entity_tree));
    s->training_rigs=0;memset(&s->training_rig_map,0,sizeof(s->training_rig_map));
    s->turret_program_enabled=0;
}
int gsc_session_select_r211_animation_namespace(GscSession *s,
    const GscSessionAnimationNamespaceSelection *input,char *error,size_t cap) {
    static const char *const names[3]={"generic_human",
        "animation_rig_gear_trainingjump","animation_rig_wire_trainingjump"};
    GscSessionAnimationNamespaceSelection copy;
    GscAnimationCatalog *catalogs[3]={NULL,NULL,NULL};
    char why[GSC_SESSION_ERROR_CAP];void *bytes=NULL;int n,ok=0;
    if((cap&&!error)||session_animation_namespace_private(s,error,cap)||
       session_animation_namespace_private(s,input,sizeof(*input))||
       session_animation_namespace_overlap(error,cap,input,sizeof(*input)))return 0;
    if(!s||!input)return session_reject(error,cap,"animation namespace requires Session and catalog inputs");
    memcpy(&copy,input,sizeof(copy));
    for(n=0;n<3;n++) {
        if(session_animation_namespace_private(s,copy.catalogs[n].atr_bytes,copy.catalogs[n].atr_size)||
           session_animation_namespace_overlap(error,cap,copy.catalogs[n].atr_bytes,copy.catalogs[n].atr_size)||
           session_animation_namespace_overlap(input,sizeof(*input),copy.catalogs[n].atr_bytes,copy.catalogs[n].atr_size))return 0;
    }
    if(!session_enter(s,error,cap))return 0;
    if(!s->host.enabled||!s->dynamic_randomfloat_enabled||s->view.state!=GSC_SESSION_EMPTY||
       s->program||s->runtime||s->animation_namespace_enabled||s->start_origin_enabled)
        return session_leave_rejected(s,"animation namespace requires idle EMPTY mode40 and exclusive immutable selection",error,cap);
    if(!copy.map_certificate.receipt||!copy.map_certificate.current)
        return session_leave_rejected(s,"animation namespace requires genuine map certificate",error,cap);
    for(n=0;n<3;n++)if(!copy.catalogs[n].atr_bytes||!copy.catalogs[n].atr_size||
       copy.catalogs[n].atr_size>GSC_SESSION_MAX_SOURCE)
        return session_leave_rejected(s,"animation namespace requires three bounded ATR byte inputs",error,cap);
    why[0]=0;
    for(n=0;n<3;n++) {
        bytes=GSC_SESSION_MALLOC(copy.catalogs[n].atr_size);
        if(!bytes)goto done;
        memcpy(bytes,copy.catalogs[n].atr_bytes,copy.catalogs[n].atr_size);
        catalogs[n]=gsc_animation_catalog_parse(names[n],bytes,copy.catalogs[n].atr_size,why,sizeof(why));
        GSC_SESSION_FREE(bytes);bytes=NULL;
        if(!catalogs[n]||!gsc_animation_catalog_count(catalogs[n]))goto done;
    }
    /* All payloads and descriptor fields are owned before the first external
     * callback. The provider is a real GAME receipt, never a Session pointer. */
    if(!session_animation_namespace_certificate(s,&copy.map_certificate)||
       s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||
       s->animation_namespace_enabled||s->start_origin_enabled||
       memcmp(input,&copy,sizeof(copy)))goto done;
    for(n=0;n<3;n++) {
        s->animation_namespace_catalogs[n]=catalogs[n];catalogs[n]=NULL;
    }
    s->animation_namespace_map=copy.map_certificate;
    s->animation_namespace_enabled=1;ok=1;
done:
    GSC_SESSION_FREE(bytes);
    for(n=0;n<3;n++)gsc_animation_catalog_free(catalogs[n]);
    s->busy=0;
    if(!ok)return session_reject(error,cap,why[0]?why:"animation namespace selection refused");
    return 1;
}

/* The two extra declarations come from the winning VFS before spawning.
 * Exact mounted ATR bytes must match again after real clip intake. */
int gsc_session_training_rigs(GscSession *s,const GscSessionAnimationNamespaceSelection *input,int admit,char *error,size_t cap){
 static const char *const names[2]={"animation_rig_gear_trainingjump","animation_rig_wire_trainingjump"};
 unsigned char *bytes[2]={NULL,NULL};GscAnimationCatalog *parsed[2]={NULL,NULL};
 GscSessionAnimationNamespaceSelection copy;int i,ok=0;
 if(!s||!input||(cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||
    session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 copy=*input;
 for(i=0;i<3;i++){
  const void *p=copy.catalogs[i].atr_bytes;size_t n=copy.catalogs[i].atr_size;
  if(!p||!n||n>GSC_SESSION_MAX_SOURCE||session_animation_namespace_private(s,p,n)||
     session_animation_namespace_overlap(input,sizeof(*input),p,n)||session_animation_namespace_overlap(error,cap,p,n))return 0;
 }
 if(!session_enter(s,error,cap))return 0;
 if(!s->turret_program_enabled||s->runtime||copy.catalogs[0].atr_size!=s->turret_program_sizes[0]||
    memcmp(copy.catalogs[0].atr_bytes,s->turret_program_bytes[0],s->turret_program_sizes[0])||
    !session_turret_program_current(s))goto done;
 if(admit){
  if(!s->training_rigs||s->view.state!=GSC_SESSION_COMPILED||!s->turret_program_admitted||
     s->training_rig_map.receipt||!session_animation_namespace_certificate(s,&copy.map_certificate))goto done;
  for(i=0;i<2;i++)if(copy.catalogs[i+1].atr_size!=s->turret_program_sizes[i+2]||
    memcmp(copy.catalogs[i+1].atr_bytes,s->turret_program_bytes[i+2],s->turret_program_sizes[i+2]))goto done;
  if(memcmp(input,&copy,sizeof(copy)))goto done;
  s->training_rig_map=copy.map_certificate;
 }else{
  if(s->training_rigs||s->view.state!=GSC_SESSION_EMPTY||s->program||s->turret_program_admitted)goto done;
  for(i=0;i<2;i++){
   size_t n=copy.catalogs[i+1].atr_size;
   bytes[i]=GSC_SESSION_MALLOC(n);if(!bytes[i])goto done;
   memcpy(bytes[i],copy.catalogs[i+1].atr_bytes,n);
   parsed[i]=gsc_animation_catalog_parse(names[i],bytes[i],n,error,cap);
   if(!parsed[i]||!gsc_animation_catalog_count(parsed[i]))goto done;
  }
  if(memcmp(input,&copy,sizeof(copy))||!session_turret_program_current(s))goto done;
  for(i=0;i<2;i++){s->animation_namespace_catalogs[i+2]=parsed[i];parsed[i]=NULL;
   s->turret_program_sizes[i+2]=copy.catalogs[i+1].atr_size;s->turret_program_bytes[i+2]=bytes[i];bytes[i]=NULL;}
  s->training_rigs=1;
 }
 ok=1;
done:
 for(i=0;i<2;i++){GSC_SESSION_FREE(bytes[i]);gsc_animation_catalog_free(parsed[i]);}
 s->busy=0;return ok?1:session_reject(error,cap,"Training rig declaration or mounted bytes unavailable");
}

/* Both profiles own the same declaration metadata. Only the legacy map
 * profile requires root execution authority; neither installs Actor authority. */
/* Compiled map namespace only. No raw ATR, VM pointer or catalog escapes.
 * The caller receives a new indexed array, including a zero root slot. */
static const GscAnimationCatalog *session_actor_catalog(const GscSession*s,
 uint64_t id,uint64_t program,GscMapExecutionCertificate map,size_t count){
 unsigned i,n;const GscAnimationCatalog*found=NULL;
 if(!s||!id||!program||!map.receipt||!map.current||!count||
    s->view.state!=GSC_SESSION_COMPILED||gsc_session_prepared_program_identity(s,id)!=program||
    !s->root_map_enabled||!s->animation_namespace_enabled||s->declaration_namespace_enabled||
    s->turret_program_enabled||s->turret_animations_enabled||s->training_rigs||
    s->root_map.receipt!=map.receipt||s->root_map.current!=map.current||
    s->animation_namespace_map.receipt!=map.receipt||s->animation_namespace_map.current!=map.current||
    !(n=s->map_animation_names.count)||n>GSC_MAP_ANIMATION_CATALOGS)return NULL;
 for(i=0;i<n;++i){
  if(!s->animation_namespace_catalogs[i])return NULL;
  if(!strcmp(s->map_animation_names.names[i],"generic_human")){
   if(found)return NULL;
   found=s->animation_namespace_catalogs[i];
  }
 }
 return found&&gsc_animation_catalog_count(found)==count?found:NULL;
}
static const GscAnimationCatalog *session_checked_actor_catalog(GscSession*s,
 uint64_t id,uint64_t program,GscMapExecutionCertificate map,size_t count){
 const GscAnimationCatalog*catalog;
 if(!s||s->busy||s->animation_namespace_map_busy||
    !(catalog=session_actor_catalog(s,id,program,map,count))||!session_enter(s,NULL,0))return NULL;
 if(!session_animation_namespace_certificate(s,&s->animation_namespace_map)||
    session_actor_catalog(s,id,program,map,count)!=catalog)catalog=NULL;
 s->busy=0;
 return catalog;
}
int gsc_session_prepared_actor_catalog_current(GscSession*s,uint64_t id,uint64_t program,
 GscMapExecutionCertificate map,size_t count){
 return session_checked_actor_catalog(s,id,program,map,count)!=NULL;
}
GscActorLeafSelection gsc_session_prepared_actor_leaves(GscSession*s,uint64_t id,uint64_t program,
 GscMapExecutionCertificate map,size_t count){
    GscActorLeafSelection empty={0},out;
    GscMapAnimationNamespaceSelection selection={0};
    unsigned i;
    const GscAnimationCatalog*c=session_checked_actor_catalog(s,id,program,map,count);
    if(!c||!s->map_actor_animations_enabled||!s->map_actor_program_enabled||
       !s->actor_program_enabled||s->actor_program.epoch!=map.receipt||
       c!=s->animation_namespace_catalogs[0]||s->runtime)return empty;
    selection.map_certificate=map;
    for(i=0;i<s->map_animation_names.count;i++)selection.catalogs[i]=s->animation_namespace_catalogs[i];
    /* The certificate has returned. This construction has no external calls.
     * Hold even a no-leaf plan until runtime installation or Session teardown. */
    if(!s->boundMap&&!gsc_program_bind_map(s->program,&selection,&s->boundMap))return empty;
    out=gsc_bound_map_leaves(s->boundMap,s->program,&selection);
    if(out.program!=program||out.declared!=count||!out.source||!out.definition||!out.nodes)return empty;
    return out;
}
GscAnimationCatalogEntry *gsc_session_copy_prepared_actor_catalog(GscSession*s,uint64_t id,
 uint64_t program,GscMapExecutionCertificate map,size_t count){
 const GscAnimationCatalog*catalog;GscAnimationCatalogEntry*rows;size_t i;
 if(!count||count>=SIZE_MAX/sizeof(*rows))return NULL;
 catalog=session_checked_actor_catalog(s,id,program,map,count);
 if(!catalog)return NULL;
 /* Single-threaded adapter. No external callbacks after certificate return. */
 rows=GSC_SESSION_CALLOC(count+1,sizeof(*rows));
 if(!rows)return NULL;
 for(i=0;i<count;i++)if(!gsc_animation_catalog_entry(catalog,i,rows+i+1)||rows[i+1].ordinal!=i+1){
  GSC_SESSION_FREE(rows);return NULL;
 }
 return rows;
}
void gsc_session_free_actor_catalog_copy(GscAnimationCatalogEntry*rows){
 GSC_SESSION_FREE(rows);
}
static int session_select_copied_animation_namespace(GscSession*s,const GscSessionMapAnimationSelection*input,char*error,size_t cap,int declaration){
 GscSessionMapAnimationSelection copy;GscAnimationCatalog*catalogs[GSC_MAP_ANIMATION_CATALOGS]={0};
 void*bytes=NULL;char why[GSC_SESSION_ERROR_CAP]={0};unsigned i,j,k;int ok=0;
 if((cap&&!error)||!s||!input||session_animation_namespace_private(s,input,sizeof(*input))||session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 copy=*input;if(!copy.names.count||copy.names.count>GSC_EXPLICIT_MAP_CATALOGS)return session_reject(error,cap,"map animation catalog count outside selected capacity");
 for(i=0;i<copy.names.count;i++){
  if(!copy.names.names[i][0]||!memchr(copy.names.names[i],0,64))return 0;
  for(k=0;copy.names.names[i][k];k++)if(!((copy.names.names[i][k]>='a'&&copy.names.names[i][k]<='z')||(copy.names.names[i][k]>='0'&&copy.names.names[i][k]<='9')||copy.names.names[i][k]=='_'))return 0;
  for(j=0;j<i;j++)if(!strcmp(copy.names.names[i],copy.names.names[j]))return 0;
  if(!copy.catalogs[i].atr_bytes||!copy.catalogs[i].atr_size||copy.catalogs[i].atr_size>131072||session_animation_namespace_private(s,copy.catalogs[i].atr_bytes,copy.catalogs[i].atr_size)||session_animation_namespace_overlap(error,cap,copy.catalogs[i].atr_bytes,copy.catalogs[i].atr_size)||session_animation_namespace_overlap(input,sizeof(*input),copy.catalogs[i].atr_bytes,copy.catalogs[i].atr_size))return 0;
 }
 if(!session_enter(s,error,cap))return 0;
 if(!s->host.enabled||!s->dynamic_randomfloat_enabled||s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||s->animation_namespace_enabled||s->start_origin_enabled||
    (declaration?(s->root_map_enabled||!copy.map_certificate.receipt||!copy.map_certificate.current):
     (s->actor_bootstrap_enabled||!s->root_map_enabled||copy.map_certificate.receipt!=s->root_map.receipt||copy.map_certificate.current!=s->root_map.current)))
  return session_leave_rejected(s,declaration?"declaration namespace requires idle independent metadata authority":"map namespace requires idle exclusive map-certified Session",error,cap);
 for(i=0;i<copy.names.count;i++){
  bytes=GSC_SESSION_MALLOC(copy.catalogs[i].atr_size);if(!bytes)goto done;
  memcpy(bytes,copy.catalogs[i].atr_bytes,copy.catalogs[i].atr_size);
  catalogs[i]=gsc_animation_catalog_parse(copy.names.names[i],bytes,copy.catalogs[i].atr_size,why,sizeof(why));GSC_SESSION_FREE(bytes);bytes=NULL;
  if(!catalogs[i]||!gsc_animation_catalog_count(catalogs[i]))goto done;
 }
 if(!session_animation_namespace_certificate(s,&copy.map_certificate)||s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||s->animation_namespace_enabled||s->start_origin_enabled||memcmp(input,&copy,sizeof(copy))||
    (declaration?s->root_map_enabled:(copy.map_certificate.receipt!=s->root_map.receipt||copy.map_certificate.current!=s->root_map.current)))goto done;
 for(i=0;i<copy.names.count;i++){s->animation_namespace_catalogs[i]=catalogs[i];catalogs[i]=NULL;}
 s->map_animation_names=copy.names;s->animation_namespace_map=copy.map_certificate;s->animation_namespace_enabled=1;s->declaration_namespace_enabled=declaration;ok=1;
done:
 GSC_SESSION_FREE(bytes);for(i=0;i<GSC_MAP_ANIMATION_CATALOGS;i++)gsc_animation_catalog_free(catalogs[i]);s->busy=0;
 return ok?1:session_reject(error,cap,why[0]?why:"map animation metadata selection refused");
}
int gsc_session_select_map_animation_namespace(GscSession*s,const GscSessionMapAnimationSelection*input,char*error,size_t cap){
 return session_select_copied_animation_namespace(s,input,error,cap,0);
}
int gsc_session_select_declaration_namespace(GscSession*s,const GscSessionMapAnimationSelection*input,char*error,size_t cap){
 return session_select_copied_animation_namespace(s,input,error,cap,1);
}
static int required_declaration_owner(const GscSession*s,const GscMapExecutionCertificate*c,int map){
 return map ? s->root_map_enabled && !s->actor_bootstrap_enabled &&
        s->root_map.receipt==c->receipt && s->root_map.current==c->current : !s->root_map_enabled;
}
static int session_select_required_declarations(GscSession*s,const GscDeclarationNamespaceProvider*input,char*error,size_t cap,int map){
 GscDeclarationNamespaceProvider copy;
 if(!s||!input||(cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||
    session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 copy=*input;
 if(!copy.read||!copy.release||!copy.certificate.receipt||!copy.certificate.current)return 0;
 if(!session_enter(s,error,cap))return 0;
 if(!s->host.enabled||!s->dynamic_randomfloat_enabled||s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||
    s->animation_namespace_enabled||!required_declaration_owner(s,&copy.certificate,map)||s->start_origin_enabled||s->turret_animations_enabled||
    s->training_rigs||s->function_admission_selected)
  return session_leave_rejected(s,"required declarations need idle whole-graph namespace and matching authority",error,cap);
 if(!session_animation_namespace_certificate(s,&copy.certificate)||!required_declaration_owner(s,&copy.certificate,map)||
    memcmp(input,&copy,sizeof(copy)))
  return session_leave_rejected(s,"required declaration provider retired or changed",error,cap);
 s->required_declaration_provider=copy;s->required_declarations_enabled=1;
 s->animation_namespace_map=copy.certificate;s->animation_namespace_enabled=1;s->declaration_namespace_enabled=!map;
 s->busy=0;return 1;
}
int gsc_session_select_required_declarations(GscSession*s,const GscDeclarationNamespaceProvider*input,char*error,size_t cap){
 return session_select_required_declarations(s,input,error,cap,0);
}
int gsc_session_select_required_map_declarations(GscSession*s,const GscDeclarationNamespaceProvider*input,char*error,size_t cap){
 return session_select_required_declarations(s,input,error,cap,1);
}
static int session_has_map_actor_catalog(const GscSession*s,const GscMapExecutionCertificate*c){
 return s->animation_namespace_enabled&&!s->declaration_namespace_enabled&&
        !s->required_declarations_enabled&&s->map_animation_names.count==1&&
        !strcmp(s->map_animation_names.names[0],"generic_human")&&s->animation_namespace_catalogs[0]&&
        required_declaration_owner(s,c,1)&&s->animation_namespace_map.receipt==c->receipt&&
        s->animation_namespace_map.current==c->current;
}
int gsc_session_select_linked_map_declarations(GscSession*s,const GscDeclarationNamespaceProvider*input,
                                               char*error,size_t cap){
 GscDeclarationNamespaceProvider copy;
 if(!s||!input||(cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||
    session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 copy=*input;
 if(!copy.read||!copy.release||!copy.certificate.receipt||!copy.certificate.current)return 0;
 if(!session_enter(s,error,cap))return 0;
 if(!s->modules_enabled||s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||
    s->linked_map_declarations_enabled||!session_has_map_actor_catalog(s,&copy.certificate)||
    !session_animation_namespace_certificate(s,&copy.certificate)||
    !session_has_map_actor_catalog(s,&copy.certificate)||memcmp(input,&copy,sizeof(copy)))
  return session_leave_rejected(s,"linked trees require the selected map and Actor catalog",error,cap);
 s->required_declaration_provider=copy;s->linked_map_declarations_enabled=1;s->busy=0;
 return 1;
}
static int required_declaration_scope(const GscSession*s,const GscDeclarationNamespaceProvider*p,
                                    const GscProgram*g,uint64_t id,int state,int now){
 return s&&s->busy&&!s->abort_requested&&!s->view.error[0]&&
  (s->linked_map_declarations_enabled?session_has_map_actor_catalog(s,&p->certificate):s->required_declarations_enabled)&&
  s->animation_namespace_enabled&&required_declaration_owner(s,&p->certificate,!s->declaration_namespace_enabled)&&
  !s->runtime&&s->program==g&&s->view.session_id==id&&s->view.state==state&&s->view.logical_ms==now&&
  !s->turret_animations_enabled&&!s->training_rigs&&!s->function_admission_selected&&
  !memcmp(&s->required_declaration_provider,p,sizeof(*p))&&
  s->animation_namespace_map.receipt==p->certificate.receipt&&s->animation_namespace_map.current==p->certificate.current;
}
static int required_declaration_current(GscSession*s,const GscDeclarationNamespaceProvider*p,
                                      const GscProgram*g,uint64_t id,int state,int now){
 return required_declaration_scope(s,p,g,id,state,now)&&
  session_animation_namespace_certificate(s,&s->animation_namespace_map)&&
  required_declaration_scope(s,p,g,id,state,now);
}
static int session_resolve_required_declarations(GscSession*s,char*error,size_t cap){
 GscMapAnimationNames names,sealed,available={0};
 GscAnimationCatalog*catalogs[GSC_MAP_ANIMATION_CATALOGS]={0};
 GscDeclarationNamespaceProvider provider=s->required_declaration_provider;
 GscProgram*program=s->program;uint64_t id=s->view.session_id;
 int state=s->view.state,now=s->view.logical_ms,ok=0;unsigned i;
 char why[GSC_SESSION_ERROR_CAP]={0};void*copy=NULL;
 const int linked=s->linked_map_declarations_enabled;
 const unsigned first=linked?1u:0u;
 if(linked){
  if(!gsc_program_linked_map_declarations(program,&names)){
   session_message(error,cap,"linked map has invalid or excessive animation declarations");return 0;
  }
 }else if(!gsc_program_required_declarations(program,&names)){
  session_message(error,cap,"required graph needs 1..8 canonical whole-graph declarations");return 0;
 }
 sealed=names;
 if(linked){available.count=1;strcpy(available.names[0],sealed.names[0]);}
 for(i=first;i<names.count;i++){
  GscSessionSource source;int read_ok,absent;size_t bytes=0;
  if(!required_declaration_current(s,&provider,program,id,state,now))goto retired;
  memset(&source,0,sizeof(source));why[0]=0;
  read_ok=provider.read(provider.user,names.names[i],&source,why,sizeof(why));why[sizeof(why)-1]=0;
  absent=linked&&read_ok==GSC_MAP_ATR_ABSENT&&!source.data&&!source.size&&!source.token;
  if(read_ok){
   /* A successful read owns a lease even if retirement, invalid output or
    * allocation failure prevents use. End it through the captured provider. */
   if(read_ok==1&&required_declaration_scope(s,&provider,program,id,state,now)&&
      !memcmp(&names,&sealed,sizeof(names))&&source.data&&source.size&&source.size<=131072&&
      !session_animation_namespace_private(s,source.data,source.size)&&
      !session_animation_namespace_overlap(source.data,source.size,&names,sizeof(names))){
    bytes=source.size;copy=GSC_SESSION_MALLOC(bytes);
    if(copy)memcpy(copy,source.data,bytes);
   }
   provider.release(provider.user,&source);
  }
  if(!required_declaration_current(s,&provider,program,id,state,now)||memcmp(&names,&sealed,sizeof(names)))goto retired;
  if(absent)continue;
  if(read_ok!=1||!copy){session_message(error,cap,why[0]?why:"required catalog read/copy refused");goto done;}
  unsigned at=available.count++;
  strcpy(available.names[at],sealed.names[i]);
  catalogs[at]=gsc_animation_catalog_parse(sealed.names[i],copy,bytes,why,sizeof(why));
  GSC_SESSION_FREE(copy);copy=NULL;
  if(!catalogs[at]||!gsc_animation_catalog_count(catalogs[at])){
   session_message(error,cap,why[0]?why:"required catalog parse refused");goto done;
  }
 }
 if(!required_declaration_current(s,&provider,program,id,state,now)||
    linked!=s->linked_map_declarations_enabled)goto retired;
 why[0]=0;
 if(!(linked?gsc_program_publish_map_catalogs(program,&sealed,&available,why,sizeof(why)):
             gsc_program_publish_required_declarations(program,&sealed))){
  session_message(error,cap,why[0]?why:"compiled animation declaration set refused");goto done;
 }
 /* The previous Runtime/Program were retired before graph acquisition. No
  * callbacks occur between metadata finalization and the owned catalog swap. */
 for(i=first;i<GSC_MAP_ANIMATION_CATALOGS;i++){
  gsc_animation_catalog_free(s->animation_namespace_catalogs[i]);
  s->animation_namespace_catalogs[i]=catalogs[i];catalogs[i]=NULL;
 }
 s->map_animation_names=available;ok=1;goto done;
retired:session_message(error,cap,"required declaration owner or operation retired");
done:GSC_SESSION_FREE(copy);for(i=0;i<GSC_MAP_ANIMATION_CATALOGS;i++)gsc_animation_catalog_free(catalogs[i]);return ok;
}
