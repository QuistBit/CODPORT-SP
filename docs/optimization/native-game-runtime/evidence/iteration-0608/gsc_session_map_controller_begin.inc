/* Borrowed only for one closed map frame. Keep the existing callback
 * authority of the two controller lanes distinct, even with the same actor. */
typedef struct {
 GscSession*s;GscRuntime*r;uint64_t id,generation,serial;GscEntityRef owner;
 GscMapExecutionCertificate root,bootstrap;
 GscEntityClock key;
 GscActorAnimationHost actor;
 GscActorPresenceHost presence;
 int64_t origin;
 int hostNow;
} SessionMapControllerCall;
static SessionMapControllerCall*sessionMapControllerCall;
static int session_map_controller_begin(GscSession*s,SessionMapControllerCall*c,
 const GscEntityRef*owner,uint64_t serial,uint64_t generation){
 GscR237FrameView v;
 GscActorCatalogView view;
 int now;
 if(sessionMapControllerCall||!serial||!generation||!s->busy||s->r237_suspended_phase||
    s->entity_tree_call||s->turret_animations_enabled||!s->r243_select_with_cleanup||
    !s->map_actor_animations_enabled||!s->r243_scripted_init_dependency_enabled||
    !s->root_map_enabled||s->root_map.receipt!=owner->epoch||
    !r243_command_host_time(s,s->view.logical_ms,&now)||now!=s->view.last_host_ms||
    !gsc_runtime_r237_frame_view(s->runtime,&v)||v.frame_open||
    v.frame_generation!=generation||v.host_now_ms!=s->view.logical_ms||
    !MapSessionResources(s,s->actor_program.receipt,s->root_map,s->root_map,&s->actor_presence))return 0;
 view=gsc_runtime_actor_catalog_view(s->runtime,s->animation_namespace_catalogs[0],
       s->actor_cache_program,s->root_map);
 if(!view.instance||!view.space||!view.program||!view.nodes||!view.definition)return 0;
 c->s=s;c->r=s->runtime;c->id=s->view.session_id;c->generation=generation;
 c->serial=serial;c->owner=*owner;c->origin=s->view.origin_host_ms;c->hostNow=now;
 c->root=s->root_map;c->bootstrap=s->actor_bootstrap.map_certificate;
 c->key.runtime=view.instance;c->key.program=view.program;c->key.catalog=view.space;
 c->key.definition=view.definition;c->key.index=1;c->key.nodes=view.nodes;
 c->actor=s->actor_animations;c->presence=s->actor_presence;
 sessionMapControllerCall=c;return 1;
}
extern int R243MapControllerOwner(const GscRuntime*,const GscAnimationCatalog*,
 GscMapExecutionCertificate,GscMapExecutionCertificate,GscEntityClock,
 const GscActorControllerRequest*,int(*)(void*),void*,const GscActorPresenceHost*);
