/* This profile implements construction effects only. It deliberately has no
 * lookup/spawn/gameplay/resource methods and never represents their admission. */
GscRuntime *gsc_runtime_new_bsp_constructor(const GscProgram*p,GscFogCallback fog,void*u,
 const GscEntityHost*entities,const GscEntityFieldHost*fields,char*error,size_t cap){GscRuntime*r;
 if(!entities||!entities->validate||entities->lookup||entities->spawn||entities->spawn_with_flags||entities->setorigin||
    !fields||!fields->classify||fields->read||fields->write)return NULL;
 /* Ordinary runtime constructors preflight every executable Program feature.
  * This object has no executable profile: allocate its actual private state
  * directly, and keep every script entry/resource-bootstrap route closed. */
 if(!p||!p->linked||!fog)return NULL;
 r=GSC_RUNTIME_CALLOC(1,sizeof(*r));
 if(!r){if(error&&cap)snprintf(error,cap,"BSP constructor state allocation failed");return NULL;}
 r->program=p;r->fog=fog;r->user=u;r->resources_closed=1;
 if(!state_fields_reserve_free(r,GSC_STATE_FIELD_CAPACITY,0)){gsc_runtime_free(r);if(error&&cap)snprintf(error,cap,"BSP state arena initial allocation failed");return NULL;}
 r->native_isdefined_import=r->native_exp_fog_import=r->native_cull_fog_import=-1;
 r->native_getent_import=r->native_setorigin_import=r->native_spawn_import=-1;
 r->native_setmodel_import=r->native_hide_import=r->native_show_import=-1;
 if(!array_token_new(&r->array_token)){gsc_runtime_free(r);return NULL;}
 r->bsp_construction_only=1;r->entities=*entities;r->entities_enabled=1;
 r->entity_fields=*fields;r->entity_fields_enabled=1;
 r->state_enabled=r->arrays_enabled=r->results_enabled=r->structs_enabled=1;
 r->lifetime_enabled=r->scalar_switch_enabled=r->names_enabled=1;return r;
}
int gsc_construct_bsp_entity(GscRuntime*r,const GscPreparedEntityEntry*q,const GscPreparedEntityEntryHost*h,
 GscPreparedEntityEntryRun*out,char*e,size_t n){
 if(!r||!r->bsp_construction_only)return 0;
 return prepare_entity_entry_phase(r,q,h,out,e,n,2);
}
static int bsp_initial_value_same(const Value *a,const Value *b){
 if(a->kind!=b->kind)return 0;
 if(a->kind==V_STRING)return !strcmp(a->str,b->str);
 return a->kind==V_NUMBER&&a->integer==b->integer&&a->integer_exact==b->integer_exact&&
   (!a->integer||a->integer_value==b->integer_value)&&!memcmp(&a->number,&b->number,sizeof(a->number));
}
int gsc_bsp_fields_current(const GscRuntime*r,const GscPreparedEntityEntry*q){uint32_t i,j;int n,found,count=0;
 if(!r||(!r->bsp_construction_only&&!r->bsp_promoted)||!q||q->field_count>GSC_ENTITY_INITIAL_FIELDS_MAX)return 0;
 for(n=0;n<r->state_field_capacity;n++)if(r->state_fields[n].used&&r->state_fields[n].owner_kind==V_ENTITY&&
   state_ref_equal(&r->state_fields[n].owner,&q->entry.entity))count++;
 if(count!=(int)q->field_count)return 0;
 for(i=0;i<q->field_count;i++){
  Value expected;
  if(!prepared_field_value(&q->fields[i],&expected))return 0;
  for(j=0;j<i;j++)if(control_field_equal(q->fields[j].name,q->fields[i].name))return 0;
  found=0;for(n=0;n<r->state_field_capacity;n++){const StateField*f=&r->state_fields[n];
   if(f->used&&f->owner_kind==V_ENTITY&&state_ref_equal(&f->owner,&q->entry.entity)&&
      !strcmp(f->name,q->fields[i].name)&&bsp_initial_value_same(&f->value,&expected))found++;}
  if(found!=1)return 0;
 }return 1;
}

/* A single pre-script transaction. Copy all values before invoking a
 * validator. No foreign call between final owner proof and publication. */
int gsc_runtime_import_bsp_fields(GscRuntime *r,const GscBspEntityBatch *source){
    GscBspEntityBatch b;StateField *staged;Value entity={0};
    uint32_t i,j;int n,ok=0;
    if(!r||!source||r->error[0]||r->started||r->bsp_construction_only||r->advancing||
       r->executing_task||r->entity_sequence_busy||r->entity_prepare_busy||r->entity_certificate_busy||
       r->entity_field_busy||r->entity_method_busy||r->state_arena_busy||!r->state_enabled||
       !r->entity_fields_enabled||!r->entities.validate||gsc_active_threads(r)||
       runtime_private_overlap(r,source,sizeof(*source)))return 0;
    b=*source;
    if(!b.epoch||!b.receipt||!b.current||b.count>GSC_STATE_FIELD_OWNED_LIMIT||
       (b.count&&(!b.fields||runtime_private_overlap(r,b.fields,b.count*sizeof(*b.fields))))||
       !state_fields_can_fit(r,b.count))return 0;
    if(!b.count)return b.current(&b)==1&&!r->error[0];
    staged=state_storage_allocate(r,b.count,sizeof(*staged),0);if(!staged)return 0;
    if(b.current(&b)!=1||r->error[0])goto done;
    for(i=0;i<b.count;i++){
        const GscBspEntityField *in=b.fields+i;StateField *dst=staged+i;
        if(in->owner.epoch!=b.epoch||!in->owner.generation||!memchr(in->name,0,sizeof(in->name))||
           !in->name[0]||strlen(in->name)>=sizeof(dst->name)||control_metadata_name(in->name)||
           control_property_descriptor(r->program,in->name)>=0||
           (in->value.type!=1&&in->value.type!=4&&in->value.type!=5)||
           !entity_field_import(&in->value,&dst->value))goto done;
        dst->used=1;dst->owner_kind=V_ENTITY;dst->owner=in->owner;strcpy(dst->name,in->name);
        for(j=0;j<i;j++)if(state_ref_equal(&staged[j].owner,&dst->owner)&&
            control_field_equal(staged[j].name,dst->name))goto done;
    }
    if(!state_fields_reserve_free(r,b.count,0))goto done;
    entity.kind=V_ENTITY;
    for(i=0;i<b.count;i++){
        entity.entity=staged[i].owner;
        if(state_entity_live(r,&entity.entity)!=1||
           entity_field_classify(r,&entity.entity,staged[i].name,0)!=GSC_ENTITY_FIELD_DYNAMIC||
           state_field_index(r,&entity,staged[i].name)>=0)goto done;
    }
    if(b.current(&b)!=1||r->error[0]||r->started||r->executing_task||
       state_fields_unused_up_to(r,b.count)!=b.count)goto done;
    for(i=0,n=0;i<b.count;i++){
        while(r->state_fields[n].used)n++;
        state_field_publish(r,n++,staged+i);
    }
    ok=1;
done:
    if(!state_storage_free(r,staged))return 0;
    return ok&&!r->error[0];
}

int gsc_runtime_commit_bsp_promotion(GscRuntime*r){
 if(!r||!r->bsp_construction_only||r->bsp_promoted||r->started||r->error[0]||
    r->advancing||r->executing_task||r->entity_sequence_busy||r->entity_prepare_busy||
    r->entity_certificate_busy||!r->native_registry||!r->entity_fields_enabled||gsc_active_threads(r))return 0;
 r->bsp_promoted=1;r->bsp_construction_only=0;return 1;
}
