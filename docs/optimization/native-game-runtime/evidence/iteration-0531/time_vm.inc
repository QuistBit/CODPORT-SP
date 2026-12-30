/* Validate both sides of the declaration <-> compact index mapping.
 * A sparse physical slot is unrelated to either of these indices. */
Cod1TimeView Cod1VMTimeView(const GscRuntime*r,const GscAnimationCatalog*def,GscMapExecutionCertificate map,
 const R243AnimTimeRequest*q,int(*current)(void*),void*ctx,int finish,uint32_t bits){
 R243AnimTimeCall*c=r243AnimTimeActive;
 Cod1TimeView none={0},v={0};
 const AnimationNamespaceCatalog*catalog;
 const GscAnimationCatalogEntry*e;
 const DynamicActorIndex*a;
 const GscAnimationLengthRequest*arg;
 GscActorCatalogView source;
 if(!c||!r||!q||!def||r!=c->seal.r||q!=&c->q||c->checking||c->closed||
    current!=r243_animtime_current||(uintptr_t)ctx!=c->seal.call||!r243_animtime_scope(c)||
    !c->seal.mapped||!r->actor_presence_enabled||r->animation_namespace_busy||
    !r->program->map_animation_names.count||q->program!=gsc_runtime_program_identity(r)||
    map.receipt!=c->seal.map.receipt||map.current!=c->seal.map.current||
    map.receipt!=r->animation_namespace.map_certificate.receipt||
    map.current!=r->animation_namespace.map_certificate.current)return none;
 source=gsc_runtime_actor_catalog_view(NULL,def,q->program,map);
 catalog=r->animation_namespace.catalogs;a=&r->animation_namespace.actorIndex;arg=&q->animation;
 if(!source.source||source.source!=catalog->source_token||source.declared!=catalog->declared_count||
    !catalog->definition.identity||!catalog->definition.count||strcmp(catalog->tree,def->tree)||
    !arg->ordinal||arg->ordinal>source.declared||arg->runtime_identity!=q->runtime||
    strcmp(arg->tree,catalog->tree)||!def->entries||a->stride!=source.declared+1)return none;
 e=def->entries+arg->ordinal-1;
 if(e->ordinal!=arg->ordinal||e->flags!=arg->flags||strcmp(e->name,arg->name))return none;
 v.index=dynamic_actor_lookup(a,&catalog->definition,e->ordinal,e->parent);
 if(!v.index)return none;
 v.source=source.source;v.definition=catalog->definition.identity;
 v.declared=source.declared;v.parent=e->parent;v.nodes=catalog->definition.count;
 if(finish){c->closed=1;c->answer=bits;}
 return v;
}
