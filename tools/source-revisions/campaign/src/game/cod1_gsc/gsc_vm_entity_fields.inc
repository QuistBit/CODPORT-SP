#include "gsc_actor_field_index.h"
#include "gsc_sentient_node14.h"
static int node_ref_live(GscRuntime *,const GscNodeRef *,int,int *);
/* R168 selected native field namespace. Included before private state access.
 * Native refusal cannot create a shadow dynamic field or indexed root. */
int gsc_runtime_select_entity_fields(GscRuntime *r,const GscEntityFieldHost *host) {
    if(!r||!host||r->started||r->advancing||r->error[0]||r->entity_fields_enabled||
       !r->state_enabled||!r->scalar_switch_enabled||!r->names_enabled||
       !host->classify||!host->read||!host->write||
       runtime_private_overlap(r,host,sizeof(*host)))return 0;
    r->entity_fields=*host;r->entity_fields_enabled=1;return 1;
}
/* -2 means cancellation without a script error. Callback inputs are owned
 * local copies; the compiler's names and caller Value records stay untouched. */
/* Called with a fresh task certificate. Native allocation reads do not
 * dispatch VM code. A refusal follows the ordered retirement/error path. */
static int entity_field_native_receivers(GscRuntime *r,const GscEntityRef *ref){
    Task *task=r->executing_task;
    GscEntityRef borrowed;
    int read=0;
    if(!r->native_readonly_scan || !r->state_enabled || !task || task->status==TASK_DEAD ||
       !ref || !ref->epoch || !ref->generation || !r->readonly_context.frame_active ||
       !readonly_context_selected(r,task))return 0;
    if(!readonly_receivers_live(r,task,&read) || r->error[0])return 0;
    borrowed=*ref;
    return r->entities.validate(r->entities.user,&borrowed)==1 &&
           state_ref_equal(&borrowed,ref) && !r->error[0];
}
static int entity_field_finish(GscRuntime *r,const GscEntityRef *ref,int line,int *checked) {
    int alive;
    if(checked)*checked=0;
    if(r->error[0])return -1;
    /* Renew after every provider. Only a recognized read-only Actor
     * classification can retain the immediately preceding entry proof.
     * Always recheck the complete receiver chain and allocation below. */
    if(entity_field_native_receivers(r,ref)){
        if(checked)*checked=1;
        return 1;
    }
    if(r->error[0])return -1;
    if(r->executing_task) {
        if(!refresh_state_context(r,r->executing_task))return -1;
        if(r->executing_task->status==TASK_DEAD)return -2;
    }
    alive=state_entity_live(r,ref);
    if(!entity_task_current(r))return r->error[0]?-1:-2;
    if(alive!=1){rfail(r,line,"native field callback retired its receiver");return -1;}
    return 1;
}
static int entity_field_begin(GscRuntime *r,int line) {
    if(r->entity_prepare_busy||r->entity_certificate_busy)return rfail(r,line,"native field during guarded host callback");
    if(r->entity_field_busy||r->entity_method_busy)return rfail(r,line,"native entity field callback reentered");
    r->entity_field_busy=1;return 1;
}
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
/* state_receiver_after_entry just fenced this actor and its self chain.
 * For this exact classifier, only plain GAME allocation, cohort and name
 * reads can intervene. Nothing is retained for the field value provider. */
static int entity_field_actor_classification(const GscRuntime *r,const GscEntityRef *owner,const char *name){
    extern int gsc_session_actor_classification(const GscRuntime *,const GscReadOnlyContext *,
        const GscEntityFieldHost *,int (*)(void *,const GscEntityRef *),const GscEntityRef *,const char *);
    const Task *task=r->executing_task;
    const GscReadOnlyContext *scan=&r->readonly_context;
    return r->native_readonly_scan==1&&r->map_actor_animations_enabled&&
        !r->r55_breakdown_scope&&r->program&&!r->program->developer_value_only&&
        r->state_enabled&&!r->state_arena_busy&&task&&task->status==TASK_READY&&
        task->certificate.serial&&!task->returned_body.serial&&!task->context_retired&&
        (!task->map_certificate.receipt||
         (task->map_certificate.receipt==scan->map.receipt&&task->map_certificate.current==scan->map.current)||
         (task->map_certificate.receipt==scan->animation.receipt&&task->map_certificate.current==scan->animation.current))&&
        task->certificate.current==scan->actor_current&&state_ref_equal(&task->certificate.owner,owner)&&
        r->entities_enabled&&r->entities.user==r->readonly_entity_user&&
        r->entities.validate==r->readonly_entity_validate&&r->entity_fields.user==r->readonly_entity_user&&
        gsc_session_actor_classification(r,scan,&r->entity_fields,r->entities.validate,owner,name);
}
#endif
static int entity_field_classification_known(const GscRuntime *r,int native) {
    return native==GSC_ENTITY_FIELD_DYNAMIC||native==GSC_ENTITY_FIELD_VALUE||
        ((native==GSC_ENTITY_FIELD_REFERENCE||native==GSC_ENTITY_FIELD_ASSIGNABLE_REFERENCE)&&
         r->entity_fields.read_reference);
}
static int entity_field_classify_read(GscRuntime *r,const GscEntityRef *owner,const char *name,int line,int *checked,int entry) {
    GscEntityRef ref;char copied[128],error[256];int native,finished,held=0;
#if C1_ACTOR_FIELDS
    size_t n;
    int dispatched;
    if(!r->entity_fields_enabled)return 0;
    if(!name||!name[0]||(n=strlen(name))>=sizeof(copied))return -1;
    /* Own exactly one frozen span and reference before opening the busy
     * boundary. This also protects an ordinary callback that writes them. */
    ref=*owner;memcpy(copied,name,n+1);
#else
    if(!r->entity_fields_enabled)return 0;
    if(!name||!name[0]||strlen(name)>=sizeof(copied))return -1;
    ref=*owner;str_copy(copied,sizeof(copied),name);memset(error,0,sizeof(error));
#endif
    if(!entity_field_begin(r,line))return -1;
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    held=entry&&entity_field_actor_classification(r,owner,copied);
#else
    (void)entry;
#endif
#if C1_ACTOR_FIELDS
    /* held includes the exact VM, Session, GAME, map, allocation and
     * non-Item.count admission. No callback or yield may split this pair. */
    error[0]=0;
    dispatched=held&&gsc_session_actor_classify_checked(&r->entity_fields,&ref,copied,
        n,error,sizeof(error),&native);
    if(!dispatched){
        memset(error,0,sizeof(error));
#endif
    native=r->entity_fields.classify(r->entity_fields.user,&ref,copied,error,sizeof(error));
#if C1_ACTOR_FIELDS
    }
#endif
    r->entity_field_busy=0;error[sizeof(error)-1]=0;
    if(r->error[0])return -1;
    if((!held||!entity_field_classification_known(r,native))&&!entity_task_current(r))return r->error[0]?-1:-2;
    if(!entity_field_classification_known(r,native)){
        rfail(r,line,"native field namespace unavailable: %s",error);return -1;
    }
    finished=entity_field_finish(r,owner,line,checked);
    /* Only the exact native classifier returning a VM-owned dynamic field
     * has no provider after the allocation read. Never lend this to read,
     * read_reference, bridge_property_read or a later write. */
    if(finished==1&&native==GSC_ENTITY_FIELD_DYNAMIC&&held&&eval_run(entry)&&
       checked&&*checked==1)*checked=EVAL_RUN;
    return finished<0?finished:native;
}
static int entity_field_classify(GscRuntime *r,const GscEntityRef *owner,const char *name,int line) {
    return entity_field_classify_read(r,owner,name,line,NULL,0);
}
static int entity_field_export(const Value *v,GscStringCastValue *out) {
    memset(out,0,sizeof(*out));
    switch(v->kind) {
    case V_UNDEFINED:out->type=0;break;
    case V_STRING:case V_LOCALIZED_STRING:
        out->type=v->kind==V_STRING?1:2;memcpy(out->string,v->str,sizeof(out->string));
        if(!memchr(out->string,0,sizeof(out->string)))return 0;
        break;
    case V_VECTOR:out->type=3;memcpy(out->vector,v->vector,sizeof(out->vector));
        if(!isfinite(out->vector[0])||!isfinite(out->vector[1])||!isfinite(out->vector[2]))return 0;
        break;
    case V_NUMBER:
        if(v->integer!=0&&v->integer!=1)return 0;
        if(v->integer){out->type=5;if(v->integer_exact)out->integer=v->integer_value;
            else if(!Cod1ModelLegacyInt(v->number,&out->integer))return 0;}
        else{out->type=4;out->number=v->number;if(!isfinite(out->number))return 0;}break;
    case V_ENTITY:case V_ARRAY:case V_STRUCT:out->type=7;break;
    case V_FUNCTION:out->type=9;break;
    default:return 0;
    }
    return 1;
}
static int entity_field_import(const GscStringCastValue *v,Value *out) {
    memset(out,0,sizeof(*out));
    switch(v->type) {
    case 0:break;
    case 1:case 2:
        if(!memchr(v->string,0,sizeof(v->string)))return 0;
        out->kind=v->type==1?V_STRING:V_LOCALIZED_STRING;memcpy(out->str,v->string,sizeof(out->str));break;
    case 3:if(!isfinite(v->vector[0])||!isfinite(v->vector[1])||!isfinite(v->vector[2]))return 0;
        out->kind=V_VECTOR;memcpy(out->vector,v->vector,sizeof(out->vector));break;
    case 4:if(!isfinite(v->number))return 0;out->kind=V_NUMBER;out->number=v->number;break;
    case 5:scalar_integer(out,v->integer);break;
    default:return 0;
    }
    return 1;
}
static int entity_field_read(GscRuntime *r,const GscEntityRef *owner,const char *name,int line,Value *out,int *checked) {
    GscEntityRef ref=*owner;GscStringCastValue value;Value copy;char copied[128],error[256];int ok,finished;
    str_copy(copied,sizeof(copied),name);memset(error,0,sizeof(error));memset(&value,0xa5,sizeof(value));
    if(!entity_field_begin(r,line))return 0;
    ok=r->entity_fields.read(r->entity_fields.user,&ref,copied,&value,error,sizeof(error));
    r->entity_field_busy=0;error[sizeof(error)-1]=0;
    if(r->error[0])return 0;
    if(!entity_task_current(r))return 0;
    if(ok!=1)return rfail(r,line,"native field read refused: %s (field=%s slot=%u)",error,copied,(unsigned)ref.slot);
    /* A node still has its own liveness callback below. */
    finished=entity_field_finish(r,owner,line,value.type==GSC_FIELD_NODE14?NULL:checked);if(finished<0)return 0;
    if(value.type==GSC_FIELD_NODE14){
        int alive;
        GscStringCastValue checked={0};
        memset(&copy,0,sizeof(copy));
        copy.kind=V_NODE;
        memcpy(&copy.node,value.string,sizeof(copy.node));
        checked.type=GSC_FIELD_NODE14;
        memcpy(checked.string,&copy.node,sizeof(copy.node));
        if(!GscFieldNode14Name(name)||!state_ref_equal(owner,&ref)||memcmp(&checked,&value,sizeof(value)))
            return rfail(r,line,"invalid sentient node field");
        if(!node_ref_live(r,&copy.node,line,&alive))return 0;
        if(!alive||entity_field_finish(r,owner,line,NULL)<1)return rfail(r,line,"sentient node retired");
    }else if(!entity_field_import(&value,&copy))return rfail(r,line,"native field read returned an invalid value");
    *out=copy;return 1;
}
static int entity_field_read_reference(GscRuntime *r,const GscEntityRef *owner,
    const char *name,int line,Value *out,int *checked) {
    const GscEntityRef original=*owner;
    GscEntityRef borrowed=original,target={0,0,0},selected;
    Value result;
    char field[128],error[256]={0};
    int ok,present,live=1;

    str_copy(field,sizeof(field),name);
    /* Leave an invalid result if the provider returns without setting it. */
    target.slot=1;
    if(!entity_field_begin(r,line))return 0;
    ok=r->entity_fields.read_reference(r->entity_fields.user,&borrowed,field,&target,error,sizeof(error));
    error[sizeof(error)-1]=0;
    if(r->error[0] || !entity_task_current(r)){
        r->entity_field_busy=0;
        return 0;
    }
    if(ok!=1 || !state_ref_equal(&borrowed,owner) || !memchr(field,0,sizeof(field)) || strcmp(field,name)){
        r->entity_field_busy=0;
        return rfail(r,line,"native entity reference read refused: %s (field=%s)",error,name);
    }
    selected=target;
    present=target.epoch || target.slot || target.generation;
    if(present)
        live=selected.epoch==original.epoch && selected.generation && state_entity_live(r,&selected)==1;
    r->entity_field_busy=0;
    if(!entity_task_current(r) || entity_field_finish(r,&original,line,checked)!=1)return 0;
    if(!state_ref_equal(owner,&original) || !state_ref_equal(&borrowed,&original) ||
       !state_ref_equal(&target,&selected))
        return rfail(r,line,"native reference changed during validation");
    if(!live)return rfail(r,line,"native entity reference is stale or outside the receiver map");
    memset(&result,0,sizeof(result));
    if(present){result.kind=V_ENTITY;result.entity=selected;}
    *out=result;
    return 1;
}
/* The VM passes its own copies to the Session. Seal the exact invoking
 * frame across that call, including task-slot and stack-frame reuse. */
typedef struct {
 const GscRuntime*r;const Task*task;uint64_t serial,allocation;
 int depth,fn,pc;
 const GscEntityRef*entity;const GscStringCastValue*value;
} R243PoseField;
static const R243PoseField*r243PoseField;
static int r243_pose_field_call(GscRuntime*r,GscEntityRef*ref,char*name,GscStringCastValue*value,
 char*error,size_t size){
 const Task*t=r->executing_task;
 const R243PoseField*previous=r243PoseField;
 R243PoseField call;
 int result;
 r243PoseField=NULL;
 if(!strcmp(name,"anim_pose")&&t&&task_member(r,t)&&t->depth>0&&t->depth<=MAX_FRAMES){
  const Frame*f=t->frames+t->depth-1;
  call.r=r;call.task=t;call.serial=t->serial;call.depth=t->depth;
  call.allocation=f->allocation;call.fn=f->fn;call.pc=f->pc;
  call.entity=ref;call.value=value;r243PoseField=&call;
 }
 result=r->entity_fields.write(r->entity_fields.user,ref,name,value,error,size);
 r243PoseField=previous;
 return result;
}
static int entity_field_write(GscRuntime *r,const GscEntityRef *owner,const char *name,const Value *input,int line) {
    GscEntityRef ref=*owner;GscStringCastValue value;char copied[128],error[256];int ok,finished;
    if(!animation_value_exportable(r,input)||!entity_field_export(input,&value))return rfail(r,line,"native field operand is outside the admitted domain");
    str_copy(copied,sizeof(copied),name);memset(error,0,sizeof(error));
    if(!entity_field_begin(r,line))return 0;
    ok=r243_pose_field_call(r,&ref,copied,&value,error,sizeof(error));
    r->entity_field_busy=0;error[sizeof(error)-1]=0;
    if(r->error[0])return 0;
    if(!entity_task_current(r))return !r->error[0];
    if(ok!=1)return rfail(r,line,"native field write refused: %s",error);
    finished=entity_field_finish(r,owner,line,NULL);return finished==1||finished==-2;
}

/* Reference operands are values with allocation identity. Object type 7
 * in the scalar bridge also covers arrays and structs and carries no owner. */
/* A target validator can invalidate the receiver, or change a borrowed
 * operand through another alias. Seal both values and the selected hosts
 * for this call only. A retired task must never reread its stack operands. */
typedef struct {
    const Task *task;
    uint64_t serial;
    const Value *object,*value;
    const char *name;
    GscEntityRef owner,target;
    GscEntityFieldHost fields;
    int (*validate)(void *,const GscEntityRef *);
    void *user;
    char field[128];
} EntityReferenceWrite;
static int entity_reference_same(const GscRuntime *r,const EntityReferenceWrite *w) {
    return r->executing_task==w->task &&
           (!w->task || (w->task->status!=TASK_DEAD && w->task->serial==w->serial)) &&
           r->entity_fields_enabled && !memcmp(&r->entity_fields,&w->fields,sizeof(w->fields)) &&
           r->entities.validate==w->validate && r->entities.user==w->user &&
           w->object->kind==V_ENTITY && w->value->kind==V_ENTITY &&
           state_ref_equal(&w->owner,&w->object->entity) && state_ref_equal(&w->target,&w->value->entity) &&
           !memcmp(w->name,w->field,strlen(w->field)+1);
}
static int entity_reference_fence(GscRuntime *r,const EntityReferenceWrite *w,int line) {
    int live=state_entity_live(r,&w->target),finished,fast=0;
    if(r->error[0] || !entity_task_current(r))return r->error[0]?-1:-2;
    if(live!=1 || !entity_reference_same(r,w))
        return rfail(r,line,"native reference write lost its target, owner or provider");
    /* Revalidate the original receiver after the target callback. The
     * GAME provider binds both current Sentients again at publication. */
    finished=entity_field_finish(r,&w->owner,line,&fast);
    if(finished!=1)return finished;
    if(fast && !entity_task_current(r))return r->error[0]?-1:-2;
    return entity_reference_same(r,w) || rfail(r,line,"native reference operands changed during receiver validation");
}
static int entity_field_write_reference(GscRuntime *r,const Value *object,
    const char *name,const Value *value,int line) {
    EntityReferenceWrite w;
    GscEntityRef receiver,target;
    char field[128],error[256]={0};
    int ok,finished;

    if(!r->entity_fields.write_reference)
        return rfail(r,line,"native entity reference field is read-only");
    if(object->kind!=V_ENTITY || value->kind!=V_ENTITY || !value->entity.generation ||
       value->entity.epoch!=object->entity.epoch)
        return rfail(r,line,"native reference write requires an entity from the receiver map");
    w.task=r->executing_task;w.serial=w.task?w.task->serial:0;
    w.fields=r->entity_fields;w.validate=r->entities.validate;w.user=r->entities.user;
    w.object=object;w.value=value;w.name=name;
    w.owner=object->entity;w.target=value->entity;
    str_copy(w.field,sizeof(w.field),name);
    if(!entity_field_begin(r,line))return 0;
    finished=entity_reference_fence(r,&w,line);
    if(finished==1){
        receiver=w.owner;target=w.target;
        str_copy(field,sizeof(field),w.field);
        ok=w.fields.write_reference(w.fields.user,&receiver,field,&target,error,sizeof(error));
        error[sizeof(error)-1]=0;
        if(r->error[0] || !entity_task_current(r))
            finished=r->error[0]?-1:-2;
        else if(ok!=1 || !state_ref_equal(&w.owner,&receiver) || !state_ref_equal(&w.target,&target) ||
                memcmp(field,w.field,strlen(w.field)+1) || !entity_reference_same(r,&w))
            finished=rfail(r,line,"native entity reference write refused: %s (field=%s owner=%u/%u target=%u/%u)",
                error,w.field,(unsigned)w.owner.slot,(unsigned)w.owner.generation,
                (unsigned)w.target.slot,(unsigned)w.target.generation);
        else finished=entity_reference_fence(r,&w,line);
    }
    r->entity_field_busy=0;
    return finished==1 || finished==-2;
}
