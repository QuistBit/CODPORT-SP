/* Compiled map namespace only. No raw ATR, VM pointer or catalog escapes.
 * The caller receives a new indexed array, including a zero root slot. */
static const GscAnimationCatalog *session_actor_catalog(const GscSession*s,
 uint64_t id,uint64_t program,GscMapExecutionCertificate map,size_t count){
 unsigned i,n;const GscAnimationCatalog*found=NULL;
 if(!s||!id||!program||!map.receipt||!map.current||!count||
    s->view.state!=GSC_SESSION_COMPILED||gsc_session_prepared_program_identity(s,id)!=program||
    !s->root_map_enabled||!s->animation_namespace_enabled||s->declaration_namespace_enabled||
    s->turret_program_enabled||s->turret_animations_enabled||s->training_rigs||
    s->root_map.receipt!=map.receipt||s->root_map.current!=map.current||
    s->animation_namespace_map.receipt!=map.receipt||s->animation_namespace_map.current!=map.current||
    !(n=s->map_animation_names.count)||n>GSC_MAP_ANIMATION_CATALOGS)return NULL;
 for(i=0;i<n;++i){
  if(!s->animation_namespace_catalogs[i])return NULL;
  if(!strcmp(s->map_animation_names.names[i],"generic_human")){
   if(found)return NULL;
   found=s->animation_namespace_catalogs[i];
  }
 }
 return found&&gsc_animation_catalog_count(found)==count?found:NULL;
}
static const GscAnimationCatalog *session_checked_actor_catalog(GscSession*s,
 uint64_t id,uint64_t program,GscMapExecutionCertificate map,size_t count){
 const GscAnimationCatalog*catalog;
 if(!s||s->busy||s->animation_namespace_map_busy||
    !(catalog=session_actor_catalog(s,id,program,map,count))||!session_enter(s,NULL,0))return NULL;
 if(!session_animation_namespace_certificate(s,&s->animation_namespace_map)||
    session_actor_catalog(s,id,program,map,count)!=catalog)catalog=NULL;
 s->busy=0;
 return catalog;
}
int gsc_session_prepared_actor_catalog_current(GscSession*s,uint64_t id,uint64_t program,
 GscMapExecutionCertificate map,size_t count){
 return session_checked_actor_catalog(s,id,program,map,count)!=NULL;
}
GscAnimationCatalogEntry *gsc_session_copy_prepared_actor_catalog(GscSession*s,uint64_t id,
 uint64_t program,GscMapExecutionCertificate map,size_t count){
 const GscAnimationCatalog*catalog;GscAnimationCatalogEntry*rows;size_t i;
 if(!count||count>=SIZE_MAX/sizeof(*rows))return NULL;
 catalog=session_checked_actor_catalog(s,id,program,map,count);
 if(!catalog)return NULL;
 /* Single-threaded adapter. No external callbacks after certificate return. */
 rows=GSC_SESSION_CALLOC(count+1,sizeof(*rows));
 if(!rows)return NULL;
 for(i=0;i<count;i++)if(!gsc_animation_catalog_entry(catalog,i,rows+i+1)||rows[i+1].ordinal!=i+1){
  GSC_SESSION_FREE(rows);return NULL;
 }
 return rows;
}
void gsc_session_free_actor_catalog_copy(GscAnimationCatalogEntry*rows){
 GSC_SESSION_FREE(rows);
}
