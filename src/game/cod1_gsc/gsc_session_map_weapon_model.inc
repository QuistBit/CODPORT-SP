/* Real loaded-weapon data query owned by a map Session. No actor/ATR
 * bootstrap is manufactured for a weapon definition lookup. */
int gsc_session_select_map_weapon_model(GscSession*s,const GscWeaponModelHost*input,char*error,size_t cap){
 GscWeaponModelHost h;
 if((cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 if(!s||!input)return session_reject(error,cap,"map weapon model requires Session/provider");h=*input;
 if(!session_enter(s,error,cap))return 0;
 if(s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||s->weapon_model_enabled||!s->root_map_enabled||!s->names_enabled||!s->scalar_switch_enabled||!h.query)
  return session_leave_rejected(s,"map weapon model requires idle named map Session",error,cap);
 s->weapon_model=h;s->weapon_model_enabled=1;s->map_weapon_model_enabled=1;s->busy=0;return 1;
}
static int session_map_weapon_model_query(void*user,const char*input,char output[128],char*error,size_t cap,int(*current)(void*),void*ctx){
 GscSession*s=user;SessionPlayerLease lease;GscWeaponModelHost host;char name[128],expected[128],model[128];GscRuntime*runtime;int now,ok;
 if(!s||!input||!output||!current||(cap&&!error)||!s->map_weapon_model_enabled||!s->weapon_model_enabled||!memchr(input,0,128)||
    session_animation_namespace_private(s,input,128)||session_animation_namespace_private(s,output,128)||session_animation_namespace_private(s,error,cap)||
    session_animation_namespace_overlap(input,128,output,128)||session_animation_namespace_overlap(input,128,error,cap)||session_animation_namespace_overlap(output,128,error,cap))return 0;
 lease.session=s;lease.id=s->view.session_id;lease.current=current;lease.context=ctx;host=s->weapon_model;runtime=s->runtime;now=s->view.logical_ms;
 if(!session_player_current(&lease))return 0;
 memcpy(name,input,128);memcpy(expected,name,128);memset(model,0xff,sizeof(model));
 ok=host.query(host.user,name,model,error,cap,session_player_current,&lease);
 if(ok!=1||!session_player_current(&lease)||s->runtime!=runtime||s->view.logical_ms!=now||memcmp(&host,&s->weapon_model,sizeof(host))||memcmp(name,expected,128)||memcmp(input,expected,128)||!memchr(model,0,128))return 0;
 memcpy(output,model,128);return 1;
}

int gsc_session_select_declaration_weapon_model(GscSession*s,const GscWeaponModelHost*input,char*error,size_t cap){
 GscWeaponModelHost host;
 if(!s||!input||(cap&&!error)||session_animation_namespace_private(s,input,sizeof(*input))||
    session_animation_namespace_private(s,error,cap)||session_animation_namespace_overlap(input,sizeof(*input),error,cap))return 0;
 host=*input;if(!session_enter(s,error,cap))return 0;
 if(s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||s->weapon_model_enabled||
    !s->declaration_namespace_enabled||!s->animation_namespace_enabled||s->root_map_enabled||s->turret_animations_enabled||
    !s->names_enabled||!s->scalar_switch_enabled||!host.query)
  return session_leave_rejected(s,"weapon model requires idle independent declaration Session/provider",error,cap);
 if(!session_animation_resources_current(s)||s->view.state!=GSC_SESSION_EMPTY||s->program||s->runtime||
    s->weapon_model_enabled||memcmp(input,&host,sizeof(host)))return session_leave_rejected(s,"weapon model declaration owner retired",error,cap);
 s->weapon_model=host;s->weapon_model_enabled=s->declaration_weapon_model_enabled=1;s->busy=0;return 1;
}
typedef struct {
 SessionPlayerLease base;GscRuntime*runtime;uint64_t instance;int now,checking,cancelled;
 GscWeaponModelHost host;GscMapExecutionCertificate map;
}SessionDeclarationWeaponModelLease;
static int session_declaration_weapon_model_scope(const SessionDeclarationWeaponModelLease*l){GscSession*s=l->base.session;
 return !l->cancelled&&s&&s->busy&&!s->abort_requested&&!s->view.error[0]&&s->view.state==GSC_SESSION_RUNNING&&
  s->view.session_id==l->base.id&&l->base.id&&s->runtime==l->runtime&&gsc_runtime_instance_identity(s->runtime)==l->instance&&
  s->view.logical_ms==l->now&&s->weapon_model_enabled&&s->declaration_weapon_model_enabled&&
  s->declaration_namespace_enabled&&s->animation_namespace_enabled&&s->map_animation_names.count&&!s->root_map_enabled&&!s->turret_animations_enabled&&
  s->animation_namespace_map.receipt==l->map.receipt&&s->animation_namespace_map.current==l->map.current&&
  !memcmp(&s->weapon_model,&l->host,sizeof(l->host));
}
static int session_declaration_weapon_model_current(void*opaque){SessionDeclarationWeaponModelLease*l=opaque;int ok;
 if(!session_declaration_weapon_model_scope(l)||!l->base.current)return 0;if(l->checking){l->cancelled=1;return 0;}l->checking=1;
 ok=session_animation_resources_current(l->base.session)&&session_declaration_weapon_model_scope(l)&&
  l->base.current(l->base.context)==1&&session_declaration_weapon_model_scope(l);l->checking=0;return ok;
}
static int session_declaration_weapon_model_query(void*user,const char*input,char output[128],char*error,size_t cap,int(*current)(void*),void*ctx){
 GscSession*s=user;SessionDeclarationWeaponModelLease l;char name[128],original[128],model[128];int ok;
 if(!s||!input||!output||!current||(cap&&!error)||!memchr(input,0,128)||session_animation_namespace_private(s,input,128)||
  session_animation_namespace_private(s,output,128)||session_animation_namespace_private(s,error,cap)||
  session_animation_namespace_overlap(input,128,output,128)||session_animation_namespace_overlap(input,128,error,cap)||session_animation_namespace_overlap(output,128,error,cap))return 0;
 memset(&l,0,sizeof(l));l.base.session=s;l.base.id=s->view.session_id;l.base.current=current;l.base.context=ctx;
 l.runtime=s->runtime;l.instance=gsc_runtime_instance_identity(s->runtime);l.now=s->view.logical_ms;l.host=s->weapon_model;l.map=s->animation_namespace_map;
 memcpy(name,input,128);memcpy(original,input,128);memset(model,0xff,sizeof(model));
 if(!session_declaration_weapon_model_current(&l))return 0;
 ok=l.host.query(l.host.user,name,model,error,cap,session_declaration_weapon_model_current,&l);
 if(ok!=1||!session_declaration_weapon_model_current(&l)||memcmp(name,original,128)||memcmp(input,original,128)||!memchr(model,0,128))return 0;
 memcpy(output,model,128);return 1;
}
