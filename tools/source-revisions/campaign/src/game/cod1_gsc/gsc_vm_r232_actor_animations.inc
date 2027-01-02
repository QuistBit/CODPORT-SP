#include "gsc_map_ordinary_source.h"
/* Explicit bounded method capability. A source step uses its own exact one-shot offer. */
int R243ProgramSelectFlaggedAll(GscProgram*g){
 if(!g||g->invalid||g->linked||g->module_count||!g->actor_animations_selected||!g->native_animation_roots_selected||g->flagged_all_selected)return 0;
 g->flagged_all_selected=1;return 1;
}
int R243RuntimeSelectFlaggedAll(GscRuntime*r){
 if(!animation_namespace_quiescent(r)||!r->program->flagged_all_selected||!r->program->native_animation_roots_selected||!r->actor_animations_enabled||!animation_namespace_scope(r)||r->flagged_all_enabled||!anim_data_current(r,NULL))return 0;
 r->flagged_all_enabled=1;return 1;
}
/* Native gamex86 200379E0 -> 200377D0. Selection does not supply playback. */
int gsc_program_select_r233_flagged_all_restart(GscProgram*g){
 if(!g||g->invalid||g->linked||g->module_count||!g->actor_animations_selected||!g->native_animation_roots_selected||g->flagged_all_restart_selected)return 0;g->flagged_all_restart_selected=1;return 1;
}
int gsc_runtime_select_r233_flagged_all_restart(GscRuntime*r){
 if(!animation_namespace_quiescent(r)||!r->program->flagged_all_restart_selected||!r->program->native_animation_roots_selected||!r->actor_animations_enabled||!animation_namespace_scope(r)||r->flagged_all_restart_enabled||!anim_data_current(r,NULL))return 0;r->flagged_all_restart_enabled=1;return 1;
}
/* Explicit immediate-command capability. The VM supplies no prone physics,
 * tree state, notify completion or successful replacement implementation. */
int gsc_program_select_r232_actor_animations(GscProgram *g) {
    if(!g||g->invalid||g->linked||g->module_count||!g->turret_animations_selected||
       g->actor_animations_selected)return 0;g->actor_animations_selected=1;return 1;
}
int gsc_runtime_select_r232_actor_animations(GscRuntime *r,const GscActorAnimationHost *input) {
    GscActorAnimationHost copy;
    if(!input||!animation_namespace_quiescent(r)||!r->program->actor_animations_selected||
       !r->turret_animations_enabled||!animation_namespace_scope(r)||r->actor_animations_enabled||
       runtime_private_overlap(r,input,sizeof(*input)))return 0;
    copy=*input;if(!copy.validate||!copy.invoke||!anim_data_current(r,NULL)||memcmp(input,&copy,sizeof(copy)))return 0;
    r->actor_animations=copy;r->actor_animations_enabled=1;return 1;
}
/* Map Actor commands bind the existing native command implementation to
 * a genuine map namespace. This grants neither turret nor controller state. */
int gsc_program_select_map_actor_animations(GscProgram*g){
 if(!g||g->invalid||g->linked||g->module_count||!g->animation_namespace_selected||
    !g->map_animation_names.count||strcmp(g->map_animation_names.names[0],"generic_human")||
    !g->native_animation_roots_selected||g->turret_animations_selected||g->actor_animations_selected)return 0;
 g->actor_animations_selected=g->map_actor_animations_selected=1;return 1;
}
int gsc_runtime_select_map_actor_animations(GscRuntime*r,const GscActorAnimationHost*input){
 GscActorAnimationHost h;
 if(!input||!animation_namespace_quiescent(r)||!r->program->map_actor_animations_selected||
    !r->program->actor_animations_selected||!r->program->map_animation_names.count||r->turret_animations_enabled||
    !animation_namespace_scope(r)||r->actor_animations_enabled||runtime_private_overlap(r,input,sizeof(*input)))return 0;
 h=*input;if(!h.validate||!h.invoke||!anim_data_current(r,NULL)||memcmp(input,&h,sizeof(h)))return 0;
 r->actor_animations=h;r->actor_animations_enabled=r->map_actor_animations_enabled=1;return 1;
}
typedef struct {
    GscRuntime *runtime;Task *task;uint64_t serial,instance,catalog;int now,checking,flagged_all;
    GscActorAnimationHost host;GscEntityRef entity;
    const void*faceStep;
    int faceKind;
} R232ActorAnimationLease;
static int r243_controller_side_current(const GscRuntime*,const GscEntityRef*,int);
/* The independent face thread can restart a named expression in the
 * controller STEP that delivered its note. Keep MAIN's animation
 * commands on the controller dispatch. GAME verifies the actual leaf. */
static int r232_map_face_edit(const Task*t,const GscActorAnimationRequest*q){
    if(q->method==GSC_ACTOR_ANIMATION_SET)return !q->notify[0];
    return t&&!t->map_path_main&&q->method==GSC_ACTOR_ANIMATION_FLAGGED_RESTART&&
           !memcmp(q->notify,GSC_MAP_FACE_NOTIFY,sizeof(GSC_MAP_FACE_NOTIFY));
}
static int actor_animation_scope(const R232ActorAnimationLease *l) {
    GscRuntime *r=l->runtime;
    return r&&!r->error[0]&&r->actor_animations_enabled&&(!l->flagged_all||(l->flagged_all==2?r->flagged_all_enabled:r->flagged_all_restart_enabled))&&r->entity_method_busy&&
        r->array_token==l->instance&&r->animation_namespace.identity==l->catalog&&animation_namespace_scope(r)&&
        r->now_ms==l->now&&r->executing_task==l->task&&l->task&&l->task->serial==l->serial&&l->task->status!=TASK_DEAD&&
        !memcmp(&r->actor_animations,&l->host,sizeof(l->host));
}
/* Only the selected campaign actor validating its own allocation can
 * finish the current() operation on the opening certificate. In this
 * group the bound Session validator reads live GAME allocations, with
 * no script/host dispatch. Other classes, observers, returning bodies
 * and every failed read retain the original second certificate. */
static int actor_same_native_reader(const GscRuntime *r,const Task *task,const GscEntityRef *entity){
    return r->native_readonly_scan==1&&r->map_actor_animations_enabled&&
        !r->r55_breakdown_scope&&!r->program->developer_value_only&&
        task->certificate.serial&&!task->returned_body.serial&&
        task->certificate.current==r->readonly_context.actor_current&&
        state_ref_equal(&task->certificate.owner,entity);
}
static int actor_readonly_entity_live(GscRuntime *r,const GscEntityRef *ref){
    GscEntityRef original=*ref,borrowed=original;int alive;
    if(!original.epoch||!original.generation)return 0;
    alive=r->entities.validate(r->entities.user,&borrowed)==1;
    if(!state_ref_equal(&original,&borrowed))
        return rfail(r,0,"entity validator mutated its borrowed identity");
    return !r->error[0]&&alive;
}
static int r243_source_runtime_current(GscRuntime*);
static int actor_animation_current(void *context) {
    R232ActorAnimationLease *l=context;GscRuntime *r=l->runtime;int ok;
    if(!actor_animation_scope(l)||!r243_source_runtime_current(r))return 0;
    if(l->checking)return rfail(r,0,"actor animation current callback reentered");l->checking=1;
    ok=entity_task_current(r)&&actor_animation_scope(l);
    if(ok&&r->readonly_context.frame_active&&readonly_context_selected(r,l->task)){
        int direct=actor_same_native_reader(r,l->task,&l->entity);
        int alive=actor_readonly_entity_live(r,&l->entity);
        ok=(direct&&alive&&actor_animation_scope(l))||
            (entity_task_current(r)&&actor_animation_scope(l)&&alive);
    }else if(ok)ok=anim_data_current(r,l->task)&&actor_animation_scope(l)&&
        state_entity_live(r,&l->entity)==1&&actor_animation_scope(l)&&entity_task_current(r)&&actor_animation_scope(l);
    l->checking=0;if(!r243_source_runtime_current(r))return 0;return ok;
}

/* Only the actual synchronous map invocation may lend this frame.
 * Entity validation and source AnimationStep are separate scopes. */
static const R232ActorAnimationLease *mapModeLease;
static const GscActorAnimationRequest *mapModeInput,*mapModeExpected;
uint64_t R232MapModeFrame(const GscRuntime *r,const GscActorAnimationRequest *q,
                           int (*current)(void *),void *ctx) {
    const R232ActorAnimationLease *l=mapModeLease;
    if(!l || l!=ctx || l->checking || current!=actor_animation_current ||
       !r || r!=l->runtime || !r->map_actor_animations_enabled || r->r243_source_step_active ||
       !q || q!=mapModeInput || q->method!=GSC_ACTOR_ANIMATION_ANIM_MODE ||
       memcmp(q,mapModeExpected,sizeof(*q)) || !actor_animation_scope(l) ||
       !r->r237_frame_open)return 0;
    return r->r237_frame_generation;
}

/* Method12 owns an independent sealed call. Borrowed code receives only a
 * nonreused nonce; neither a copied lease nor its mutable flag is authority. */
typedef struct {
 R232ActorAnimationLease lease;
 GscActorAnimationRequest expected;const GscActorAnimationRequest *request;
 const GscProgram *program;Frame *frame;uint64_t programToken,timeRoot,nonce;
 int depth,fn,pc,checking,cancelled;
} R243CommandCall;
static R243CommandCall *r243CommandActive;
static uintptr_t r243CommandNonce;
/* Only one synchronous check can be exposed at a time. The ordinary
 * invoke checks an independent request against the previously observed
 * allocation. Neither check supplies a controller, frame or tree. */
typedef struct {
 const R232ActorAnimationLease *lease;
 const GscEntityRef *borrowed;
 const GscActorAnimationRequest *request,*expected;
 int (*current)(void*);
 void *context;
 uint64_t program,serial;
 GscActorPresenceHost presence;
 int depth,fn,pc;
 const GscActorLookRequest *look,*lookExpected;
} MapValidationInput;
static MapValidationInput *mapValidationInput;
/* The animation command and the look request own different VM leases.
 * Only the read of the immutable namespace and exact ordinal index is common. */
static GscActorCatalogView R232MapBindings(MapValidationInput*m,const GscRuntime*r,
 const GscAnimationCatalog*def,GscMapExecutionCertificate map,const GscActorPresenceHost*presence,
 uint64_t serial,uint64_t instance,uint64_t catalog,const GscAnimationLengthRequest*args,unsigned count){
 const AnimationNamespaceCatalog *c;
 GscActorCatalogView none={0},v;
 if(!def||count>6||!m->program||m->program!=gsc_runtime_program_identity(r)||r->animation_namespace_busy||
    !r->program->map_animation_names.count||r->animation_namespace.map_certificate.receipt!=map.receipt||
    r->animation_namespace.map_certificate.current!=map.current)return none;
 v=gsc_runtime_actor_catalog_view(NULL,def,m->program,map);
 c=&r->animation_namespace.catalogs[0];
 if(!v.source||v.source!=c->source_token||v.declared!=c->declared_count||
    strcmp(c->tree,"generic_human")||!c->definition.identity||!c->definition.count)return none;
 if(!presence||!presence->current||!serial||!r->actor_presence_enabled)return none;
 if(!m->serial){m->serial=serial;m->presence=*presence;}
 else if(m->serial!=serial||m->presence.current!=presence->current||
         m->presence.user!=presence->user||m->presence.read!=presence->read)return none;
 v.instance=instance;v.space=catalog;v.definition=c->definition.identity;
 v.nodes=c->definition.count;v.rows_available=v.nodes<=DYNAMIC_TREE_MAX;
 if(args){
  unsigned i;
  const DynamicActorIndex*a=&r->animation_namespace.actorIndex;
  if(a->stride!=def->count+1||a->definition!=v.definition||!a->cells)return none;
  for(i=0;i<count;i++){
   const GscAnimationLengthRequest*arg=args+i;
   const GscAnimationCatalogEntry*e;
   unsigned index;
   if(!arg->ordinal)continue;
   if(arg->ordinal>def->count||arg->runtime_identity!=v.instance||strcmp(arg->tree,c->tree))return none;
   e=def->entries+arg->ordinal-1;
   if(e->ordinal!=arg->ordinal||e->flags!=arg->flags||strcmp(e->name,arg->name))return none;
   index=dynamic_actor_lookup(a,&c->definition,e->ordinal,e->parent);
   if(!index)return none;
   v.command[i].index=(uint16_t)index;
   v.command[i].parentOrdinal=(uint16_t)e->parent;
  }
 }
 return v;
}
static int r243_command_scope(R243CommandCall*);
static int r243_command_current(void*);
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
/* R232 retains source guards on both sides and the borrowed entity
 * comparison. A rejected allocation follows the same second task check
 * as actor_animation_current. */
static int actor_animation_from_frame(void *ctx){
    R232ActorAnimationLease *l=ctx;
    GscRuntime *r=l->runtime;
    int ok;
    if(!actor_animation_scope(l)||l->checking||!actor_query_entry(r,l->task,&l->entity))
        return actor_animation_current(ctx);
    if(!r243_source_runtime_current(r))return 0;
    l->checking=1;
    ok=actor_frame_task_current(r,l->task)&&actor_animation_scope(l);
    if(ok){
        int alive=actor_readonly_entity_live(r,&l->entity);
        ok=(alive&&actor_animation_scope(l))||
            (entity_task_current(r)&&actor_animation_scope(l)&&alive);
    }
    l->checking=0;
    return r243_source_runtime_current(r)&&ok;
}
/* Recognize the ordinary VM lease before the first Session fence.
 * Do not infer this from a successful call to a supplied current().
 * A source dispatch, modal command or controller keeps its own protocol. */
int R232MapOrdinaryRead(const GscRuntime *r,const GscActorAnimationRequest *q,const GscEntityRef *input,
 int initial,int (*current)(void *),void *ctx,const GscEntityHost *entities,int (**frame)(void *)){
 extern int G_Cod1NativeActorReader(const GscEntityHost *,const GscEntityRef *,const GscReadOnlyContext *);
 extern int G_Cod1NativeAnimationFrame(const GscReadOnlyContext *);
 const MapValidationInput *m=mapValidationInput;
 const R232ActorAnimationLease *l;
 const Task *t;
 /* Before validate returns, the private VM lease is tied to a separate
  * receiver, without a request or an expected command image. Its
  * serial can only be unset until the first catalog read. This entry
  * grants no command, nonce, presence, or access to the catalog. */
 if(!r||!entities||!m||!input||m->request!=q||m->borrowed!=input||
    (q?input!=&q->entity||!m->expected||!m->serial:m->expected||!frame||(!initial&&!m->serial))||
    m->look||m->lookExpected||!m->program||
    current!=actor_animation_current||current!=m->current||m->context!=ctx||
    !(l=m->lease)||l!=ctx||l->runtime!=r||l->checking||mapModeLease||r243CommandActive||
    (q&&(q->method==GSC_ACTOR_ANIMATION_ANIM_MODE||q->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL))||
    r->r243_source_step_active||r->r243_source_dispatch||r->r402_source_dispatch||
    r->r243_controller_capture||r->r243_controller_busy||!r->state_enabled||r->state_arena_busy||
    r->entity_prepare_busy||r->entity_certificate_busy||!actor_animation_scope(l)||
    (q&&(q->runtime_identity!=l->instance||q->catalog_identity!=l->catalog||q->now_ms!=l->now||
        memcmp(q,m->expected,sizeof(*q))))||!state_ref_equal(input,&l->entity))return 0;
 t=l->task;
 int ready=t->status==TASK_READY&&!t->context_retired&&m->depth>0&&m->depth<=MAX_FRAMES&&
    t->depth==m->depth&&t->frames[m->depth-1].fn==m->fn&&t->frames[m->depth-1].pc==m->pc&&
    m->program==gsc_runtime_program_identity(r)&&(!m->serial||m->serial==t->certificate.serial)&&
    actor_same_native_reader(r,t,input)&&
    readonly_certificate_matches(&t->map_certificate,&r->readonly_context.map)&&
    G_Cod1NativeAnimationFrame(&r->readonly_context)&&
    G_Cod1NativeActorReader(entities,input,&r->readonly_context);
 if(ready&&frame)*frame=actor_animation_from_frame;
 return ready;
}
#endif
/* MAIN enters after the exclusive bucket closes. A later animation
 * note wakes its retained task in an open frame. R243MapPathCommand
 * or R243MapPathResume must still prove the exact controller owner. */
int R232MapPathMode(const GscRuntime*r,const GscActorAnimationRequest*q,
 int(*current)(void*),void*ctx){
 const MapValidationInput*m=mapValidationInput;
 return r&&r->map_actor_animations_enabled&&r->r237_frame_generation&&!r->r243_source_step_active&&
  (r->r237_frame_open?
    r->advancing&&!r->r243_controller_capture&&!r->r243_controller_busy&&
    r->executing_task&&r->executing_task->map_path_main:
    r->r243_controller_capture&&r->r243_controller_busy)&&
  q&&q->method==GSC_ACTOR_ANIMATION_ANIM_MODE&&m&&m->request==q&&m->expected&&
  !memcmp(q,m->expected,sizeof(*q))&&m->current==current&&current==actor_animation_current&&
  m->context==ctx&&m->lease&&m->lease==ctx&&m->lease->runtime==r&&
  !m->lease->checking&&actor_animation_scope(m->lease);
}
/* A Look thread can update its two named side groups alongside a
 * running movement MAIN. The Session still validates the original
 * receiver, request and catalog before and after the edit. The private
 * lease distinguishes this task from a locomotion invocation without
 * consuming or fabricating a MAIN receipt. */
uint64_t R232MapSideTask(const GscRuntime*r,const GscActorAnimationRequest*q,
 int(*current)(void*),void*ctx,uint64_t serial){
 const MapValidationInput*m=mapValidationInput;
 const R232ActorAnimationLease*l;
 const Task*t;
 if(!q||(q->method!=GSC_ACTOR_ANIMATION_KNOB_ALL&&
    q->method!=GSC_ACTOR_ANIMATION_PRONE_NODES&&q->method!=GSC_ACTOR_ANIMATION_ENTER_PRONE)||!m||m->request!=q||
    m->borrowed!=&q->entity||!m->expected||memcmp(q,m->expected,sizeof(*q))||
    !serial||m->serial!=serial||m->look||m->lookExpected||!(l=m->lease)||m->context!=l||
    m->current!=current||ctx!=l||r!=l->runtime||current!=actor_animation_current||l->checking||mapModeLease||r243CommandActive||
    !actor_animation_scope(l))return 0;
 t=l->task;
 return r->map_actor_animations_enabled&&r->r237_frame_open&&r->advancing&&
    !r->r243_source_step_active&&!r->r243_controller_capture&&!r->r243_controller_busy&&
    !t->map_path_main&&t->status==TASK_READY&&!t->context_retired&&
    t->depth==m->depth&&m->depth>0&&m->depth<=MAX_FRAMES&&
    t->frames[m->depth-1].fn==m->fn&&t->frames[m->depth-1].pc==m->pc&&
    l->instance==q->runtime_identity&&
    q->catalog_identity==l->catalog&&q->now_ms==l->now&&
    !memcmp(&q->entity,&l->entity,sizeof(l->entity))?l->serial:0;
}
/* Method 12 keeps its own sealed VM call even when the map controller
 * also needs to verify the borrowed ordinals and executing movement task. */
int R243MapPathFlagged(const GscActorAnimationRequest*q,int(*current)(void*),void*ctx){
 const MapValidationInput*m=mapValidationInput;
 R243CommandCall*c=r243CommandActive;
 return q&&q->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL&&m&&m->request==q&&
  m->expected&&!memcmp(m->expected,q,sizeof(*q))&&m->current==current&&m->context==ctx&&
  c&&current==r243_command_current&&(uintptr_t)ctx==c->nonce&&c->request==q&&!c->checking&&
  m->lease&&c->lease.runtime==m->lease->runtime&&c->lease.task==m->lease->task&&
  c->lease.serial==m->lease->serial&&c->lease.task&&c->lease.task->map_path_main&&
  r243_command_scope(c);
}
GscActorCatalogView R232MapValidationData(const GscRuntime*r,const GscAnimationCatalog*def,
 GscMapExecutionCertificate map,const GscEntityRef*input,int(*current)(void*),void*ctx,
 const GscActorPresenceHost*presence,uint64_t serial,const GscActorAnimationRequest*q){
 MapValidationInput *m=mapValidationInput;
 const R232ActorAnimationLease *l;
 GscActorCatalogView none={0};
 if(!m||!m->lease||!r||!input||input!=m->borrowed||current!=m->current||ctx!=m->context)return none;
 if(q!=m->request||(q&&(!m->expected||!m->serial||input!=&q->entity||
    memcmp(q,m->expected,sizeof(*q)))))return none;
 l=m->lease;
 if(q&&(q->runtime_identity!=l->instance||q->catalog_identity!=l->catalog||
    q->now_ms!=l->now||(q->method==GSC_ACTOR_ANIMATION_FLAGGED_ALL?
       !R243MapPathFlagged(q,current,ctx):m->current!=actor_animation_current||m->context!=l)))return none;
 if(l->runtime!=r||!r->map_actor_animations_enabled||
    !!r->r243_source_step_active!=!!l->faceStep||
    (l->faceStep&&(l->faceStep!=r->r243_source_step_owner||
       !r243_controller_side_current(r,input,l->faceKind)||
       (q&&(!r232_map_face_edit(l->task,q)||
        l->faceKind!=(q->method==GSC_ACTOR_ANIMATION_SET?GSC_MAP_WAKE_EYE_POSE:GSC_MAP_WAKE_FACE)))))||
    l->checking||!actor_animation_scope(l)||memcmp(input,&l->entity,sizeof(*input))||
    l->task->context_retired||l->task->depth!=m->depth||
    l->task->frames[m->depth-1].fn!=m->fn||l->task->frames[m->depth-1].pc!=m->pc)return none;
 return R232MapBindings(m,r,def,map,presence,serial,l->instance,l->catalog,q?q->animation:NULL,6);
}
static int r243_command_vm_private(const void*p,size_t n){
 return Cod1ModelStringOverlap(p,n,&mapValidationInput,sizeof(mapValidationInput))||
 (mapValidationInput&&Cod1ModelStringOverlap(p,n,mapValidationInput,sizeof(*mapValidationInput)))||
 Cod1ModelStringOverlap(p,n,&r243CommandActive,sizeof(r243CommandActive))||
 Cod1ModelStringOverlap(p,n,&r243CommandNonce,sizeof(r243CommandNonce))||
 (r243CommandActive&&Cod1ModelStringOverlap(p,n,r243CommandActive,sizeof(*r243CommandActive)));
}
static int r243_command_scope(R243CommandCall*c){
 GscRuntime*r;Task*t;int found=0;
 if(!c||c!=r243CommandActive||c->cancelled||c->lease.flagged_all!=2||
 c->expected.method!=GSC_ACTOR_ANIMATION_FLAGGED_ALL||!c->request||memcmp(c->request,&c->expected,sizeof(c->expected)))return 0;
 r=c->lease.runtime;t=c->lease.task;
 if(!actor_animation_scope(&c->lease)||!r->program->flagged_all_selected||r->program!=c->program||
 r->program->function_program_token!=c->programToken||!r237_owner_current(r,c->timeRoot))return 0;
 found=task_member(r,t);
 return found&&t->status==TASK_READY&&!t->context_retired&&t->depth==c->depth&&t->depth>0&&t->depth<=MAX_FRAMES&&
 &t->frames[t->depth-1]==c->frame&&c->frame->fn==c->fn&&c->frame->pc==c->pc;
}
static int r243_command_current(void*context){
 R243CommandCall*c=r243CommandActive;int ok;
 if(!c||(uintptr_t)context!=c->nonce||!r243_command_scope(c))return 0;
 if(c->checking){c->cancelled=1;return 0;}c->checking=1;
 ok=actor_animation_current(&c->lease)&&r243_command_scope(c);
 c->checking=0;if(!ok)c->cancelled=1;return ok;
}
int R243CommandValidationCurrent(const GscEntityRef*entity,uint64_t runtime,int now,int(*current)(void*),void*context){
 R243CommandCall*c=r243CommandActive;
 return c&&entity&&current==r243_command_current&&(uintptr_t)context==c->nonce&&
 runtime==c->expected.runtime_identity&&now==c->expected.now_ms&&
 !memcmp(entity,&c->expected.entity,sizeof(*entity))&&current(context)==1;
}
int R243CommandExactCurrent(const GscActorAnimationRequest*q,int(*current)(void*),void*context){
 R243CommandCall*c=r243CommandActive;
 return c&&q&&current==r243_command_current&&(uintptr_t)context==c->nonce&&
 !memcmp(q,&c->expected,sizeof(*q))&&current(context)==1;
}
#include "gsc_vm_r243_source_dispatch.inc"
static int animation_binding_limited(GscRuntime *r,const Value *v,int line,GscAnimationLengthRequest *out,unsigned count) {
    const AnimationNamespaceEntry *entry;
    if(!animation_namespace_value_valid(r,v)||v->kind!=V_NAMESPACED_ANIMATION)
        return rfail(r,line,"actor animation command requires a current typed animation");
    entry=&r->animation_namespace.entries[v->object-1];if(entry->catalog>=count)return rfail(r,line,"actor animation catalog outside selected namespace");
    memset(out,0,sizeof(*out));out->runtime_identity=r->array_token;out->ordinal=entry->declaration.ordinal;out->flags=entry->declaration.flags;
    strcpy(out->tree,r->animation_namespace.catalogs[entry->catalog].tree);strcpy(out->name,entry->declaration.name);return 1;
}
static int actor_animation_binding(GscRuntime *r,const Value *v,int line,GscAnimationLengthRequest *out){return animation_binding_limited(r,v,line,out,r->map_actor_animations_enabled?1:2);}
static int actor_animation_float(GscRuntime *r,const Value *v,int line,int signed_value,uint32_t *bits) {
    uint32_t magnitude;
    if(!float_arithmetic_number_bits(r,v,line,bits))return 0;magnitude=*bits&UINT32_C(0x7fffffff);
    /* A zero blend can come from -1 * sin(0). Keep the scalar bits for
     * the tree and let the method enforce any strictly positive weight. */
    if((!signed_value&&magnitude&&(*bits>>31))||((magnitude>>23)==255)||(magnitude&&!(magnitude>>23)))
        return rfail(r,line,"actor animation GetFloat requires finite normal values or zero in selected sign domain");
    return 1;
}
/* Both receiver classes read rate, blend and weight in descending order. */
static int flagged_knob_scalars(GscRuntime *r,const Value *a,int argc,int line,uint32_t *bits){
    int i;
    bits[0]=0x3f800000;bits[1]=0x3e4ccccd;bits[2]=0x3f800000;
    for(i=argc-1;i>=3;i--)if(!actor_animation_float(r,a+i,line,0,bits+(i-3)))return 0;
    return (bits[0]&0x7fffffff)?1:rfail(r,line,"flagged all restart requires positive weight");
}

/* Map trees have their own compiled row numbers. Keep the Actor catalog
 * bound to the human tree and resolve both operands against one definition. */
static int entity_knob_operands(GscRuntime *r,const Value *a,int argc,int line,GscEntityTreeRequest *q){
    const AnimationNamespaceEntry *clip,*root;
    const AnimationNamespaceCatalog *c;
    const char *end;
    if(!a||argc<3||argc>6||!r->actor_animations_enabled||!r->map_actor_animations_enabled||
       (q->method==GSC_ENTITY_FLAGGED_KNOB_ALL_RESTART?!r->flagged_all_restart_enabled:!r->flagged_all_enabled)||
       r->r243_source_step_active)
        return rfail(r,line,"entity flagged knob is unavailable");
    if(!flagged_knob_scalars(r,a,argc,line,q->origin_bits))return 0;
    if(!entity_scripted_operand(r,a+2,1,&q->root,&root)||
       !entity_scripted_operand(r,a+1,0,&q->clip,&clip)||
       !clip->catalog||root->catalog!=clip->catalog)
        return rfail(r,line,"entity flagged knob requires a retained leaf and branch of the same tree");
    c=r->animation_namespace.catalogs+clip->catalog;
    if(a[0].kind!=V_STRING||!(end=memchr(a[0].str,0,sizeof(a[0].str)))||end==a[0].str||
       (size_t)(end-a[0].str)>=sizeof(q->notify)||!c->declared_count||!c->tree[0]||
       !memchr(c->tree,0,sizeof(c->tree))||!clip->declaration.name[0]||
       !memchr(clip->declaration.name,0,sizeof(clip->declaration.name)))
        return rfail(r,line,"entity flagged knob requires a bounded notify and a live definition");
    q->tree_index=clip->catalog+1;q->definition_identity=c->definition.identity;
    q->declared_count=c->declared_count;q->compiled_count=c->definition.count;
    q->argc=(uint32_t)argc;
    strcpy(q->tree,c->tree);strcpy(q->animation,clip->declaration.name);
    memcpy(q->notify,a[0].str,(size_t)(end-a[0].str));
    return 1;
}

/* The dynamic path keeps packed tree/row identities. A declaration
 * ordinal from a different catalog cannot stand in for a retained row.
 * GAME 370F0/37430 and 37620/379F0 use the same descending scalar reads. */
static int entity_goal_operands(GscRuntime*r,const Value*a,int argc,int line,GscEntityTreeRequest*q){
    const AnimationNamespaceEntry *clip;
    const AnimationNamespaceCatalog *c;
    unsigned op=Cod1EntityGoalOperation(q->method);
    int named=op>=COD1_PLAY_FLAGGED_ANIM,first=1+named,i;
    if(op<COD1_PLAY_SET_ANIM||!a||argc<first||argc>first+3||!r->actor_animations_enabled||
       !r->map_actor_animations_enabled||r->r243_source_step_active)
        return rfail(r,line,"entity animation goal is unavailable");
    q->origin_bits[0]=q->origin_bits[2]=0x3f800000;
    q->origin_bits[1]=0x3e4ccccd;
    for(i=argc-1;i>=first;i--)if(!actor_animation_float(r,a+i,line,0,q->origin_bits+(i-first)))return 0;
    if(named&&!(q->origin_bits[0]&0x7fffffffu))
        return rfail(r,line,"flagged animation requires positive weight");
    if(!entity_scripted_operand(r,a+named,0,&q->clip,&clip)||!clip->catalog)
        return rfail(r,line,"entity animation requires a retained dynamic leaf");
    c=r->animation_namespace.catalogs+clip->catalog;
    if(!c->declared_count||!c->tree[0]||!memchr(c->tree,0,sizeof(c->tree))||
       !clip->declaration.name[0]||!memchr(clip->declaration.name,0,sizeof(clip->declaration.name)))
        return rfail(r,line,"entity animation definition is unavailable");
    if(named){
        const char*end;
        if(a->kind!=V_STRING||!(end=memchr(a->str,0,sizeof(a->str)))||end==a->str||
           (size_t)(end-a->str)>=sizeof(q->notify))
            return rfail(r,line,"flagged animation requires a bounded nonempty notify");
        memcpy(q->notify,a->str,(size_t)(end-a->str));
    }
    q->tree_index=clip->catalog+1;q->definition_identity=c->definition.identity;
    q->declared_count=c->declared_count;q->compiled_count=c->definition.count;
    q->argc=(uint32_t)argc;
    strcpy(q->tree,c->tree);strcpy(q->animation,clip->declaration.name);
    return 1;
}

/* 200370F0 checks the receiver before the optional descending GetFloat calls
 * and GetAnim(0). A validation callback can release the operand arena. Keep
 * only the numeric representation and typed animation identity across it. */
typedef struct {
    int kind;
    uint32_t object;
    uint64_t token;
    struct { int kind,integer,exact; int32_t value; float number; } arg[3];
} R232MapKnobOperands;
_Static_assert(sizeof(R232MapKnobOperands)<=sizeof(Value),"reuse the command's operand storage");
static void map_knob_save(R232MapKnobOperands*s,const Value*args,int argc){
    int i;
    s->kind=args[0].kind;s->object=args[0].object;s->token=args[0].object_token;
    for(i=1;i<argc;i++){
        s->arg[i-1].kind=args[i].kind;
        s->arg[i-1].integer=args[i].integer;
        s->arg[i-1].exact=args[i].integer_exact;
        s->arg[i-1].value=args[i].integer_value;
        memcpy(&s->arg[i-1].number,&args[i].number,sizeof(float));
    }
}
#if defined(_MSC_VER)
__declspec(noinline)
#endif
static int map_knob_get(GscRuntime*r,const R232MapKnobOperands*s,int argc,int line,GscActorAnimationRequest*q){
    Value v={0};
    int i;
    q->scalar_bits[0]=0x3f800000;q->scalar_bits[1]=0x3e4ccccd;q->scalar_bits[2]=0x3f800000;
    for(i=argc-2;i>=0;i--){
        uint32_t b;
        v.kind=s->arg[i].kind;v.integer=s->arg[i].integer;
        v.integer_exact=s->arg[i].exact;v.integer_value=s->arg[i].value;
        memcpy(&v.number,&s->arg[i].number,sizeof(float));
        if(!native_getfloat_numeric_bits(&v,GSC_FLOAT_ROUND_NEAREST,&b)||
           (b>>31&&(b&0x7fffffffu))||((b>>23)&255)==255||
           ((b&0x7fffffffu)&&!((b>>23)&255)))
            return rfail(r,line,"map knob GetFloat(%d) requires a finite nonnegative number",i+1);
        q->scalar_bits[i]=b;
    }
    v.kind=s->kind;v.object=s->object;v.object_token=s->token;
    return actor_animation_binding(r,&v,line,q->animation);
}
static int actor_animation_invoke(GscRuntime *r,const Value *receiver,int descriptor,const Value *args,int argc,int line) {
    MapValidationInput m={0};
    GscActorAnimationRequest q,original;R232ActorAnimationLease l;GscActorAnimationHost host;GscEntityRef borrowed;R243CommandCall command;int guarded=0;int(*call_current)(void*)=actor_animation_current;void*call_context=&l;
    char error[384];int kind=actor_animation_kind(descriptor),i,offset,ok,source=0,orientError=0,orientHold=0;union {Value angle;R232MapKnobOperands knob;} saved;const char *end;R243SourceAnimationDispatch dispatch;
    int mapKnob=r->map_actor_animations_enabled&&!r->r243_source_step_active&&
        (kind==GSC_ACTOR_ANIMATION_KNOB_RESTART||kind==GSC_ACTOR_ANIMATION_KNOB);
    if(!r->actor_animations_enabled||((kind==GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART&&!r->flagged_all_restart_enabled)||(kind==GSC_ACTOR_ANIMATION_FLAGGED_ALL&&!r->flagged_all_enabled))||!kind||!receiver||receiver->kind!=V_ENTITY||
       !entity_method_argc_valid(descriptor,argc)||(argc&&!args))return rfail(r,line,"actor animation command receiver/capability/arity unavailable");
    if(r->entity_method_busy||r->entity_field_busy||r->entity_inheritance_busy||r->entity_prepare_busy||r->entity_certificate_busy)
        return rfail(r,line,"actor animation command reentered");
    if(r->map_actor_animations_enabled&&!r->r243_source_step_active&&entity_goal_kind(kind)){
        int at=actor_animation_single_notify(kind)||kind==GSC_ACTOR_ANIMATION_FLAGGED_ALL||
            kind==GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART;
        if(argc>at&&args[at].kind==V_NAMESPACED_ANIMATION&&animation_namespace_value_valid(r,args+at)&&
           r->animation_namespace.entries[args[at].object-1].catalog)
            return entity_tree_invoke(r,receiver,descriptor,args,argc,line);
    }
    memset(&q,0,sizeof(q));q.entity=receiver->entity;q.method=kind;q.now_ms=r->now_ms;
    q.runtime_identity=r->array_token;q.catalog_identity=r->animation_namespace.identity;q.precision_bits=53;q.rounding=0;
    if(kind==GSC_ACTOR_ANIMATION_KNOB_RESTART&&!mapKnob)
        return rfail(r,line,"map knob receiver has no command owner");
    if(kind==GSC_ACTOR_ANIMATION_SET_TURRET){
        /* GAME69010 reads only GetAnim(0) on the actor's current tree.
         * Surplus arguments were evaluated by the caller. */
        if(!r->map_actor_animations_enabled||r->r243_source_step_active)
            return rfail(r,line,"SetTurretAnim requires a live map Actor");
        saved.angle=args[0];
    }else if(mapKnob)map_knob_save(&saved.knob,args,argc);
    else if(kind==GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART||kind==GSC_ACTOR_ANIMATION_FLAGGED_ALL){
        if(!flagged_knob_scalars(r,args,argc,line,q.scalar_bits))return 0;
        if(!actor_animation_binding(r,args+2,line,q.animation+1)||!actor_animation_binding(r,args+1,line,q.animation))return 0;
        if(strcmp(q.animation[0].tree,q.animation[1].tree)||!(q.animation[1].flags&GSC_ANIMATION_NODE_BRANCH)||q.animation[0].ordinal==q.animation[1].ordinal)return rfail(r,line,"flagged all restart requires distinct target and real same-catalog branch root");
        if(args[0].kind!=V_STRING||!(end=memchr(args[0].str,0,sizeof(args[0].str)))||end==args[0].str||(size_t)(end-args[0].str)>=sizeof(q.notify))return rfail(r,line,"flagged all restart requires bounded nonempty notify string");
        memcpy(q.notify,args[0].str,(size_t)(end-args[0].str));
    }else if(kind==GSC_ACTOR_ANIMATION_AIM_NODES){
        /* GAME66CF0 GetAnim(0..5, receiver tree). Only six valid current
         * typed nodes are admitted here; getter-error partial stores remain
         * outside this successful-call domain. */
        for(i=0;i<6;i++)if(!actor_animation_binding(r,args+i,line,q.animation+i))return 0;
        for(i=1;i<6;i++)if(strcmp(q.animation[0].tree,q.animation[i].tree))return rfail(r,line,"SetAimAnims requires six current same-tree animations");
    }else if(kind==GSC_ACTOR_INTERRUPT_POINT){
        /* GAME 66CB0 selects the receiver state without reading operands. */
    }else if(kind==GSC_ACTOR_ANIMATION_UPDATE_PRONE){
        for(i=0;i<2;i++)if(!actor_animation_binding(r,args+i,line,q.animation+i))return 0;
        if(strcmp(q.animation[0].tree,q.animation[1].tree))return rfail(r,line,"UpdateProne requires two current same-catalog animations");
        for(i=0;i<3;i++)if(!actor_animation_float(r,args+i+2,line,0,q.scalar_bits+i))return 0;
    }else if(kind==GSC_ACTOR_ANIMATION_ORIENT_MODE){
        /* Classify/copy only, without errors or foreign callbacks. Values may
         * be released by Actor validation; nothing below reads args again. */
        memset(&saved.angle,0,sizeof(saved.angle));
        if(!argc)orientError=1;
        else if(args[0].kind!=V_STRING){
            if(args[0].kind==V_UNDEFINED||args[0].kind==V_LOCALIZED_STRING)orientError=1;
            else orientHold=1;
        }else if(!(end=memchr(args[0].str,0,sizeof(args[0].str)))||end==args[0].str||
                 (size_t)(end-args[0].str)>=sizeof(q.notify))orientHold=1;
        else{
            memcpy(q.notify,args[0].str,(size_t)(end-args[0].str));
            if(!strcmp(q.notify,"face angle")){
                if(argc<2)orientError=2;
                else if(args[1].kind==V_NUMBER)saved.angle=args[1];
                else if(args[1].kind==V_UNDEFINED||args[1].kind==V_VECTOR||args[1].kind==V_LOCALIZED_STRING)orientError=2;
                else orientHold=2;
                if(orientError==2)q.method=GSC_ACTOR_ANIMATION_ORIENT_ERROR_PREFIX;
            }else if(!strcmp(q.notify,"face direction")){
                /* 68DD3 writes mode 1 before GetVector(1). The caller
                 * can release its operands during receiver validation. */
                if(argc<2||args[1].kind!=V_VECTOR){
                    orientError=3;q.method=GSC_ACTOR_ANIMATION_ORIENT_ERROR_PREFIX;
                }else memcpy(saved.angle.vector,args[1].vector,sizeof(saved.angle.vector));
            }else if(strcmp(q.notify,"face default")&&strcmp(q.notify,"face current")&&strcmp(q.notify,"face enemy")&&strcmp(q.notify,"face motion"))orientHold=1;
        }
    }else if(kind==GSC_ACTOR_ANIMATION_ANIM_MODE){
        if(args[0].kind!=V_STRING||!(end=memchr(args[0].str,0,sizeof(args[0].str)))||end==args[0].str||
           (size_t)(end-args[0].str)>=sizeof(q.notify))return rfail(r,line,"animation mode requires a bounded nonempty mode string");
        memcpy(q.notify,args[0].str,(size_t)(end-args[0].str));
    }else if(kind==GSC_ACTOR_ANIMATION_KNOB_ALL||kind==GSC_ACTOR_ANIMATION_KNOB_ALL_RESTART){
        if(!actor_animation_binding(r,&args[0],line,&q.animation[0])||!actor_animation_binding(r,&args[1],line,&q.animation[1]))return 0;
        if(strcmp(q.animation[0].tree,q.animation[1].tree)||!(q.animation[1].flags&GSC_ANIMATION_NODE_BRANCH)||q.animation[0].ordinal==q.animation[1].ordinal)return rfail(r,line,"SetAnimKnobAll requires distinct target and real same-catalog branch root");
        q.scalar_bits[0]=0x3f800000;q.scalar_bits[1]=0x3e4ccccd;q.scalar_bits[2]=0x3f800000;
        for(i=2;i<argc;i++)if(!actor_animation_float(r,&args[i],line,0,&q.scalar_bits[i-2]))return 0;
    }else if(kind==GSC_ACTOR_ANIMATION_PRONE_NODES){
        for(i=0;i<2;i++)if(!actor_animation_float(r,&args[i],line,1,&q.scalar_bits[i]))return 0;
        for(i=0;i<3;i++)if(!actor_animation_binding(r,&args[i+2],line,&q.animation[i]))return 0;
    }else if(kind==GSC_ACTOR_ANIMATION_ENTER_PRONE||kind==GSC_ACTOR_ANIMATION_EXIT_PRONE){
        if(!actor_animation_float(r,&args[0],line,0,&q.scalar_bits[0]))return 0;
    }else {
        offset=actor_animation_single_notify(kind);
        if(offset){
            if(args[0].kind!=V_STRING||!(end=memchr(args[0].str,0,sizeof(args[0].str)))||end==args[0].str||
               (size_t)(end-args[0].str)>=sizeof(q.notify))return rfail(r,line,"flagged animation requires a bounded nonempty notify string");
            memcpy(q.notify,args[0].str,(size_t)(end-args[0].str));
        }
        if(!actor_animation_binding(r,&args[offset],line,&q.animation[0]))return 0;
        if(kind==GSC_ACTOR_ANIMATION_CLEAR){if(!actor_animation_float(r,&args[1],line,0,&q.scalar_bits[0]))return 0;}
        else {
            q.scalar_bits[0]=UINT32_C(0x3f800000);q.scalar_bits[1]=UINT32_C(0x3e4ccccd);q.scalar_bits[2]=UINT32_C(0x3f800000);
            for(i=offset+1;i<argc;i++)if(!actor_animation_float(r,&args[i],line,0,&q.scalar_bits[i-offset-1]))return 0;
        }
    }
    if((kind==GSC_ACTOR_ANIMATION_FLAGGED_SET||kind==GSC_ACTOR_ANIMATION_FLAGGED_SET_RESTART)&&
       (!r->map_actor_animations_enabled||r->r243_source_step_active||!(q.scalar_bits[0]&0x7fffffffu)))
        return rfail(r,line,"named SetAnim requires a current map and positive weight");
    /* All arguments/resource metadata are copied before any borrowed callback.
     * A cancelled task may release its argument arena during that callback. */
    original=q;host=r->actor_animations;memset(&l,0,sizeof(l));l.runtime=r;l.task=r->executing_task;
    l.serial=l.task?l.task->serial:0;l.instance=r->array_token;l.catalog=r->animation_namespace.identity;l.now=r->now_ms;l.entity=q.entity;l.host=host;l.flagged_all=kind==GSC_ACTOR_ANIMATION_FLAGGED_ALL?2:kind==GSC_ACTOR_ANIMATION_FLAGGED_ALL_RESTART;
    if(kind==GSC_ACTOR_ANIMATION_FLAGGED_ALL&&!r->r243_source_step_active){
      if(r243CommandActive||r243CommandNonce==UINTPTR_MAX||!l.task||l.task->depth<=0||l.task->depth>MAX_FRAMES)return rfail(r,line,"method12 sealed call unavailable");
      memset(&command,0,sizeof(command));command.lease=l;command.expected=q;command.request=&q;
      command.program=r->program;command.programToken=r->program->function_program_token;
      command.timeRoot=r237_owner_stamp(r);command.depth=l.task->depth;command.frame=&l.task->frames[l.task->depth-1];
      command.fn=command.frame->fn;command.pc=command.frame->pc;command.nonce=++r243CommandNonce;
      r243CommandActive=&command;guarded=1;call_current=r243_command_current;call_context=(void*)(uintptr_t)command.nonce;
    }
    borrowed=q.entity;r->entity_method_busy=1;
    if(!call_current(call_context))goto retired;
    error[0]=0;
    if(r->map_actor_animations_enabled){
        Task*t=l.task;
        if(mapValidationInput||!t||t->depth<=0||t->depth>MAX_FRAMES)goto retired;
        /* Pin the waking controller and edit kind across validation and
         * invoke. GAME checks the clip, facial group and live frame. */
        if(r->r243_source_step_active&&r232_map_face_edit(t,&q)){
            l.faceKind=kind==GSC_ACTOR_ANIMATION_SET?GSC_MAP_WAKE_EYE_POSE:GSC_MAP_WAKE_FACE;
            if(r243_controller_side_current(r,&q.entity,l.faceKind))l.faceStep=r->r243_source_step_owner;
        }
        m.lease=&l;m.borrowed=&borrowed;m.current=call_current;m.context=call_context;
        m.program=gsc_runtime_program_identity(r);m.depth=t->depth;
        m.fn=t->frames[m.depth-1].fn;m.pc=t->frames[m.depth-1].pc;
        mapValidationInput=&m;
        ok=host.validate(host.user,&borrowed,l.instance,l.now,error,sizeof(error),call_current,call_context);
        mapValidationInput=NULL;
        error[sizeof(error)-1]=0;
        if(!call_current(call_context))goto retired;
        /* The two outer current checks can retire an Actor without changing
         * its entity. Close with the exact callback-free GAME serial reader
         * selected for this map. No proof survives into invoke. */
        if(ok==1&&(!m.serial||!m.presence.current||
           m.presence.current(m.presence.user,&borrowed,m.serial)!=1))goto retired;
    }else{
        ok=host.validate(host.user,&borrowed,l.instance,l.now,error,sizeof(error),call_current,call_context);
        error[sizeof(error)-1]=0;
        if(!call_current(call_context))goto retired;
    }
    if(ok!=1||memcmp(&borrowed,&q.entity,sizeof(borrowed)))goto refused;
    if(kind==GSC_ACTOR_ANIMATION_SET_TURRET){
        if(!actor_animation_binding(r,&saved.angle,line,q.animation)){r->entity_method_busy=0;return 0;}
        original=q;
    }else if(mapKnob){
        if(!map_knob_get(r,&saved.knob,argc,line,&q)){r->entity_method_busy=0;return 0;}
        original=q;
    }
    if(kind==GSC_ACTOR_ANIMATION_ORIENT_MODE){
        if(orientError==1){r->entity_method_busy=0;return rfail(r,line,"OrientMode GetConstString(0) failed");}
        if(orientHold){r->entity_method_busy=0;return rfail(r,line,orientHold==2?
            "OrientMode STRING GetFloat conversion HOLD (not a native getter failure)":
            "OrientMode GetConstString coercion or mode outside selected domain HOLD");}
        if(!orientError&&!strcmp(q.notify,"face direction")){
            memcpy(q.scalar_bits,saved.angle.vector,sizeof(q.scalar_bits));
            for(i=0;i<3;i++)if((q.scalar_bits[i]&0x7f800000u)==0x7f800000u){
                r->entity_method_busy=0;return rfail(r,line,"face direction requires a finite vector");
            }
            original=q;
        }else if(!orientError&&!strcmp(q.notify,"face angle")){
            if(!actor_animation_float(r,&saved.angle,line,1,q.scalar_bits)||
               (q.scalar_bits[0]&0x7fffffffu)>0x49742400u){r->entity_method_busy=0;return rfail(r,line,"face angle requires one finite bounded angle (port domain HOLD)");}
            original=q;
        }
    }
    source=r->r243_source_step_active&&!l.faceStep;
    if(source&&r243CommandActive){r->entity_method_busy=0;return rfail(r,line,"source animation conflicts with an outstanding ordinary command");}
    if(source&&!r243_source_begin(r,&l,&q,&dispatch))goto retired;
    if(kind==GSC_ACTOR_ANIMATION_ANIM_MODE && r->map_actor_animations_enabled && !source &&
       r->r237_frame_open && !(l.task&&l.task->map_path_main)) {
        if(mapModeLease)goto retired;
        mapModeLease=&l;mapModeInput=&q;mapModeExpected=&original;
        error[0]=0;
        ok=host.invoke(host.user,&q,error,sizeof(error),call_current,call_context);
        mapModeLease=NULL;mapModeInput=mapModeExpected=NULL;
        error[sizeof(error)-1]=0;
    } else if(r->map_actor_animations_enabled&&!source&&(!guarded||(l.task&&l.task->map_path_main))) {
        if(mapValidationInput||!m.serial||m.lease!=&l)goto retired;
        m.borrowed=&q.entity;m.request=&q;m.expected=&original;
        mapValidationInput=&m;
        error[0]=0;ok=host.invoke(host.user,&q,error,sizeof(error),call_current,call_context);
        mapValidationInput=NULL;
        error[sizeof(error)-1]=0;
    } else {
        error[0]=0;ok=host.invoke(host.user,&q,error,sizeof(error),call_current,call_context);error[sizeof(error)-1]=0;
    }
    if(!call_current(call_context))goto retired;
    if(ok!=1||memcmp(&q,&original,sizeof(q)))goto refused;
    if(orientError==2||orientError==3){
        /* Host1 acknowledges only the two committed stores. The original
         * script call still fails; no angle setter or success continuation. */
        if(source){int accepted=r243_source_end(r,&dispatch,1);source=0;if(!accepted)goto refused;}
        r->entity_method_busy=0;
        if(orientError==3)return rfail(r,line,"OrientMode GetVector(1) failed after committed face-direction prefix");
        return rfail(r,line,"OrientMode GetFloat(1) failed after committed face-angle prefix");
    }
    if(source){int accepted=r243_source_end(r,&dispatch,1);source=0;if(!accepted)goto refused;}
    if(guarded)r243CommandActive=NULL;r->entity_method_busy=0;return 1;
retired:if(source&&r->r243_source_dispatch==&dispatch)r243_source_end(r,&dispatch,0);if(guarded)r243CommandActive=NULL;r->entity_method_busy=0;return r->error[0]?0:rfail(r,line,"actor animation task/entity/resources retired");
refused:if(source&&r->r243_source_dispatch==&dispatch)r243_source_end(r,&dispatch,0);if(guarded)r243CommandActive=NULL;r->entity_method_busy=0;return rfail(r,line,"actor animation host refused or changed command: slot=%u generation=%u method=%d ordinal=%u notify=%.63s precision=%d rounding=%d %s",original.entity.slot,original.entity.generation,(int)original.method,original.animation[0].ordinal,original.notify,original.precision_bits,original.rounding,error);
}
