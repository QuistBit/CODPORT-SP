/* Private, single-threaded Session scope. A nested request poisons the outer read. */
typedef struct {
 GscSession*s;GscRuntime*r;GscProgram*g;
 X51Input q;X51Witness w;
 GscMapExecutionCertificate boot;
 GscActorPresenceHost presence;
 GscThreadEntityAuthorityHost authority;
 int64_t origin;
 void*programUser;
 int (*programCurrent)(void*,uint64_t,uint64_t);
 int (*entityCurrent)(const GscEntityRef*,uint64_t);
 int cancelled,marked;
} X51Call;
static X51Call*x51Active;
static int x51Stable(const X51Call*c){
 GscSession*s=c->s;
 const X51Input*q=&c->q;
 X51Witness w;
 if(x51Active!=c||c->cancelled||!s->busy||s->abort_requested||s->view.error[0]||
    s->runtime!=c->r||s->program!=c->g||s->view.state!=GSC_SESSION_RUNNING||
    s->view.session_id!=q->session||s->view.logical_ms||s->view.origin_host_ms!=c->origin||
    s->view.last_host_ms!=c->origin||!s->r237_frame_buckets_enabled||s->r237_suspended_phase||
    !s->r243_controller_enabled||!s->r243_thread_entities_enabled||s->entity_tree_call||
    !s->actor_bootstrap_enabled||s->actor_bootstrap_running||s->actor_map_busy||
    !s->actor_program_enabled||!s->actor_program.current||
    s->actor_program.current!=c->programCurrent||s->actor_program.user!=c->programUser||
    !s->root_map_enabled||s->root_map.current!=q->rootCurrent||s->root_map.receipt!=q->ref.epoch||
    c->boot.receipt!=q->early||!c->boot.current||
    s->actor_bootstrap.map_certificate.current!=c->boot.current||
    s->actor_bootstrap.map_certificate.receipt!=c->boot.receipt||
    s->actor_cache_program!=q->program||s->script_roots_program!=q->program||
    s->r243_thread_entities.resolve!=c->authority.resolve||s->r243_thread_entities.user!=c->authority.user||
    !MapSessionResources(s,q->early,s->root_map,s->root_map,&c->presence)||
    (c->marked&&(s->x51Stamp!=c->w.stamp||
     !(s->x51Spent[q->ref.slot/32]&(UINT32_C(1)<<(q->ref.slot%32))))))return 0;
 w=X51Inspect(c->r,c->g,*q,(GscThreadEntityAuthorityHost){s,session_r243_thread_resolve});
 return !memcmp(&w,&c->w,sizeof(w));
}
static int x51Check(X51Call*c,int(*held)(void*),void*ctx){
 const X51Input*q=&c->q;
 GscEntityExecutionCertificate cert={0};
 GscEntityRef ref=q->ref;
 char error[128]={0};
 return x51Stable(c)&&held(ctx)==1&&x51Stable(c)&&
   q->rootCurrent(ref.epoch)==1&&x51Stable(c)&&
   session_actor_program_current(c->s)&&x51Stable(c)&&
   session_r243_thread_resolve(c->s,&ref,&cert,error,sizeof(error))==1&&x51Stable(c)&&
   cert.serial==q->actor&&cert.current&&
   (c->entityCurrent?cert.current==c->entityCurrent:(c->entityCurrent=cert.current)!=NULL)&&!memcmp(&cert.owner,&q->ref,sizeof(ref))&&
   cert.current(&ref,cert.serial)==1&&!memcmp(&ref,&q->ref,sizeof(ref))&&x51Stable(c)&&
   c->presence.current(c->presence.user,&ref,q->actor)==1&&
   !memcmp(&ref,&q->ref,sizeof(ref))&&x51Stable(c)&&held(ctx)==1&&x51Stable(c);
}
int X51ReadOnce(GscSession*s,X51Input q,int(*held)(void*),int(*readLocal)(void*),void*ctx){
 X51Call c={0};
 uint32_t mask;
 int ok;
 if(x51Active){x51Active->cancelled=1;return 0;}
 if(!s||s->busy||s->abort_requested||!held||!readLocal||!ctx||!q.session||
    !q.actor||!q.early||!q.rootCurrent||!q.ref.epoch||!q.ref.generation||
    !q.ref.slot||q.ref.slot>=1024||!s->actor_presence.current||!s->r243_thread_entities.resolve||
    s->view.session_id!=q.session||s->view.origin_host_ms<0)return 0;
 mask=UINT32_C(1)<<(q.ref.slot%32);
 if(s->x51Spent[q.ref.slot/32]&mask)return 0;
 c.s=s;c.r=s->runtime;c.g=s->program;c.q=q;c.origin=s->view.origin_host_ms;
 c.boot=s->actor_bootstrap.map_certificate;c.presence=s->actor_presence;c.authority=s->r243_thread_entities;
 c.programCurrent=s->actor_program.current;c.programUser=s->actor_program.user;
 c.w=X51Inspect(c.r,c.g,q,(GscThreadEntityAuthorityHost){s,session_r243_thread_resolve});
 if(!c.w.stamp||(s->x51Stamp&&s->x51Stamp!=c.w.stamp)||!session_enter(s,NULL,0))return 0;
 x51Active=&c;
 if(!x51Stable(&c)){x51Active=NULL;s->busy=0;return 0;}
 c.marked=1;
 /* No provider is called before the irreversible one-visit mark. */
 s->x51Stamp=c.w.stamp;s->x51Spent[q.ref.slot/32]|=mask;
 ok=x51Check(&c,held,ctx)&&readLocal(ctx)==1&&x51Check(&c,held,ctx);
 x51Active=NULL;s->busy=0;
 return ok;
}
