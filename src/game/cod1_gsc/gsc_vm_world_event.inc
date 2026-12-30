#include "gsc_world_event.h"
/* The existing runtime-owned object namespace grows from both ends.
 * Retiring a class directory removes its cache entry, never an old
 * identity. Every issued value remains local to the same runtime token. */
static void world_directory_retire(GscRuntime *r){
    r->world_cached=0;
}
static int world_object(GscRuntime *r,uint64_t epoch,Value *v){
    if(!epoch||!r->array_token||!r->structs_enabled||
       (r->world_epoch&&r->world_epoch!=epoch))return 0;
    if(!r->world_cached){
        if(r->struct_count>=UINT32_MAX-r->world_issued)return 0;
        r->world_epoch=epoch;
        ++r->world_issued;
        r->world_cached=1;
    }
    memset(v,0,sizeof(*v));
    v->kind=V_STRUCT;
    v->object=UINT32_MAX-(r->world_issued-1);
    v->object_token=r->array_token;
    return 1;
}
typedef struct {
    GscWorldCurrent current;
    const void *borrow;
    GscWorldEvent event;
} WorldEventFence;
static int world_event_final(void *opaque){
    const WorldEventFence *f=opaque;
    return f->current(f->borrow,f->event)==1;
}
static int world_payload(GscRuntime *r,GscWorldEvent e,GscWorldCurrent current,const void *borrow,int trigger){
    WorldEventFence guard={current,borrow,e};
    Value args[2];
    int matched=-1;
    if(!r||!current||!borrow||!e.epoch||e.epoch!=e.owner.epoch||!e.owner.generation||
       (trigger&&e.damage)||(e.damage!=0&&e.damage!=1)||(e.damage?e.take<=0:e.take!=0))return -1;
    if(r->advancing||r->executing_task||r->entity_method_busy||r->entity_field_busy||
       r->entity_inheritance_busy||r->entity_sequence_busy||r->entity_prepare_busy||
       r->entity_certificate_busy||r->hud_elements_busy||r->error[0]||
       !r->started||!r->event_payloads_enabled||!r->entities_enabled||
       !r->structs_enabled||!r->array_token)return -1;
    r->advancing=1;
    if(current(borrow,e)!=1||r->error[0]||event_owner_live(r,&e.owner)!=1||
       r->error[0]||current(borrow,e)!=1||r->error[0])goto done;
    if(!world_object(r,e.epoch,&args[e.damage]))goto done;
    if(e.damage)scalar_integer(args,e.take);
    /* Waiter certificate callbacks may retire the allocation. Recheck
     * it before any endon cancellation, payload binding or queue store. */
    matched=payload_deliver_guarded(r,&e.owner,trigger?"trigger":e.damage?"damage":"death",args,1+e.damage,0,
                                    NULL,0,world_event_final,&guard);
done:
    r->advancing=0;
    if(matched>=0)endon_collect_retired(r);
    return r->error[0]?-1:matched;
}
int gsc_runtime_world_event(GscRuntime *r,GscWorldEvent e,GscWorldCurrent current,const void *borrow){
    return world_payload(r,e,current,borrow,0);
}
int gsc_runtime_world_trigger(GscRuntime *r,GscWorldEvent e,GscWorldCurrent current,const void *borrow){
    return world_payload(r,e,current,borrow,1);
}
