/* Borrow a method only from the actual VM dispatch surrounding invoke.
 * It carries no general access to a task, VM or controller. The ordinary
 * step/current bridge still rejects calls while any task is executing. */
static int r243_map_invoke(GscRuntime*r,const GscEntityRef*owner,uint32_t method,
 const GscStringCastValue*args,int argc,char*error,size_t cap){
 R243ControllerStep*step;
 R243MapMethod*d;
 int ok;
 if(!r->map_actor_animations_enabled||!r->r243_source_step_active||
    !r->r243_actor_script_scope||!r->r243_controller_busy)
    return r->entity_methods.invoke(r->entity_methods.user,owner,method,args,argc,error,cap);
 if(!r->r243_source_step_owner||r->r243_source_step_owner_bytes!=sizeof(*step)||
    !owner||!args||argc<0||argc>MAX_PARAMS)return 0;
 step=r->r243_source_step_owner;
 if(!step->lease||step->lease->r!=r)return 0;
 if(!state_ref_equal(owner,&step->lease->q.entity))
    return r->entity_methods.invoke(r->entity_methods.user,owner,method,args,argc,error,cap);
 d=&step->method;
 if(d->task||!r->executing_task||!r->entity_method_busy||!r->executing_task->serial||
    r->executing_task->status==TASK_DEAD||r->r243_source_failed)return 0;
 d->task=r->executing_task;d->serial=d->task->serial;
 d->host=r->entity_methods;d->receiver=owner;d->entity=*owner;
 d->method=method;d->count=argc;d->input=args;
 memcpy(d->values,args,(size_t)argc*sizeof(*args));
 ok=d->host.invoke(d->host.user,owner,method,args,argc,error,cap);
 if(ok==1&&(d->task!=r->executing_task||d->receiver!=owner||d->input!=args||
    d->method!=method||d->count!=argc||!state_ref_equal(&d->entity,owner)||
    memcmp(d->values,args,(size_t)argc*sizeof(*args))||
    d->host.invoke!=r->entity_methods.invoke||d->host.user!=r->entity_methods.user))ok=0;
 memset(d,0,sizeof(*d));
 return ok;
}
int R243MapMethodOwner(const GscRuntime*r,const GscActorControllerRequest*q,
 const GscActorControllerAnimationServices*api,int(*current)(void*),void*ctx,
 uint64_t selection,const GscEntityMethodHost*host,GscEntityClock key,
 const GscEntityRef*owner,uint32_t method,const GscStringCastValue*args,int argc){
 const R243ControllerStep*step;
 const R243MainCapture*c;
 const R243MapMethod*d;
 const R243ControllerLease*l;
 if(!r||!q||!api||!host||!host->invoke||!selection||!owner||!args||argc<0||argc>MAX_PARAMS||
    !r->entity_method_busy||!r->entity_methods_enabled||!r->executing_task||
    !r->r243_source_step_active||!r->r243_actor_script_scope||r->r243_source_failed||
    !r->advancing||!r->r243_select_with_cleanup||!r->map_actor_animations_enabled||
    r->r243_source_dispatch||r->r402_source_dispatch||!r->program||
    current!=r243_controller_step_current||!ctx||ctx!=r->r243_source_step_owner||
    r->r243_source_step_owner_bytes!=sizeof(*step)||api!=r->r243_source_step_api||
    r->r243_source_step_api_bytes!=sizeof(*api)||api->context!=ctx||
    api->current!=current||api->run_current!=r243_controller_step_run||
    api->notify!=r243_controller_step_notify||r->execution_budget!=&r->r237_frame_budget||
    !(c=r->r243_controller_capture)||r->r243_controller_capture_bytes!=sizeof(R243ControllerCall)||
    !(l=c->lease)||l!=(const R243ControllerLease*)((const unsigned char*)c+offsetof(R243ControllerCall,lease))||
    q!=&l->q||l->r!=r||l->checking||!r243_controller_scope(l)||
    key.program!=gsc_runtime_program_identity(r)||key.index!=1||
    key.runtime!=q->runtime_identity||key.catalog!=q->catalog_identity||
    key.runtime!=r->array_token||key.catalog!=r->animation_namespace.identity||
    !key.nodes||!key.definition||key.definition!=r->animation_namespace.catalogs[0].definition.identity||
    key.nodes!=r->animation_namespace.catalogs[0].definition.count||
    !r243_map_retained_main(r,q,selection))return 0;
 step=ctx;d=&step->method;
 return step->lease==l&&d->task==r->executing_task&&d->serial&&d->task->serial==d->serial&&
    d->task->status!=TASK_DEAD&&d->host.user==host->user&&d->host.invoke==host->invoke&&
    r->entity_methods.user==host->user&&r->entity_methods.invoke==host->invoke&&
    d->receiver==owner&&state_ref_equal(owner,&q->entity)&&state_ref_equal(owner,&d->entity)&&
    d->method==method&&d->count==argc&&d->input==args&&
    !memcmp(d->values,args,(size_t)argc*sizeof(*args));
}
