#include "gsc_map_ordinary_source.h"
/* This is a closed-frame controller request, not an idle catalog lookup.
 * No VM/Session pointer leaves the call. A guessed entity or copied request
 * cannot substitute for the live, checked command on the controller stack. */
int R243MapControllerOwner(const GscRuntime*r,const GscAnimationCatalog*def,
 GscMapExecutionCertificate map,GscMapExecutionCertificate bootstrap,GscEntityClock key,
 const GscActorControllerRequest*q,int(*current)(void*),void*ctx,const GscActorPresenceHost*presence){
 const R243ControllerLease*l;
 const AnimationNamespaceCatalog*c;
 if(!def||!def->token||!presence||!presence->read||!presence->current||!map.receipt||!map.current||!bootstrap.receipt||!bootstrap.current||
    !gsc_runtime_r243_controller_request_input(r,q,sizeof(*q),current,ctx)||
    !r->advancing||r->executing_task||!r->r243_select_with_cleanup||!r->program||
    !mixed_scripted_program(r->program)||!r->map_actor_animations_enabled||
    !r->actor_presence_enabled||presence->read!=r->actor_presence.read||
    presence->current!=r->actor_presence.current||presence->user!=r->actor_presence.user||
    r->actor_presence_busy||r->entity_tree_active||r->entity_method_busy||
    !r->entity_tree.scripted||r->animation_namespace_busy||!animation_namespace_scope(r)||
    !r->program->map_animation_names.count||key.index!=1||
    !q->frame_generation||(q->locomotion_source&&!GscMapControllerSource(q->locomotion_source))||!q->actor_serial||q->entity.epoch!=map.receipt||
    !key.program||key.program!=gsc_runtime_program_identity(r)||!key.runtime||!key.catalog||
    key.runtime!=q->runtime_identity||key.catalog!=q->catalog_identity||q->now_ms!=r->now_ms||
    r->array_token!=key.runtime||r->animation_namespace.identity!=key.catalog||
    strcmp(def->tree,"generic_human")||strcmp(r->program->map_animation_names.names[0],def->tree)||
    r->animation_namespace.map_certificate.receipt!=map.receipt||
    r->animation_namespace.map_certificate.current!=map.current)return 0;
 l=((const R243MainCapture*)r->r243_controller_capture)->lease;
 c=&r->animation_namespace.catalogs[0];
 return l->map.receipt==bootstrap.receipt&&l->map.current==bootstrap.current&&
   !strcmp(c->tree,def->tree)&&def->count&&c->declared_count==def->count&&c->source_token==def->token&&
   key.definition&&key.definition==c->definition.identity&&key.nodes&&key.nodes==c->definition.count;
}
