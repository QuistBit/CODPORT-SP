#include "gsc_map_ordinary_source.h"
/* R198 opt-in task cancellation subscriptions. Their storage is independent of
 * the task's current sleep or payload wait. An executing R237 source
 * consumes its subscription without retiring a nonexistent parked stack.
 * Native VM object/thread handles and unbounded original capacities are not
 * represented here. Complete host identities prevent slot reuse retargeting. */
int gsc_program_select_endon(GscProgram *g) {
    if(!g||g->invalid||g->linked||g->endon_selected||!g->names_syntax||
       !g->scalar_switch_syntax||!g->lifetime_syntax)return 0;
    g->endon_selected=1;return 1;
}
int gsc_runtime_select_endon(GscRuntime *r) {
    if(!r||!r->program->endon_selected||r->endon_enabled||r->started||
       r->advancing||r->executing_task||r->task_count||r->error[0]||
       !r->events_enabled||!r->state_enabled||!r->lifetime_enabled||
       !r->results_enabled||r->entity_prepare_busy||r->entity_certificate_busy)return 0;
    r->endon_enabled=1;return 1;
}
/* Path and vehicle nodes share a notification bucket but have separate
 * identities. Copy the typed receiver before invoking either host. */
typedef struct {
    int scope;
    uint32_t object;
    union {GscEntityRef entity;GscVehicleNodeRef vehicle;GscNodeRef node;};
} VmEventSource;
static VmEventSource event_source(const GscEntityRef *owner,uint32_t object) {
    VmEventSource source={0};
    source.scope=owner ? EVENT_ENTITY : (object ? EVENT_STRUCT : EVENT_LEVEL);
    source.object=object;
    if(owner)source.entity=*owner;
    return source;
}
/* Map notifications often have no listener. Keep a conservative directory of
 * physical slots by source, not a second list of waiters. Retired subscriptions
 * and collisions can leave extra bits until the next task birth. All candidates
 * still run the original checks, in ascending physical order, before delivery. */
static unsigned notify_group(int scope,const GscEntityRef *owner) {
    return scope==EVENT_ENTITY ? 3u+owner->slot%(NOTIFY_GROUPS-3u)
        : scope==EVENT_LEVEL ? 0u : scope==EVENT_STRUCT ? 1u : 2u;
}
static void notify_register(GscRuntime *r,Task *task,int scope,const GscEntityRef *owner) {
    unsigned slot=(unsigned)task->notify_slot-1u;
    if(!r->lifetime_enabled||!r->expand_map_tasks)return;
    if(slot>=NOTIFY_SLOTS||slot>=(unsigned)r->task_count||task_at(r,(int)slot)!=task) {
        r->notify_untracked=1;
        return;
    }
    r->notify_sources[notify_group(scope,owner)][slot/32u]|=1u<<(slot%32u);
}
static void event_wait_commit(GscRuntime *r,Task *task) {
    notify_register(r,task,task->event_scope,&task->event_owner);
    task->status=TASK_EVENT;
}
static unsigned notify_first_bit(uint32_t bits) {
    unsigned k=0;
    if(!(bits&0xffffu)){k=16;bits>>=16;}
    if(!(bits&0xffu)){k+=8;bits>>=8;}
    if(!(bits&15u)){k+=4;bits>>=4;}
    if(!(bits&3u)){k+=2;bits>>=2;}
    return k+!(bits&1u);
}
static int notify_next(const GscRuntime *r,const VmEventSource *source,int n) {
    unsigned word;
    uint32_t bits;
    const uint32_t *row;
    if(!r->r237_frame_buckets_enabled||!r->lifetime_enabled||!r->expand_map_tasks||
       r->notify_untracked||r->task_count>NOTIFY_SLOTS||r->task_owners.tracked!=r->task_count||
       n>=r->task_count||!source)return n;
    /* Reload on every visit. No pointer or positive match survives a host call. */
    row=r->notify_sources[notify_group(source->scope,&source->entity)];
    word=(unsigned)n/32u;
    bits=row[word]&(~0u<<((unsigned)n%32u));
    while(!bits) {
        if(++word*32u>=(unsigned)r->task_count)return r->task_count;
        bits=row[word];
    }
    n=(int)(word*32u+notify_first_bit(bits));
    return n<r->task_count?n:r->task_count;
}
static void event_store_waiter(Task *task,const VmEventSource *source) {
    task->event_scope=source->scope;
    task->event_struct_id=source->object;
    if(source->scope==EVENT_VEHICLE_NODE)task->event_vehicle=source->vehicle;
    else if(source->scope==EVENT_PATH_NODE)task->event_node=source->node;
    else if(source->scope==EVENT_ENTITY)task->event_owner=source->entity;
    else memset(&task->event_owner,0,sizeof(task->event_owner));
}
static int event_subscription_matches(const EndonSubscription *s,const VmEventSource *source,const char *event) {
    return s->scope==source->scope&&s->struct_id==source->object&&!strcmp(s->event,event)&&
        (source->scope!=EVENT_ENTITY||entity_ref_equal(&s->owner,&source->entity))&&
        (source->scope!=EVENT_PATH_NODE||node_ref_equal(&s->node,&source->node))&&
        (source->scope!=EVENT_VEHICLE_NODE||vehicle_node_ref_equal(&s->vehicle,&source->vehicle));
}
static int endon_register_source(GscRuntime *r,Task *task,const VmEventSource *source,
                                 const char *event,int line) {
    int n;EndonSubscription *s;
    if(!r->endon_enabled||!task||task!=r->executing_task||task->status!=TASK_READY||
       !event||!event[0]||strlen(event)>=128)return rfail(r,line,"endon capability unavailable or invalid subscription");
    for(n=0;n<task->endon_count;n++)
        if(event_subscription_matches(task->endon+n,source,event))return 1;
    if(task->endon_count>=GSC_ENDON_CAPACITY)return rfail(r,line,"endon subscription capacity exceeded");
    s=&task->endon[task->endon_count++];memset(s,0,sizeof(*s));
    s->scope=source->scope;s->struct_id=source->object;
    if(source->scope==EVENT_VEHICLE_NODE)s->vehicle=source->vehicle;
    else if(source->scope==EVENT_PATH_NODE)s->node=source->node;
    else if(source->scope==EVENT_ENTITY)s->owner=source->entity;
    str_copy(s->event,sizeof(s->event),event);
    notify_register(r,task,s->scope,&s->owner);
    return 1;
}
static int endon_register(GscRuntime *r,Task *task,const GscEntityRef *owner,
                          const char *event,int line,uint32_t object) {
    VmEventSource source=event_source(owner,object);
    return endon_register_source(r,task,&source,event,line);
}
static int endon_position(const GscRuntime *r,const Task *task,
                          const VmEventSource *source,const char *event) {
    int k;if(!r->endon_enabled||task->status==TASK_DEAD)return -1;
    for(k=0;k<task->endon_count;k++)
        if(event_subscription_matches(task->endon+k,source,event))return k;
    return -1;
}
static int endon_matches_owner(const GscRuntime *r,const Task *task,
                         const GscEntityRef *owner,const char *event,uint32_t object) {
    VmEventSource source=event_source(owner,object);
    return endon_position(r,task,&source,event)>=0;
}
static int endon_matches(const GscRuntime *r,const Task *task,const GscEntityRef *owner,const char *event) {
    return endon_matches_owner(r,task,owner,event,0);
}
/* A nested function can register self endon("death") on the actor's
 * current MAIN. The event retires its continuation before the next
 * controller pass. Keep the cause on that exact retained handle only. */
static void endon_map_main_death(GscRuntime *r,Task *t,const GscEntityRef *owner,const char *event) {
    size_t i;
    if(!r->map_actor_animations_enabled||!r->r243_controller_enabled||strcmp(event,"death")||
       !t->serial||t->map_path_main!=t->serial||t->status==TASK_DEAD||t->context_retired||
       t->depth<=0||t->retained_owner_refs!=1||t->host_entry_pins||t->initial_self.kind!=V_ENTITY||
       !entity_ref_equal(&t->initial_self.entity,owner))return;
    for(i=0;i<sizeof(r->r243_controller_main)/sizeof(r->r243_controller_main[0]);i++){
        R243ControllerMainOwner *o=r->r243_controller_main+i;
        if(o->used&&o->task==t&&o->task_serial==t->serial&&o->receipt&&o->selection&&
           !o->initial_stop&&o->ordinary_source&&o->runtime==r->array_token&&
           entity_ref_equal(&o->entity,owner)){
            o->death_endon_receipt=o->receipt;
            return;
        }
    }
}
/* Cancellation clears the waiter and its subscriptions. Keep the
 * reason only on the exact retained scripted or custom root. The caller has
 * already matched this entity's endon and ruled out a running frame. */
static void endon_map_scripted_sequence(GscRuntime*r,Task*t,const GscEntityRef*owner,const char*event){
    size_t i;
    const int custom=t->map_path_main!=0;
    if(!r->map_actor_animations_enabled||!r->r243_controller_enabled||strcmp(event,"end_sequence")||
       !t->serial||(custom&&t->map_path_main!=t->serial)||t->context_retired||t->depth<=0||
       t->retained_owner_refs!=1||t->host_entry_pins||t->initial_self.kind!=V_ENTITY||
       !entity_ref_equal(&t->initial_self.entity,owner))return;
    if(custom&&t->status==TASK_SLEEP){
        /* The endon is independent of the current wait. A timed
         * continuation belongs to the active queue and has no waiter. */
        if(t->event[0]||t->event_scope!=EVENT_LEVEL||t->event_owner.epoch||
           t->event_owner.slot||t->event_owner.generation||!r->r237_frame_buckets_enabled||
           !t->r237_enqueued||!t->r237_insertion||!t->r243_time_root_incarnation||
           t->r243_time_root_incarnation!=r->r237_frame_time_root||
           !r237_owner_current(r,r->r237_frame_time_root)||
           t->wake_ms<r237_bucket(r)||t->wake_ms>INT32_C(0xffffff))return;
    }else if(t->status!=TASK_EVENT||t->event_scope!=EVENT_ENTITY||
             !entity_ref_equal(&t->event_owner,owner)||!t->event[0]||
             (!custom&&strcmp(t->event,"killanimscript")))return;
    for(i=0;i<sizeof(r->r243_controller_main)/sizeof(r->r243_controller_main[0]);i++){
        R243ControllerMainOwner*o=r->r243_controller_main+i;
        if(o->used&&o->task==t&&o->task_serial==t->serial&&o->receipt&&o->selection&&
           !o->initial_stop&&!o->resumed_generation&&o->last_frame&&
           (custom?(o->ordinary_source==GSC_MAP_CUSTOM&&function_identity_valid(r,&o->custom)&&
                    t->frames[0].fn==o->custom.function):!o->ordinary_source)&&
           o->runtime==r->array_token&&!o->death_endon_receipt&&!o->sequence_end_receipt&&
           entity_ref_equal(&o->entity,owner)){
            o->sequence_end_receipt=o->receipt;
            return;
        }
    }
}
static void endon_cancel_source(GscRuntime *r,const VmEventSource *source,const char *event) {
    int n;if(!r->endon_enabled)return;
    for(n=0;n<r->task_count;n++) {
        Task *task=task_at(r,n);
        int pos=endon_position(r,task,source,event);
        if(pos>=0) {
            /* The live interpreter has no archived continuation to kill.
             * Keep the frame and unrelated subscriptions. Queued READY
             * tasks already have a saved continuation and still cancel. */
            if(r->r237_frame_buckets_enabled&&r->advancing&&r->executing_task==task&&
               task->status==TASK_READY&&task->depth>0&&!task->r237_enqueued&&
               !task->wait_archive&&!task->context_retired){
                int remain=--task->endon_count-pos;
                if(remain)memmove(task->endon+pos,task->endon+pos+1,(size_t)remain*sizeof(task->endon[0]));
                memset(task->endon+task->endon_count,0,sizeof(task->endon[0]));
                continue;
            }
            if(source->scope==EVENT_ENTITY){
                endon_map_main_death(r,task,&source->entity,event);
                endon_map_scripted_sequence(r,task,&source->entity,event);
                native_turret_endon_cancelled(r,task,&source->entity,event,0);
            }
            task_retire_context(r,task);
            clear_wait_owner(task);task->blast_wait_serial=0;
            memset(task->endon,0,sizeof(task->endon));task->endon_count=0;
            /* The notifying task or a suspended outer entity-entry caller may
             * still have pointers into ResultsTask. Safe scheduler/entry
             * teardown and slot reuse release it after unwinding. */
        }
    }
}
static void endon_cancel(GscRuntime *r,const GscEntityRef *owner,const char *event) {
    VmEventSource source=event_source(owner,0);
    endon_cancel_source(r,&source,event);
}
static void endon_retired_slot(GscRuntime *r,unsigned n) {
    Task *task=task_at(r,(int)n);
    if(task->status!=TASK_DEAD||!task->context_retired)return;
    if(task->host_entry_pins) {
        task_retirement_mark(r,task);
        return;
    }
    task_results_clear(task);
}
static void endon_collect_retired(GscRuntime *r) {
    unsigned i,end;
    uint32_t *bits;
    if(!r->endon_enabled||r->executing_task||r->entity_entry_depth)return;
    if(!r->retire_first&&!r->retire_rescan)return;
    bits=task_retirement_bits(r);
    i=r->retire_first-1u;end=r->retire_end;
    r->retire_first=r->retire_end=0;
    if(r->retire_rescan){
        r->retire_rescan=0;
        memset(bits,0,task_retirement_bytes(r->extra_capacity));
        for(i=0;i<(unsigned)r->task_count;i++)endon_retired_slot(r,i);
        return;
    }
    /* Preserve ascending physical release order. Pinned tasks rearm their
     * bit for a future boundary. Clear the word before processing it so
     * these writes cannot be lost or consumed twice in this pass. */
    for(;i<end;i++) {
        unsigned n=i*32u;
        uint32_t pending=bits[i];
        bits[i]=0;
        while(pending) {
            endon_retired_slot(r,n+notify_first_bit(pending));
            pending&=pending-1u;
        }
    }
}
