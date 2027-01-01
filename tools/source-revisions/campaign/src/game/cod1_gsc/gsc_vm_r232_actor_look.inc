#include "gsc_actor_hit14.h"
/* Explicit immediate-command capability. The VM supplies no prone physics,
 * tree state, notify completion or successful replacement implementation. */
int gsc_program_select_r232_actor_look(GscProgram *g) {
    if(!g||g->invalid||g->linked||g->module_count||!g->turret_animations_selected||
       g->actor_look_selected)return 0;g->actor_look_selected=1;return 1;
}
int gsc_runtime_select_r232_actor_look(GscRuntime *r,const GscActorLookHost *input) {
    GscActorLookHost copy;
    if(!input||!animation_namespace_quiescent(r)||!r->program->actor_look_selected||
       !r->turret_animations_enabled||!animation_namespace_scope(r)||r->actor_look_enabled||
       runtime_private_overlap(r,input,sizeof(*input)))return 0;
    copy=*input;if(!copy.validate||!copy.invoke||!anim_data_current(r,NULL)||memcmp(input,&copy,sizeof(copy)))return 0;
    r->actor_look=copy;r->actor_look_enabled=1;return 1;
}
/* Map Actor commands bind the existing native command implementation to
 * a genuine map namespace. This grants neither turret nor controller state. */
int gsc_program_select_map_actor_look(GscProgram*g){
 if(!g||g->invalid||g->linked||g->module_count||!g->animation_namespace_selected||
    !g->map_animation_names.count||strcmp(g->map_animation_names.names[0],"generic_human")||
    !g->map_actor_animations_selected||!g->native_animation_roots_selected||g->turret_animations_selected||g->actor_look_selected)return 0;
 g->actor_look_selected=g->map_actor_look_selected=1;return 1;
}
int gsc_runtime_select_map_actor_look(GscRuntime*r,const GscActorLookHost*input){
 GscActorLookHost h;
 if(!input||!animation_namespace_quiescent(r)||!r->program->map_actor_look_selected||
    !r->program->actor_look_selected||!r->program->map_animation_names.count||r->turret_animations_enabled||
    !animation_namespace_scope(r)||r->actor_look_enabled||runtime_private_overlap(r,input,sizeof(*input)))return 0;
 h=*input;if(!h.validate||!h.invoke||!anim_data_current(r,NULL)||memcmp(input,&h,sizeof(h)))return 0;
 r->actor_look=h;r->actor_look_enabled=r->map_actor_look_enabled=1;return 1;
}
typedef struct {
    GscRuntime *runtime;Task *task;uint64_t serial,instance,catalog;int now,checking;
    GscActorLookHost host;GscEntityRef entity,argument;int has_argument;uint64_t tagTopology,tagRevision;
    const void*tagStep,*tagVehicleLease;
    const GscActorLookRequest *melee,*shot,*expected,*move,*stop;
    GscEntityRef hull;
    int hullDamage,hullLethal;
    /* One record per trace, including the initial ray (depth 0..12).
     * This list belongs to one VM invocation and never crosses the public ABI. */
    struct { GscEntityRef owner,released; int amount,lethal,afterPlayer; unsigned segment; } struck[13];
    unsigned strikes;
    int strikeMethod;
    int line,delivering;
} R232ActorLookLease;
static int actor_look_scope(const R232ActorLookLease *l) {
    GscRuntime *r=l->runtime;
    return r&&!r->error[0]&&r->actor_look_enabled&&r->entity_method_busy&&
        r->array_token==l->instance&&r->animation_namespace.identity==l->catalog&&animation_namespace_scope(r)&&
        r->now_ms==l->now&&r->executing_task==l->task&&l->task&&l->task->serial==l->serial&&l->task->status!=TASK_DEAD&&
        !memcmp(&r->actor_look,&l->host,sizeof(l->host));
}
static int actor_look_current(void *context) {
    R232ActorLookLease *l=context;GscRuntime *r=l->runtime;int ok;
    if(!actor_look_scope(l)||!r243_source_runtime_current(r))return 0;
    if(l->checking)return rfail(r,0,"actor animation current callback reentered");l->checking=1;
    ok=entity_task_current(r)&&actor_look_scope(l);
    if(ok&&r->readonly_context.frame_active&&readonly_context_selected(r,l->task)){
        int direct=r->map_actor_look_enabled&&actor_same_native_reader(r,l->task,&l->entity);
        int alive=actor_readonly_entity_live(r,&l->entity)&&actor_look_scope(l)&&
            (!l->has_argument||actor_readonly_entity_live(r,&l->argument));
        ok=(direct&&alive&&actor_look_scope(l))||
            (entity_task_current(r)&&actor_look_scope(l)&&alive);
    }else if(ok)ok=anim_data_current(r,l->task)&&actor_look_scope(l)&&
        state_entity_live(r,&l->entity)==1&&actor_look_scope(l)&&
        (!l->has_argument||state_entity_live(r,&l->argument)==1)&&actor_look_scope(l)&&entity_task_current(r)&&actor_look_scope(l);
    l->checking=0;return ok&&r243_source_runtime_current(r);
}
/* GAME 44170 posts damage before testing the trigger or striking a body.
 * Deliver on the existing invocation. No nested scheduler or Session entry.
 * Only queue overflow uses the one-argument synchronous trigger notice. */
static int actor_look_brush(int(*current)(void*),void*ctx,const GscActorLookRequest*q,
 const GscEntityRef*trigger,int method,int action,int damage){
    R232ActorLookLease*l=ctx;
    GscRuntime*r;
    GscEntityRef hit;
    Value values[2]={{0}};
    int ok,count;
    if(current!=actor_look_current||!l||l->checking||!q||!trigger||damage<0||
       !l->expected||l->delivering||q->method!=method||
       memcmp(q,l->expected,sizeof(*q))||memcmp(&l->entity,&q->entity,sizeof(l->entity))||
       !trigger->generation||trigger->epoch!=l->entity.epoch||trigger->slot==l->entity.slot||
       !(r=l->runtime)||!r->map_actor_look_enabled||!r->event_payloads_enabled||
       !r->endon_enabled||!r->r237_frame_buckets_enabled)return 0;
    if(method==GSC_ACTOR_LOOK_MELEE){
        if(l->melee!=q||action!=SH_DAMAGE)return 0;
    }else{
        if(method!=GSC_ACTOR_LOOK_SHOOT||l->shot!=q||l->strikes||l->hullDamage)return 0;
        if(action==SH_DAMAGE?damage<=0:action!=SH_TRIGGER||damage!=0)return 0;
    }
    hit=*trigger;
    l->delivering=1;
    count=action==SH_DAMAGE?2:1;
    if(count==2){values[0].kind=V_NUMBER;values[0].number=(float)damage;}
    values[count-1].kind=V_ENTITY;values[count-1].entity=l->entity;
    ok=actor_look_current(l)&&state_entity_live(r,&hit)==1&&actor_look_current(l)&&
       !memcmp(&hit,trigger,sizeof(hit))&&!memcmp(q,l->expected,sizeof(*q))&&
       payload_deliver(r,&hit,count==2?"damage":"trigger",values,count,l->line)>=0&&
       actor_look_current(l)&&state_entity_live(r,&hit)==1&&actor_look_current(l)&&
       !memcmp(&hit,trigger,sizeof(hit))&&!memcmp(q,l->expected,sizeof(*q));
    l->delivering=0;
    return ok;
}
int R232MapMeleeDamage(int(*current)(void*),void*ctx,const GscActorLookRequest*q,
 const GscEntityRef*trigger,int damage){
 return actor_look_brush(current,ctx,q,trigger,GSC_ACTOR_LOOK_MELEE,SH_DAMAGE,damage);
}
int R232MapShotBrush(int(*current)(void*),void*ctx,const GscActorLookRequest*q,
 const GscEntityRef*trigger,int action,int damage){
 return actor_look_brush(current,ctx,q,trigger,GSC_ACTOR_LOOK_SHOOT,action,damage);
}
/* 492B2 can reach a vehicle after the player. Keep one terminal hull
 * on the invocation, outside the fixed-size player reply. No task wakes
 * until GAME has committed both contacts and Session accepts the reply. */
int R232MapVehicleBullet(int(*current)(void*),void*ctx,const GscActorLookRequest*q,
                         const GscEntityRef*vehicle,int damage,int lethal){
    R232ActorLookLease*l=ctx;
    GscRuntime*r;
    GscEntityRef hit;
    int ok;
    if(current!=actor_look_current||!l||l->checking||!q||!vehicle||damage<=0||
       (lethal!=0&&lethal!=1)||l->shot!=q||!l->expected||l->delivering||l->hullDamage||
       q->method!=GSC_ACTOR_LOOK_SHOOT||memcmp(q,l->expected,sizeof(*q))||
       memcmp(&l->entity,&q->entity,sizeof(l->entity))||
       !vehicle->slot||!vehicle->generation||vehicle->epoch!=l->entity.epoch||
       vehicle->slot==l->entity.slot||!(r=l->runtime)||!r->map_actor_look_enabled||
       !r->event_payloads_enabled||!r->endon_enabled||!r->r237_frame_buckets_enabled)return 0;
    hit=*vehicle;
    l->delivering=1;
    ok=actor_look_current(l)&&state_entity_live(r,&hit)==1&&actor_look_current(l)&&
       !memcmp(&hit,vehicle,sizeof(hit))&&!memcmp(q,l->expected,sizeof(*q));
    l->delivering=0;
    if(ok){l->hull=hit;l->hullDamage=damage;l->hullLethal=lethal;}
    return ok;
}
/* Stage physical contacts without delivering an event from the middle
 * of a GAME callback. A melee swing stops at its first body. */
int R232MapActorBullet(int(*current)(void*),void*ctx,const GscActorLookRequest*q,
                       const GscEntityRef*victim,int amount,int lethal,int afterPlayer,const GscEntityRef*gun,
                       unsigned segment){
    R232ActorLookLease*l=ctx;
    GscRuntime*r;
    GscEntityRef hit,released={0};
    int ok;
    unsigned n;
    if(current!=actor_look_current||!l||l->checking||!q||!victim||amount<=0||
       (unsigned)lethal>1||(unsigned)afterPlayer>1||!l->expected||
       l->delivering||l->hullDamage||(n=l->strikes)>=13||
       (q->method==GSC_ACTOR_LOOK_MELEE?(l->melee!=q||l->shot||afterPlayer||n||segment):
        (q->method!=GSC_ACTOR_LOOK_SHOOT||l->shot!=q||l->melee||!segment||segment>13))||
       (n&&l->strikeMethod!=q->method)||memcmp(q,l->expected,sizeof(*q))||
       memcmp(&l->entity,&q->entity,sizeof(l->entity))||
       !victim->slot||!victim->generation||victim->epoch!=l->entity.epoch||
       victim->slot==l->entity.slot||!(r=l->runtime)||!r->map_actor_look_enabled||
       !r->event_payloads_enabled||!r->endon_enabled||!r->r237_frame_buckets_enabled)return 0;
    if(gun){
        if(lethal||!gun->slot||!gun->generation||gun->epoch!=victim->epoch||
           gun->slot==l->entity.slot||gun->slot==victim->slot)return 0;
        released=*gun;
    }
    for(unsigned i=0;i<n;++i)
        if(l->struck[i].segment>=segment||l->struck[i].afterPlayer>afterPlayer||
           (l->struck[i].owner.slot==victim->slot&&
            (l->struck[i].segment+1>=segment||memcmp(&l->struck[i].owner,victim,sizeof(*victim))))||
           l->struck[i].released.slot==victim->slot||
           (gun&&(l->struck[i].owner.slot==released.slot||l->struck[i].released.slot==released.slot)))return 0;
    hit=*victim;
    l->delivering=1;
    ok=actor_look_current(l)&&state_entity_live(r,&hit)==1&&
       (!gun||(state_entity_live(r,&released)==1&&!memcmp(&released,gun,sizeof(released))))&&
       actor_look_current(l)&&!memcmp(&hit,victim,sizeof(hit))&&!memcmp(q,l->expected,sizeof(*q));
    l->delivering=0;
    if(!ok||l->strikes!=n)return 0;
    l->struck[n].owner=hit;l->struck[n].amount=amount;l->struck[n].lethal=lethal;
    l->struck[n].afterPlayer=afterPlayer;l->struck[n].released=released;
    l->struck[n].segment=segment;
    l->strikeMethod=q->method;
    ++l->strikes;
    return 1;
}
static int actor_look_hit(GscRuntime*r,const GscEntityRef*victim,const GscEntityRef*attacker,
                          int damage,int lethal,int line){
    Value payload[2]={{0}};
    payload[0].kind=V_NUMBER;payload[0].number=(float)damage;
    payload[1].kind=V_ENTITY;payload[1].entity=*attacker;
    if(payload_deliver(r,victim,"damage",payload,2,line)<0)return 0;
    return !lethal||payload_deliver(r,victim,"death",payload+1,1,line)>=0;
}
/* Validate all receivers before waking the first one. Each damage
 * precedes its own death. A vehicle terminates a penetrating shot. */
static int actor_look_hits(R232ActorLookLease*l,const GscActorLookReply*reply,int kind,int line){
    GscRuntime*r=l->runtime;
    GscEntityRef player={0};
    int amount=0;
    if(reply->kind==GSC_ACTOR_LOOK_RESULT_VOID){
        if(reply->boolean||reply->vector_bits[0]||reply->vector_bits[1]||reply->vector_bits[2])return 0;
        if(!l->hullDamage&&!l->strikes)return 1;
    }else if(!GscActorHit14Read(reply,&l->entity,&player,&amount))return 0;
    if(!r->map_actor_look_enabled||!r->event_payloads_enabled||!r->endon_enabled||
       !r->r237_frame_buckets_enabled||(amount&&state_entity_live(r,&player)!=1)||
       (l->hullDamage&&(kind!=GSC_ACTOR_LOOK_SHOOT||state_entity_live(r,&l->hull)!=1))||
       !actor_look_current(l))return 0;
    if(l->strikes){
        if(kind!=l->strikeMethod||
           (kind==GSC_ACTOR_LOOK_MELEE?(l->strikes!=1||amount||l->hullDamage):
            (kind!=GSC_ACTOR_LOOK_SHOOT||l->strikes>13))||
           l->strikes+(amount!=0)+(l->hullDamage!=0)>13)return 0;
        for(unsigned i=0;i<l->strikes;++i){
            const GscEntityRef*gun=&l->struck[i].released;
            if((l->struck[i].afterPlayer&&!amount)||
               (l->hullDamage&&l->struck[i].owner.slot==l->hull.slot)||
               (gun->epoch&&(l->struck[i].lethal||(l->hullDamage&&l->hull.slot==gun->slot)||
                             state_entity_live(r,gun)!=1))||
               state_entity_live(r,&l->struck[i].owner)!=1)return 0;
        }
        if(!actor_look_current(l))return 0;
    }
    for(unsigned i=0;i<=l->strikes;++i){
        if(amount&&(i==l->strikes||l->struck[i].afterPlayer)){
            if((i&&(!actor_look_current(l)||state_entity_live(r,&player)!=1))||
               !actor_look_hit(r,&player,&l->entity,amount,reply->kind==GSC_ACTOR_LOOK_RESULT_LETHAL,line))return -1;
            amount=0;
        }
        if(i==l->strikes)break;
        if(((i||l->struck[i].afterPlayer)&&(!actor_look_current(l)||state_entity_live(r,&l->struck[i].owner)!=1))||
           !actor_look_hit(r,&l->struck[i].owner,&l->entity,l->struck[i].amount,l->struck[i].lethal,line))return -1;
        if(l->struck[i].released.epoch){
            const GscEntityRef*gun=&l->struck[i].released;
            /* The gun changes hands after this damage and before the next
             * penetrating contact, never by recursively entering Session. */
            if(!actor_look_current(l)||state_entity_live(r,gun)!=1||
               entity_notify_internal(r,gun,"turretownerchange")<0||r->error[0])return -1;
        }
    }
    if(l->hullDamage&&(((player.generation||l->strikes)&&(!actor_look_current(l)||state_entity_live(r,&l->hull)!=1))||
       !actor_look_hit(r,&l->hull,&l->entity,l->hullDamage,l->hullLethal,line)))return -1;
    return 1;
}
/* Return the exact method for both receiver validation and invocation.
 * A finishing gaze thread can outlive combat MAIN. Its state-only stop
 * cannot authorize a query, damage callback or aim command. */
int R232MapPendingLookReceiver(const GscRuntime*r,const GscEntityRef*ref,
 const GscActorLookRequest*request,int(*current)(void*),void*ctx){
 const R232ActorLookLease*l=ctx;
 const GscActorLookRequest*q;
 if(!r||!ref||!l||current!=actor_look_current||l->runtime!=r||!r->map_actor_look_enabled||
    l->checking||l->shot||l->delivering||!(q=l->expected)||
    !actor_look_scope(l)||l->task->context_retired)return 0;
 if(request){
  if(q->method==GSC_ACTOR_LOOK_STOP){
   if(l->stop!=request||l->move||l->melee)return 0;
  }else if(q->method==GSC_ACTOR_LOOK_MELEE){
   if(l->melee!=request||l->move||l->stop)return 0;
  }else if(q->method!=GSC_ACTOR_LOOK_MAY_MOVE||l->move!=request||l->melee||l->stop)return 0;
  if(memcmp(q,request,sizeof(*q)))return 0;
 }else if(l->move||l->melee||l->stop||
    (q->method!=GSC_ACTOR_LOOK_STOP&&q->method!=GSC_ACTOR_LOOK_CAN_SHOOT&&q->method!=GSC_ACTOR_LOOK_SHOOT&&
     q->method!=GSC_ACTOR_LOOK_MAY_MOVE&&q->method!=GSC_ACTOR_LOOK_MELEE))return 0;
 return q->runtime_identity==l->instance&&q->catalog_identity==l->catalog&&q->now_ms==l->now&&
    !memcmp(&l->entity,ref,sizeof(*ref))&&!memcmp(&q->entity,ref,sizeof(*ref))?q->method:0;
}
/* The actor command and model query use distinct views. Neither
 * receiver proof can substitute for the other. */
static int map_look_nodes_current(void*ctx){
 const MapValidationInput*m=mapValidationInput;
 return m&&!m->lease&&m->current==map_look_nodes_current&&ctx==m->context&&actor_look_current(ctx);
}
int R232MapLookCaller(int(*current)(void*)){
 return current==map_look_nodes_current;
}
static int r243_controller_look_current(const GscRuntime*,const GscEntityRef*);
static int r243_controller_vehicle_tag_current(const GscRuntime*,const GscEntityRef*,const void*);
static int actor_look_step_begin(R232ActorLookLease*l,int mapTag){
 const GscRuntime*r=l->runtime;
 if(!r->r243_source_step_active)return 1;
 if(!mapTag)return 0;
 if(!r243_controller_look_current(r,&l->entity)){
  if(!r243_controller_vehicle_tag_current(r,&l->entity,r->r243_source_step_lease))return 0;
  l->tagVehicleLease=r->r243_source_step_lease;
 }
 l->tagStep=r->r243_source_step_owner;
 return 1;
}
static int actor_look_step_current(const R232ActorLookLease*l){
 const GscRuntime*r=l->runtime;
 if(!l->tagStep)return !r->r243_source_step_active&&!l->tagVehicleLease;
 return l->tagStep==r->r243_source_step_owner&&
    (l->tagVehicleLease?r243_controller_vehicle_tag_current(r,&l->entity,l->tagVehicleLease):
     r243_controller_look_current(r,&l->entity));
}
/* The immutable VM request selects the receiver class before validation.
 * A slot can retain a prior class receipt through many allocations.
 * Method identity alone grants neither an Actor nor a model. */
int R232MapLookMethod(const GscRuntime*r,const GscEntityRef*input,
 int(*current)(void*),void*ctx,const GscActorLookRequest*q){
 const MapValidationInput*m=mapValidationInput;
 const R232ActorLookLease*l;
 const GscActorLookRequest*request;
 if(!m||m->lease||!r||!input||input!=m->borrowed||current!=map_look_nodes_current||
    m->current!=current||!ctx||ctx!=m->context||q!=m->look||!(request=m->lookExpected)||
    (request->method!=GSC_ACTOR_LOOK_NODES&&request->method!=GSC_ACTOR_LOOK_AIM_AT_POS&&!actor_look_tag(request->method)))return 0;
 l=ctx;
 if(l->runtime!=r||!r->map_actor_look_enabled||!r->map_actor_animations_enabled||
    (l->tagStep&&!actor_look_tag(request->method))||!actor_look_step_current(l)||
    l->checking||!actor_look_scope(l)||l->task->context_retired||
    m->depth<=0||m->depth>MAX_FRAMES||l->task->depth!=m->depth||
    l->task->frames[m->depth-1].fn!=m->fn||l->task->frames[m->depth-1].pc!=m->pc||
    !m->program||gsc_runtime_program_identity(r)!=m->program||
    memcmp(input,&l->entity,sizeof(*input))||memcmp(input,&request->entity,sizeof(*input))||
    request->runtime_identity!=l->instance||request->catalog_identity!=l->catalog||
    request->now_ms!=l->now||(q&&(!m->serial||input!=&q->entity||memcmp(q,request,sizeof(*q)))))return 0;
 return request->method;
}
/* A late spawn runs animscripts/init synchronously. Its look thread has
 * its own task, but must still address the allocation issued to that INIT.
 * The animation lease serial was observed during the first presence read. */
int R232MapSpawnLook(const GscRuntime*r,const GscEntityRef*input,
 int(*current)(void*),void*ctx,const GscActorLookRequest*q){
 const MapValidationInput*m=mapValidationInput;
 if(!q||R232MapLookMethod(r,input,current,ctx,q)!=GSC_ACTOR_LOOK_NODES)return 0;
 return r->factory_init_entry&&r->factory_init_serial&&r->entity_sequence_busy&&
    r->actor_spawn_preparing&&r->actor_spawn_preparing->serial==r->actor_spawn_preparing_serial&&
    r->actor_spawn_init_used&&r->actor_spawn_issued.current&&
    r->actor_spawn_issued.serial==m->serial&&
    state_ref_equal(input,&r->actor_spawn_issued.owner)&&
    state_ref_equal(input,&r->factory_init_entry->entity);
}
/* A model tag is an entity read, never an Actor presence or an ordinal.
 * The two borrowed scopes share one model lease at this instruction. */
int R232MapTagOwner(const GscRuntime*r,GscMapExecutionCertificate map,
 const GscEntityRef*input,int(*current)(void*),void*ctx,const GscActorLookRequest*q,
 uint64_t program,uint64_t lease,uint64_t topology,uint64_t revision,int initialVehicle,int vehicle){
 MapValidationInput*m=mapValidationInput;
 R232ActorLookLease*l=ctx;
 int method=R232MapLookMethod(r,input,current,ctx,q);
 /* Zero is a sealed initial vehicle revision, never a wildcard.
  * The nonzero allocation serial marks an initialized receipt. */
 if(!method||!actor_look_tag(method)||initialVehicle!=(!revision)||
    (vehicle!=0&&vehicle!=1)||(!vehicle&&(initialVehicle||l->tagVehicleLease))||
    !lease||!topology||!program||m->program!=program||
    r->animation_namespace_busy||r->animation_namespace.map_certificate.receipt!=map.receipt||
    r->animation_namespace.map_certificate.current!=map.current||input->epoch!=map.receipt)return 0;
 if(!m->serial){
  if(q)return 0;
  m->serial=lease;l->tagTopology=topology;l->tagRevision=revision;
 }
 return m->serial==lease&&l->tagTopology==topology&&l->tagRevision==revision;
}
GscActorCatalogView R232MapLookData(const GscRuntime*r,const GscAnimationCatalog*def,
 GscMapExecutionCertificate map,const GscEntityRef*input,int(*current)(void*),void*ctx,
 const GscActorPresenceHost*presence,uint64_t serial,const GscActorLookRequest*q){
 MapValidationInput*m=mapValidationInput;
 const R232ActorLookLease*l=ctx;
 GscActorCatalogView none={0};
 int method=R232MapLookMethod(r,input,current,ctx,q);
 if(method!=GSC_ACTOR_LOOK_NODES&&method!=GSC_ACTOR_LOOK_AIM_AT_POS)return none;
 return R232MapBindings(m,r,def,map,presence,serial,l->instance,l->catalog,q?q->animation:NULL,3);
}
#include "gsc_vm_r402_source_look.inc"
static int actor_look_invoke(GscRuntime *r,const Value *receiver,int descriptor,const Value *args,int argc,int line,Value *out){
    GscActorLookRequest q,original;GscActorLookReply reply;R232ActorLookLease l;GscActorLookHost host;GscEntityRef borrowed;
    R402SourceLookDispatch dispatch;int source=0;
    MapValidationInput m={0};int mapNodes,mapTag,invoking=0;
    Value value;char error[384];int kind=actor_look_kind(descriptor),i,ok;const char *end;
    if(!r->actor_look_enabled||!kind||!receiver||receiver->kind!=V_ENTITY||!entity_method_argc_valid(descriptor,argc)||(argc&&!args))
        return rfail(r,line,"actor look receiver/capability/arity unavailable");
    if(r->entity_method_busy||r->entity_field_busy||r->entity_inheritance_busy||r->entity_prepare_busy||r->entity_certificate_busy)
        return rfail(r,line,"actor look command reentered");
    memset(&q,0,sizeof(q));memset(&value,0,sizeof(value));memset(&reply,0xff,sizeof(reply));
    q.entity=receiver->entity;q.method=kind;q.now_ms=r->now_ms;q.runtime_identity=r->array_token;q.catalog_identity=r->animation_namespace.identity;q.precision_bits=53;
    if(kind==GSC_ACTOR_LOOK_NODES){for(i=0;i<3;i++)if(!actor_animation_binding(r,&args[i],line,&q.animation[i]))return 0;}
    else if(kind==GSC_ACTOR_LOOK_TARGET){
        if(args[0].kind!=V_VECTOR)return rfail(r,line,"setLookAt requires a current vector");
        memcpy(q.vector_bits,args[0].vector,12);for(i=0;i<3;i++)if((q.vector_bits[i]&UINT32_C(0x7f800000))==UINT32_C(0x7f800000))return rfail(r,line,"look target vector must be finite");
        if(argc>1&&!actor_animation_float(r,&args[1],line,1,&q.scalar_bits[0]))return 0;
    }else if(kind==GSC_ACTOR_LOOK_YAW_LIMITS){
        /* Original200674E1..20067501 obtains GetFloat(1), then (0), then (2).
         * Keep each converted value in its original argument slot. */
        if(!actor_animation_float(r,&args[1],line,1,&q.scalar_bits[1])||
           !actor_animation_float(r,&args[0],line,1,&q.scalar_bits[0])||
           !actor_animation_float(r,&args[2],line,1,&q.scalar_bits[2]))return 0;
    }
    else if(kind==GSC_ACTOR_LOOK_STOP){if(argc&&!actor_animation_float(r,&args[0],line,1,&q.scalar_bits[0]))return 0;}
    else if(actor_look_tag(kind)){
        if(args[0].kind!=V_STRING||!(end=memchr(args[0].str,0,sizeof(args[0].str)))||end==args[0].str||(size_t)(end-args[0].str)>=sizeof(q.tag))return rfail(r,line,"Tag query requires a bounded nonempty actual bone name");
        memcpy(q.tag,args[0].str,(size_t)(end-args[0].str));
    }else if(kind==GSC_ACTOR_LOOK_CAN_SEE){
        if(args[0].kind!=V_ENTITY||args[0].entity.epoch!=q.entity.epoch)return rfail(r,line,"CanSee requires a current same-map target entity");q.argument=args[0].entity;
    }
    if(kind==GSC_ACTOR_TRAVERSE_MODE){
        if(args[0].kind!=V_STRING||!(end=memchr(args[0].str,0,sizeof(args[0].str)))||
           (size_t)(end-args[0].str)>=sizeof(q.tag))return rfail(r,line,"traverseMode requires a bounded string");
        memcpy(q.tag,args[0].str,(size_t)(end-args[0].str));
    }
    if(kind==GSC_ACTOR_LOOK_AIM_AT_POS){
        if(args[0].kind!=V_VECTOR)return rfail(r,line,"aimAtPos requires a target vector");
        memcpy(q.vector_bits,args[0].vector,12);
        for(i=0;i<3;i++)if((q.vector_bits[i]&0x7f800000u)==0x7f800000u)return rfail(r,line,"aimAtPos requires a finite vector");
    }
    if(kind==GSC_ACTOR_LOOK_CHECK_PRONE){
        int32_t already;
        if(args[0].kind!=V_VECTOR)return rfail(r,line,"checkProne requires origin vector");
        memcpy(q.vector_bits,args[0].vector,12);
        for(i=0;i<3;i++)if((q.vector_bits[i]&0x7f800000u)==0x7f800000u)return rfail(r,line,"checkProne origin must be finite");
        if(!actor_animation_float(r,&args[1],line,1,&q.scalar_bits[0])||!scalar_get_integer(r,&args[2],line,&already))return 0;
        memcpy(q.scalar_bits+1,&already,4);
    }
    if(kind==GSC_ACTOR_LOOK_MAY_MOVE){
        if(args[0].kind!=V_VECTOR)return rfail(r,line,"mayMoveToPoint requires a target vector");
        memcpy(q.vector_bits,args[0].vector,12);
        for(i=0;i<3;i++)if((q.vector_bits[i]&0x7f800000u)==0x7f800000u)return rfail(r,line,"mayMoveToPoint requires a finite vector");
    }
    if(kind==GSC_ACTOR_LOOK_CAN_SHOOT){
        if(args[0].kind!=V_VECTOR||(argc>1&&args[1].kind!=V_VECTOR))return rfail(r,line,"canShoot requires target and optional offset vectors");
        memcpy(q.vector_bits,args[0].vector,12);
        if(argc>1)memcpy(q.scalar_bits,args[1].vector,12);
        for(i=0;i<3;i++)if((q.vector_bits[i]&0x7f800000u)==0x7f800000u||(q.scalar_bits[i]&0x7f800000u)==0x7f800000u)return rfail(r,line,"canShoot requires finite vectors");
    }
    if(kind==GSC_ACTOR_LOOK_SHOOT){
        if(r->map_actor_look_enabled&&(!r->event_payloads_enabled||!r->endon_enabled||
           !r->r237_frame_buckets_enabled))return rfail(r,line,"shoot requires the campaign damage event queue");
        q.scalar_bits[0]=0x3f800000u;
        if(argc==1&&!actor_animation_float(r,&args[0],line,1,&q.scalar_bits[0]))return 0;
        if(argc>=2){
            if(args[1].kind!=V_VECTOR)return rfail(r,line,"shoot argument 1 must be a vector");
            q.tag[0]=1;memcpy(q.vector_bits,args[1].vector,12);
            for(i=0;i<3;i++)if((q.vector_bits[i]&0x7f800000u)==0x7f800000u)return rfail(r,line,"shoot requires a finite target vector");
        }
    }
    original=q;host=r->actor_look;memset(&l,0,sizeof(l));l.runtime=r;l.task=r->executing_task;l.serial=l.task?l.task->serial:0;
    l.instance=r->array_token;l.catalog=r->animation_namespace.identity;l.now=r->now_ms;l.entity=q.entity;l.argument=q.argument;l.has_argument=kind==GSC_ACTOR_LOOK_CAN_SEE;l.host=host;
    borrowed=q.entity;r->entity_method_busy=1;
    if(!actor_look_current(&l))goto retired;
    if(kind==GSC_ACTOR_LOOK_CAN_SEE&&(state_entity_live(r,&q.argument)!=1||!actor_look_current(&l)))goto retired;
    mapNodes=r->map_actor_look_enabled&&(kind==GSC_ACTOR_LOOK_NODES||kind==GSC_ACTOR_LOOK_AIM_AT_POS);
    mapTag=r->map_actor_look_enabled&&actor_look_tag(kind);
    error[0]=0;
    if(mapNodes||mapTag){
        Task*t=l.task;
        m.lookExpected=&original;
        if(mapValidationInput||!t||t->depth<=0||t->depth>MAX_FRAMES||
           !actor_look_step_begin(&l,mapTag))goto retired;
        m.borrowed=&borrowed;m.current=map_look_nodes_current;m.context=&l;
        m.program=gsc_runtime_program_identity(r);m.depth=t->depth;
        m.fn=t->frames[m.depth-1].fn;m.pc=t->frames[m.depth-1].pc;
        mapValidationInput=&m;
        ok=host.validate(host.user,&borrowed,l.instance,l.now,error,sizeof(error),m.current,&l);
        mapValidationInput=NULL;
    }else{
        if(r->map_actor_look_enabled&&(kind==GSC_ACTOR_LOOK_CAN_SHOOT||kind==GSC_ACTOR_LOOK_SHOOT||
           kind==GSC_ACTOR_LOOK_MAY_MOVE||kind==GSC_ACTOR_LOOK_MELEE||kind==GSC_ACTOR_LOOK_STOP))l.expected=&original;
        ok=host.validate(host.user,&borrowed,l.instance,l.now,error,sizeof(error),actor_look_current,&l);
        l.expected=NULL;
    }
    error[sizeof(error)-1]=0;
    if(!actor_look_current(&l)||(mapTag&&!actor_look_step_current(&l)))goto retired;
    if(ok!=1||memcmp(&borrowed,&q.entity,sizeof(borrowed)))goto refused;
    if(mapNodes&&(!m.serial||!m.presence.current||
       m.presence.current(m.presence.user,&borrowed,m.serial)!=1))goto retired;
    invoking=1;
    source=r->r243_source_step_active&&kind==GSC_ACTOR_LOOK_AIM_AT_POS;
    if(source&&!r402_source_begin(r,&l,&q,&dispatch))goto retired;
    error[0]=0;
    if(mapNodes||mapTag){
        if(mapValidationInput||!m.serial)goto retired;
        m.borrowed=&q.entity;m.look=&q;m.lookExpected=&original;
        mapValidationInput=&m;
        ok=host.invoke(host.user,&q,&reply,error,sizeof(error),m.current,&l);
        mapValidationInput=NULL;
    }else{
        if(kind==GSC_ACTOR_LOOK_MELEE&&r->map_actor_look_enabled){
            l.melee=&q;l.expected=&original;l.line=line;
        }else if(kind==GSC_ACTOR_LOOK_SHOOT&&r->map_actor_look_enabled){
            l.shot=&q;l.expected=&original;
        }else if(kind==GSC_ACTOR_LOOK_MAY_MOVE&&r->map_actor_look_enabled){
            l.move=&q;l.expected=&original;
        }else if(kind==GSC_ACTOR_LOOK_STOP&&r->map_actor_look_enabled){
            l.stop=&q;l.expected=&original;
        }
        ok=host.invoke(host.user,&q,&reply,error,sizeof(error),actor_look_current,&l);
        l.melee=l.shot=l.move=l.stop=l.expected=NULL;
    }
    error[sizeof(error)-1]=0;
    if(!actor_look_current(&l)||(mapTag&&!actor_look_step_current(&l)))goto retired;
    if(ok!=1||memcmp(&q,&original,sizeof(q)))goto refused;
    if(mapNodes&&m.presence.current(m.presence.user,&q.entity,m.serial)!=1)goto retired;
    if(kind==GSC_ACTOR_LOOK_SHOOT||kind==GSC_ACTOR_LOOK_MELEE){
        int hits=actor_look_hits(&l,&reply,kind,line);
        if(hits<0)goto retired;
        if(!hits)goto invalid;
    }else if(kind==GSC_ACTOR_LOOK_CAN_SEE){
        if(reply.kind!=GSC_ACTOR_LOOK_RESULT_FLOAT||reply.boolean||reply.vector_bits[1]||reply.vector_bits[2]||
           state_entity_live(r,&q.argument)!=1||!actor_look_current(&l))goto invalid;
        value.kind=V_NUMBER;memcpy(&value.number,reply.vector_bits,4);
        if(!isfinite(value.number)||value.number<0||value.number>1)goto invalid;
    }else if(kind==GSC_ACTOR_LOOK_CAN_SHOOT||kind==GSC_ACTOR_LOOK_MAY_MOVE||kind==GSC_ACTOR_LOOK_CHECK_PRONE){
        if(reply.kind!=GSC_ACTOR_LOOK_RESULT_BOOL||(reply.boolean!=0&&reply.boolean!=1)||reply.vector_bits[0]||reply.vector_bits[1]||reply.vector_bits[2]||!actor_look_current(&l))goto invalid;
        scalar_integer(&value,reply.boolean);
    }else if(kind==GSC_ACTOR_LOOK_AIM_AT_POS){
        if(reply.kind!=GSC_ACTOR_LOOK_RESULT_FLOAT||reply.boolean||reply.vector_bits[0]!=0x3dcccccdu||reply.vector_bits[1]||reply.vector_bits[2])goto invalid;
        value.kind=V_NUMBER;memcpy(&value.number,reply.vector_bits,4);
    }else if(actor_look_tag(kind)||kind==GSC_ACTOR_NEGOTIATION_END){
        if(reply.kind!=GSC_ACTOR_LOOK_RESULT_VECTOR||reply.boolean)goto invalid;
        for(i=0;i<3;i++)if((reply.vector_bits[i]&UINT32_C(0x7f800000))==UINT32_C(0x7f800000))goto invalid;
        value.kind=V_VECTOR;memcpy(value.vector,reply.vector_bits,12);
    }else if(reply.kind!=GSC_ACTOR_LOOK_RESULT_VOID||reply.boolean||reply.vector_bits[0]||reply.vector_bits[1]||reply.vector_bits[2])goto invalid;
    if(!actor_look_current(&l))goto retired;
    if(source){int accepted=r402_source_end(r,&dispatch,1);source=0;if(!accepted)goto refused;}
    r->entity_method_busy=0;if(out)*out=value;return 1;
invalid:if(source&&r->r402_source_dispatch==&dispatch)r402_source_end(r,&dispatch,0);r->entity_method_busy=0;return rfail(r,line,"actor look returned invalid typed reply or stale target");
retired:if(source&&r->r402_source_dispatch==&dispatch)r402_source_end(r,&dispatch,0);r->entity_method_busy=0;return r->error[0]?0:rfail(r,line,"actor look task/entity/resources retired");
refused:if(source&&r->r402_source_dispatch==&dispatch)r402_source_end(r,&dispatch,0);r->entity_method_busy=0;return rfail(r,line,"actor look host refused or changed request: slot=%u generation=%u method=%d phase=%s %s",original.entity.slot,original.entity.generation,(int)original.method,invoking?"invoke":"validate",error);
}
