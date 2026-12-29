/* Selected declared-symbol metadata only. Catalog ordinals are never native
 * tree/node IDs, and no entry here certifies a loaded clip or playback. */
static const char *const animation_namespace_trees[GSC_ANIMATION_NAMESPACE_CATALOGS]={
    "generic_human","animation_rig_gear_trainingjump","animation_rig_wire_trainingjump"
};
static const char *const r232_animation_namespace_trees[4]={"generic_human","mg42","animation_rig_gear_trainingjump","animation_rig_wire_trainingjump"};
static int animation_namespace_count(const GscProgram *g){return g->map_animation_names.count?(int)g->map_animation_names.count:g->training_rigs_selected?4:g->turret_animations_selected?2:GSC_ANIMATION_NAMESPACE_CATALOGS;}
static const char *animation_namespace_name(const GscProgram *g,int n){return g->map_animation_names.count?g->map_animation_names.names[n]:g->turret_animations_selected?r232_animation_namespace_trees[n]:animation_namespace_trees[n];}
static int animation_namespace_tree_index_for_program(const GscProgram *g,const char *name){int n;for(n=0;n<animation_namespace_count(g);n++)if(g->linked_map_declarations?
        animation_catalog_name_equal(name,animation_namespace_name(g,n)):
        !strcmp(name,animation_namespace_name(g,n)))return n;return -1;}
static int animation_namespace_kind(int kind){return kind==V_ANIMATION_TREE||kind==V_NAMESPACED_ANIMATION;}
static int animation_namespace_tree_index(const char *name){int n;for(n=0;n<GSC_ANIMATION_NAMESPACE_CATALOGS;++n)if(!strcmp(name,animation_namespace_trees[n]))return n;return -1;}
int gsc_program_select_animation_namespace(GscProgram *g){
    if(!g||g->invalid||g->linked||g->module_count||g->expr_count||g->func_count||g->string_count||
       !g->anim_data_selected||g->animation_namespace_selected||g->animation_refs_selected||
       g->start_origin_selected||g->animation_length_selected||g->animation_methods_selected)return 0;
    g->animation_namespace_selected=1;return 1;
}
/* Independent immutable declared namespace; no actor, playback or resource
 * sampling capability follows from selecting these names. */
int gsc_program_select_map_animation_namespace(GscProgram*g,const GscMapAnimationNames*input){
 GscMapAnimationNames copy;unsigned i,j,k;
 if(!g||!input||g->map_animation_names.count||g->turret_animations_selected||g->training_rigs_selected)return 0;
 copy=*input;if(!copy.count||copy.count>GSC_EXPLICIT_MAP_CATALOGS)return 0;
 for(i=0;i<copy.count;i++){
  if(!copy.names[i][0]||!memchr(copy.names[i],0,64))return 0;
  for(k=0;copy.names[i][k];k++)if(!((copy.names[i][k]>='a'&&copy.names[i][k]<='z')||(copy.names[i][k]>='0'&&copy.names[i][k]<='9')||copy.names[i][k]=='_'))return 0;
  for(j=0;j<i;j++)if(!strcmp(copy.names[i],copy.names[j]))return 0;
 }
 if(!gsc_program_select_animation_namespace(g))return 0;
 g->map_animation_names=copy;g->native_animation_roots_selected=1;return 1;
}
int gsc_program_capture_required_declarations(GscProgram*g){
 if(!g||g->automatic_declarations_pending||g->map_animation_names.count||
    g->function_admission_selected||g->turret_animations_selected||g->training_rigs_selected||
    g->native_animation_roots_selected||!gsc_program_select_animation_namespace(g))return 0;
 g->native_animation_roots_selected=1;g->automatic_declarations_pending=1;return 1;
}
static int required_declaration_output_private(const GscProgram*g,const void*p){
 uintptr_t a=(uintptr_t)p,b;size_t bytes=sizeof(GscMapAnimationNames),n;
 if(!g||!p)return 1;
#define REQUIRED_OVERLAP(ptr,count) do {b=(uintptr_t)(ptr);n=(count);if((ptr)&&n&&(a<=b?b-a<bytes:a-b<n))return 1;}while(0)
 REQUIRED_OVERLAP(g,sizeof(*g));
 REQUIRED_OVERLAP(g->strings,(size_t)g->string_capacity*sizeof(*g->strings));
 REQUIRED_OVERLAP(g->expr,(size_t)g->expr_capacity*sizeof(*g->expr));
 REQUIRED_OVERLAP(g->code,(size_t)g->code_capacity*sizeof(*g->code));
#undef REQUIRED_OVERLAP
 return 0;
}
int gsc_program_required_declarations(const GscProgram*g,GscMapAnimationNames*out){
 GscMapAnimationNames staged;int n;unsigned i,k;
 if(!g||!out||g->invalid||!g->linked||!g->automatic_declarations_pending||
    !g->animation_namespace_selected||g->function_admission_selected||
    g->turret_animations_selected||g->training_rigs_selected||required_declaration_output_private(g,out))return 0;
 memset(&staged,0,sizeof(staged));
 /* The supported profile binds the whole retained graph. Its readiness gate
  * requires EVERY declaration, including unused directives/dead branches.
  * No prelink Func.admission or later Runtime mask is substituted here. */
 for(n=0;n<g->string_count;n++){
  const StringLiteral*s=g->strings+n;
  if(s->owner_kind!=GSC_STRING_OWNER_ANIMTREE)continue;
  if(!string_literal_decoded(g,s)||!s->decoded[0]||!memchr(s->decoded,0,64))return 0;
  for(k=0;s->decoded[k];k++)if(!((s->decoded[k]>='a'&&s->decoded[k]<='z')||
       (s->decoded[k]>='0'&&s->decoded[k]<='9')||s->decoded[k]=='_'))return 0;
  for(i=0;i<staged.count;i++)if(!strcmp(staged.names[i],s->decoded))break;
  if(i<staged.count)continue;
  if(staged.count==GSC_EXPLICIT_MAP_CATALOGS)return 0;
  memcpy(staged.names[staged.count++],s->decoded,(size_t)k+1);
 }
 if(!staged.count)return 0;*out=staged;return 1;
}
int gsc_program_publish_required_declarations(GscProgram*g,const GscMapAnimationNames*input){
 GscMapAnimationNames expected;
 if(!input||!gsc_program_required_declarations(g,&expected)||memcmp(input,&expected,sizeof(expected)))return 0;
 g->map_animation_names=expected;g->automatic_declarations_pending=0;return 1;
}
/* Compiled directives only. A path in an ordinary string, a comment
 * or a computed value cannot request a file. Fold ASCII in the VFS key,
 * leaving the source spelling and offsets of every literal untouched. */
int gsc_program_linked_map_declarations(const GscProgram*g,GscMapAnimationNames*out){
 GscMapAnimationNames staged={0};
 int n;
 if(!g||!out||g->invalid||g->linked||!g->module_count||g->linked_map_declarations||
    !g->animation_namespace_selected||!g->native_animation_roots_selected||
    !g->map_developer_selected||!g->entity_tree_selected||g->function_admission_selected||
    g->automatic_declarations_pending||g->turret_animations_selected||g->training_rigs_selected||
    g->map_animation_names.count!=1||strcmp(g->map_animation_names.names[0],"generic_human")||
    required_declaration_output_private(g,out))return 0;
 staged.count=1;strcpy(staged.names[0],g->map_animation_names.names[0]);
 for(n=0;n<g->string_count;n++){
  const StringLiteral*s=g->strings+n;
  char key[64];unsigned i,k;
  if(s->owner_kind!=GSC_STRING_OWNER_ANIMTREE)continue;
  if(!string_literal_decoded(g,s)||!s->decoded[0]||!memchr(s->decoded,0,sizeof(key)))return 0;
  for(k=0;s->decoded[k];k++){
   unsigned char c=(unsigned char)s->decoded[k];
   if(c>='A'&&c<='Z')c+='a'-'A';
   if(!((c>='a'&&c<='z')||(c>='0'&&c<='9')||c=='_'))return 0;
   key[k]=(char)c;
  }
  key[k]=0;
  for(i=0;i<staged.count;i++)if(!strcmp(staged.names[i],key))break;
  if(i<staged.count)continue;
  if(staged.count>=GSC_MAP_ANIMATION_CATALOGS)return 0;
  memcpy(staged.names[staged.count++],key,k+1);
 }
 *out=staged;return 1;
}
/* A catalog missing from the VFS is distinct from a malformed catalog.
 * Keep every module, expression and symbol in the linker. The only possible
 * consumers of a missing catalog must be isolated, non-entry bodies. */
static const StringLiteral *animation_namespace_directive(const GscProgram*g,const Expr*e){
 const StringLiteral *context=NULL;int n;
 if(e->owner_module<0||e->owner_module>=g->module_count)return NULL;
 for(n=0;n<g->string_count;++n){
  const StringLiteral*s=&g->strings[n];
  if(s->module==e->owner_module&&s->owner_kind==GSC_STRING_OWNER_ANIMTREE&&
     s->source_offset<e->audit_offset&&(!context||s->source_offset>context->source_offset))context=s;
 }
 return string_literal_decoded(g,context)?context:NULL;
}
static int animation_namespace_missing_index(const GscMapAnimationNames*missing,const char*name){
 unsigned i;
 for(i=0;i<missing->count;i++)if(animation_catalog_name_equal(name,missing->names[i]))return (int)i;
 return -1;
}
static int animation_namespace_isolated(const GscProgram*g,const Func*fn){
 int n;
 /* Include disabled branches, references retained for computed calls and
  * receiver calls. Be conservative even across modules with homonyms. */
 if(callable_name_equal(g,fn->name,"main")||callable_name_equal(g,fn->name,"init")||
    callable_name_equal(g,fn->name,"precache")||callable_name_equal(g,fn->name,"spawner"))return 0;
 for(n=0;n<g->code_count;n++)if(callable_name_equal(g,fn->name,g->code[n].name))return 0;
 for(n=0;n<g->expr_count;n++)if(callable_name_equal(g,fn->name,g->expr[n].name))return 0;
 for(n=0;n<g->string_count;n++)if(string_literal_decoded(g,g->strings+n)&&
    callable_name_equal(g,fn->name,g->strings[n].decoded))return 0;
 return 1;
}
int gsc_program_publish_map_catalogs(GscProgram*g,const GscMapAnimationNames*all,
 const GscMapAnimationNames*available,char*error,size_t cap){
 GscMapAnimationNames checked,missing={0},used={0};
 unsigned char held[MAX_FUNCS]={0};unsigned i;
 int n,f;
 if(!all||!available||!gsc_program_linked_map_declarations(g,&checked)||
    memcmp(&checked,all,sizeof(checked))||!available->count||available->count>checked.count||
    g->func_count<0||g->func_count>MAX_FUNCS)return 0;
 for(i=0;i<checked.count;i++){
  const char*name=checked.names[i];
  if(used.count<available->count&&!memcmp(name,available->names[used.count],64))
   strcpy(used.names[used.count++],name);
  else if(i)strcpy(missing.names[missing.count++],name);
  else return 0;
 }
 if(memcmp(&used,available,sizeof(used)))return 0;
 if(missing.count)for(n=0;n<g->expr_count;n++){
  const Expr*e=g->expr+n;const StringLiteral*s;int absent;
  if(e->kind!=E_ANIM_REF&&e->kind!=E_ANIMTREE_VALUE)continue;
  s=animation_namespace_directive(g,e);if(!s)return 0;
  absent=animation_namespace_missing_index(&missing,s->decoded);if(absent<0)continue;
  for(f=0;f<g->func_count;f++)if(n>=g->funcs[f].expr_start&&n<g->funcs[f].expr_end)break;
  if(f>=g->func_count||g->funcs[f].module!=e->owner_module)return 0;
  if(held[f])continue;
  if(!animation_namespace_isolated(g,g->funcs+f)){
   if(error&&cap)snprintf(error,cap,"missing ATR %s used by %s::%s at line %d",
      s->decoded,g->modules[e->owner_module],g->funcs[f].name,e->line);
   return 0;
  }
  held[f]=(unsigned char)(absent+1);
 }
 for(f=0;f<g->func_count;f++)g->funcs[f].missing_map_tree=held[f];
 g->missing_map_trees=missing;g->map_animation_names=used;g->linked_map_declarations=1;
 return 1;
}
int gsc_program_publish_linked_map_declarations(GscProgram*g,const GscMapAnimationNames*names){
 return gsc_program_publish_map_catalogs(g,names,names,NULL,0);
}
static int animation_namespace_scope(const GscRuntime *r){
    const AnimationNamespace *space;
    if(!r||!r->animation_namespace_enabled||!r->program||r->program!=r->animation_namespace.program||!r->program->animation_namespace_selected||
       !r->anim_data_enabled||r->animation_refs_enabled||r->error[0])return 0;
    space=&r->animation_namespace;
    return space->identity&&space->runtime_identity==r->array_token&&
        space->map_certificate.receipt==r->anim_data.receipt&&space->map_certificate.current==r->anim_data.current&&
        space->map_certificate.receipt&&space->map_certificate.current;
}
static int animation_namespace_identity_valid(const GscRuntime *r,int kind,uint32_t object,uint64_t token){
    if(!animation_namespace_kind(kind)||!animation_namespace_scope(r)||
       token!=r->animation_namespace.identity||!object)return 0;
    return kind==V_ANIMATION_TREE?object<=(uint32_t)animation_namespace_count(r->program):
        object<=(uint32_t)r->animation_namespace.entry_count;
}
static int animation_namespace_value_valid(const GscRuntime *r,const Value *v){
    return v&&animation_namespace_identity_valid(r,v->kind,v->object,v->object_token);
}
static int animation_namespace_quiescent(const GscRuntime *r){
    return r&&!r->started&&!r->advancing&&!r->executing_task&&!r->task_count&&!r->error[0]&&
        !r->animation_namespace_busy&&!r->entity_entry_depth&&!r->entity_prepare_busy&&!r->entity_certificate_busy&&
        !r->entity_sequence_busy&&!r->entity_inheritance_busy&&!r->entity_field_busy&&!r->entity_method_busy;
}
static int animation_namespace_catalog_valid(const GscAnimationCatalog *c,int index,const GscProgram *g){
    uint32_t n;unsigned k;
    if(!c||!c->token||!c->count||c->count>GSC_ANIMATION_CATALOG_CAPACITY||
       !memchr(c->tree,0,sizeof(c->tree))||strcmp(c->tree,animation_namespace_name(g,index)))return 0;
    for(n=0;n<c->count;++n){const GscAnimationCatalogEntry *e=&c->entries[n];
        if(e->ordinal!=n+1||e->parent>=e->ordinal||!e->name[0]||!memchr(e->name,0,sizeof(e->name))||
           (e->flags&~(GSC_ANIMATION_NODE_BRANCH|GSC_ANIMATION_NODE_COMPLETE|GSC_ANIMATION_NODE_LOOPSYNC|GSC_ANIMATION_NODE_NONLOOPSYNC))||
           (!(e->flags&GSC_ANIMATION_NODE_BRANCH)&&e->flags)||
           ((e->flags&GSC_ANIMATION_NODE_LOOPSYNC)&&(e->flags&GSC_ANIMATION_NODE_NONLOOPSYNC)))return 0;
        for(k=0;e->name[k];++k)if(!animation_catalog_id((unsigned char)e->name[k]))return 0;
        if(e->parent&&!(c->entries[e->parent-1].flags&GSC_ANIMATION_NODE_BRANCH))return 0;
    }
    return 1;
}
/* Native455940 installs the implicit root independently of ATR declarations.
 * Portable root metadata is explicit; it is never a fabricated catalog row. */
int gsc_program_select_r233_native_animation_roots(GscProgram*g){if(!g||g->invalid||g->linked||g->module_count||!g->turret_animations_selected||!g->function_admission_selected||g->native_animation_roots_selected)return 0;g->native_animation_roots_selected=1;return 1;}
static int animation_namespace_capacity(const GscProgram*g){return g->native_animation_roots_selected?GSC_R233_ANIMATION_NAMESPACE_CAPACITY:GSC_ANIMATION_REFERENCE_CAPACITY;}
static int animation_namespace_bind_atom(const GscProgram *program,const GscAnimationCatalog *const *catalogs,AnimationNamespace *staged,int n){
    const Expr *e=&program->expr[n];AnimationNamespaceAtom *atom;int tree,found,k,j;
    if(e->kind!=E_ANIM_REF&&e->kind!=E_ANIMTREE_VALUE)return 1;
    const StringLiteral*context=animation_namespace_directive(program,e);
    if(!context)return 0;
    tree=animation_namespace_tree_index_for_program(program,context->decoded);
    if(tree<0){
        if(!program->linked_map_declarations||
           animation_namespace_missing_index(&program->missing_map_trees,context->decoded)<0)return 0;
        for(k=0;k<program->func_count;k++){
            const Func*fn=program->funcs+k;
            if(n>=fn->expr_start&&n<fn->expr_end)return fn->module==e->owner_module&&fn->missing_map_tree;
        }
        return 0;
    }
    if(staged->atom_count>=animation_namespace_capacity(program))return 0;
    atom=&staged->atoms[staged->atom_count++];atom->expr=n;
    if(e->kind==E_ANIMTREE_VALUE){atom->kind=V_ANIMATION_TREE;atom->object=(uint32_t)tree+1;return 1;}
    found=-1;
    for(k=0;k<(int)catalogs[tree]->count;k++)if(animation_catalog_name_equal(catalogs[tree]->entries[k].name,e->name)){
        if(found>=0)return 0;found=k;
    }
    if(program->native_animation_roots_selected&&!strcmp(e->name,"root")){
        if(found>=0)return 0; /* An explicit conflicting declaration is held. */
        for(j=0;j<staged->entry_count;j++)if(staged->entries[j].catalog==(uint32_t)tree&&staged->entries[j].declaration.ordinal==0)break;
        if(j==staged->entry_count){if(j>=animation_namespace_capacity(program))return 0;memset(staged->entries+j,0,sizeof(staged->entries[j]));staged->entries[j].catalog=(uint32_t)tree;staged->entries[j].declaration.flags=GSC_ANIMATION_NODE_BRANCH|GSC_ANIMATION_NODE_IMPLICIT_ROOT;strcpy(staged->entries[j].declaration.name,"root");staged->entry_count++;}
        atom->kind=V_NAMESPACED_ANIMATION;atom->object=(uint32_t)j+1;return 1;
    }
    if(found<0)return 0;
    for(j=0;j<staged->entry_count;j++)if(staged->entries[j].catalog==(uint32_t)tree&&staged->entries[j].declaration.ordinal==(uint32_t)found+1)break;
    if(j==staged->entry_count){if(j>=animation_namespace_capacity(program))return 0;
        staged->entries[j].catalog=(uint32_t)tree;staged->entries[j].declaration=catalogs[tree]->entries[found];staged->entry_count++;
    }
    atom->kind=V_NAMESPACED_ANIMATION;atom->object=(uint32_t)j+1;return 1;
}
/* Input order is declaration preorder. ENGINE inserts at the head of
 * each child list, reserves the whole sibling range, then visits branches. */
typedef struct {
    uint16_t head, next;
    unsigned char referenced, all, keep;
} DynamicTreeWork;
static void dynamic_actor_release(DynamicActorIndex*a){
    uint16_t*p=a->cells;
    memset(a,0,sizeof(*a));
    if(p)GSC_RUNTIME_FREE(p);
}
static int dynamic_actor_begin(DynamicActorIndex*a,unsigned declared){
    if(!a||a->cells||!declared||declared>GSC_ANIMATION_CATALOG_CAPACITY)return 0;
    a->stride=declared+1;
    a->cells=GSC_RUNTIME_CALLOC(5u*a->stride,sizeof(*a->cells));
    return a->cells!=NULL;
}
static int dynamic_actor_link(DynamicActorIndex*a,unsigned index,unsigned ordinal,unsigned parent){
    uint16_t*pair;
    if(!a)return 1;
    if(!a->cells||!index||index>=2*a->stride||parent>=index||!ordinal)return 0;
    pair=a->cells+a->stride+2*index;
    if(pair[0])return 0;
    if(ordinal!=TREE_VOID&&ordinal!=TREE_VOID_LOOP){
        if(ordinal>=a->stride||a->cells[ordinal])return 0;
        a->cells[ordinal]=(uint16_t)index;
    }
    pair[0]=(uint16_t)ordinal;pair[1]=(uint16_t)parent;
    return 1;
}
static unsigned dynamic_actor_lookup(const DynamicActorIndex*a,const DynamicTreeDefinition*d,
    unsigned ordinal,unsigned parentOrdinal){
    unsigned index,parent;
    const uint16_t*rows;
    if(!a||!d||!d->identity||d->identity!=a->definition||!a->cells||
       !ordinal||ordinal>=a->stride||parentOrdinal>=ordinal||d->count>2*a->stride)return 0;
    index=a->cells[ordinal];rows=a->cells+a->stride;
    if(!index||index>=d->count||rows[2*index]!=ordinal)return 0;
    parent=rows[2*index+1];
    if(parent>=index||rows[2*parent]!=parentOrdinal||a->cells[parentOrdinal]!=parent)return 0;
    return index;
}
static int dynamic_tree_index(const GscAnimationCatalog *catalog,const DynamicTreeWork *work,
    DynamicTreeDefinition *out,DynamicActorIndex*a,unsigned parent,unsigned index,unsigned depth){
    unsigned child,start=out->count,pos=start;
    if(depth>63||index>=start||parent>catalog->count)return 0;
    for(child=work[parent].head;child;child=work[child].next){
        if(!work[child].keep)continue;
        if(!dynamic_actor_link(a,pos,child,index))return 0;
        if(pos<DYNAMIC_TREE_MAX){
            out->rows[pos].ordinal=(uint16_t)child;
            out->rows[pos].parent=(uint16_t)index;
        }
        ++pos;
    }
    if(pos==start){
        /* An empty retained branch gets one implicit leaf, root included. */
        unsigned implicit=parent&&(catalog->entries[parent-1].flags&GSC_ANIMATION_NODE_LOOPSYNC)
                ? TREE_VOID_LOOP : TREE_VOID;
        if(!dynamic_actor_link(a,pos,implicit,index))return 0;
        if(pos<DYNAMIC_TREE_MAX){
            out->rows[pos].ordinal=(uint16_t)implicit;
            out->rows[pos].parent=(uint16_t)index;
        }
        ++pos;
    }
    if(index<DYNAMIC_TREE_MAX){
        out->rows[index].first=(uint16_t)start;
        out->rows[index].children=(uint16_t)(pos-start);
    }
    out->count=pos;
    for(child=work[parent].head;child;child=work[child].next){
        if(!work[child].keep)continue;
        if((catalog->entries[child-1].flags&GSC_ANIMATION_NODE_BRANCH)&&
           !dynamic_tree_index(catalog,work,out,a,child,start,depth+1))return 0;
        ++start;
    }
    return 1;
}
static int dynamic_tree_compile(const GscAnimationCatalog *catalog,const AnimationNamespace *space,
    unsigned tree,int checkAll,DynamicTreeWork *work,DynamicTreeDefinition *out,DynamicActorIndex*a){
    unsigned n,parent;
    int j;
    memset(work,0,(catalog->count+1)*sizeof(*work));
    memset(out,0,sizeof(*out));
    work[0].all=(unsigned char)(checkAll!=0);
    for(j=0;j<space->atom_count;++j){
        const AnimationNamespaceAtom *atom=&space->atoms[j];
        const AnimationNamespaceEntry *bound;
        if(atom->kind!=V_NAMESPACED_ANIMATION)continue;
        if(!atom->object||atom->object>(unsigned)space->entry_count)return 0;
        bound=&space->entries[atom->object-1];
        if(bound->catalog!=tree||developer_expr_hidden(space->program,atom->expr))continue;
        n=bound->declaration.ordinal;
        if(n>catalog->count)return 0;
        work[n].referenced=1;
    }
    for(n=1;n<=catalog->count;++n){
        const GscAnimationCatalogEntry *row=&catalog->entries[n-1];
        parent=row->parent;
        if(parent>=n||row->ordinal!=n)return 0;
        work[n].next=work[parent].head;
        work[parent].head=(uint16_t)n;
        work[n].keep=work[parent].all||work[n].referenced;
        work[n].all=work[parent].all||(work[n].referenced&&(row->flags&GSC_ANIMATION_NODE_COMPLETE));
    }
    /* A retained descendant preserves ancestors, without retroactively
     * forcing their unused siblings into a complete group. */
    for(n=catalog->count;n;--n)
        if(work[n].keep)work[catalog->entries[n-1].parent].keep=1;
    out->count=1;
    if(!dynamic_tree_index(catalog,work,out,a,0,0,0))return 0;
    if(out->count>DYNAMIC_TREE_MAX)memset(out->rows,0,sizeof(out->rows));
    return 1;
}
static int dynamic_tree_definitions(AnimationNamespace *space,const GscAnimationCatalog *const *catalogs){
    static uint64_t serial;
    const unsigned count=space->program->map_animation_names.count;
    unsigned i,largest=0;
    DynamicTreeWork *work;
    if(!count||count>GSC_MAP_ANIMATION_CATALOGS||space->program->function_admission_selected)return 0;
    for(i=0;i<count;++i)if(catalogs[i]->count>largest)largest=catalogs[i]->count;
    work=GSC_RUNTIME_CALLOC(largest+1,sizeof(*work));
    if(!work)return 0;
    for(i=0;i<count;++i){
        DynamicTreeDefinition *d=&space->catalogs[i].definition;
        /* Default com_animCheck 0. No native-only roots or alternate
         * developer settings are inferred from the number of declarations. */
        DynamicActorIndex*a=!i&&space->program->map_actor_animations_selected?&space->actorIndex:NULL;
        if(a&&!dynamic_actor_begin(a,catalogs[i]->count))break;
        if(!dynamic_tree_compile(catalogs[i],space,i,0,work,d,a)||serial==UINT64_MAX)break;
        d->identity=++serial;
        if(a)a->definition=d->identity;
    }
    GSC_RUNTIME_FREE(work);
    return i==count;
}

/* Single owner until namespace installation. Keep ordinal selection, native
 * order and pruned ancestors in the existing DynamicActorIndex. Do not retain
 * a borrowed catalog or reconstruct the graph in GAME. */
static int animation_namespace_whole(AnimationNamespace*t,const GscAnimationCatalog *const *catalogs){
    int i;
    for(i=0;i<t->program->expr_count;i++)if(!animation_namespace_bind_atom(t->program,catalogs,t,i))return 0;
    return !t->program->entity_tree_selected||dynamic_tree_definitions(t,catalogs);
}
static int bound_map_program(const GscProgram*g){
    return g&&g->linked&&!g->invalid&&gsc_program_identity(g)&&g->map_actor_animations_selected&&
        g->actor_animations_selected&&g->entity_tree_selected&&g->native_animation_roots_selected&&
        g->animation_namespace_selected&&!g->turret_animations_selected&&!g->function_admission_selected&&
        g->map_animation_names.count&&g->map_animation_names.count<=GSC_MAP_ANIMATION_CATALOGS&&
        !strcmp(g->map_animation_names.names[0],"generic_human");
}
static int bound_map_current(const AnimationNamespace*t,const GscProgram*g,
                             const GscMapAnimationNamespaceSelection*map){
    unsigned i;
    if(!t||!map||!bound_map_program(g)||t->program!=g||t->boundProgram!=gsc_program_identity(g)||t->identity||t->runtime_identity||
       !map->map_certificate.receipt||!map->map_certificate.current||
       map->map_certificate.receipt!=t->map_certificate.receipt||
       map->map_certificate.current!=t->map_certificate.current||
       !t->actorIndex.cells||!t->actorIndex.definition||
       t->actorIndex.definition!=t->catalogs[0].definition.identity||
       t->actorIndex.stride!=t->catalogs[0].declared_count+1)return 0;
    for(i=0;i<g->map_animation_names.count;++i){
        const GscAnimationCatalog*c=map->catalogs[i];
        if(!c||!c->token||!memchr(c->tree,0,sizeof(c->tree))||t->catalogs[i].source_token!=c->token||
           c->count!=t->catalogs[i].declared_count||strcmp(c->tree,t->catalogs[i].tree)||
           !t->catalogs[i].definition.identity||!t->catalogs[i].definition.count)return 0;
    }
    return 1;
}
static void bound_map_release(GscBoundMap*t){
    if(t){dynamic_actor_release(&t->actorIndex);GSC_RUNTIME_FREE(t);}
}
void gsc_bound_map_free(GscBoundMap**owner){
    GscBoundMap*t=owner?*owner:NULL;
    if(t&&t->boundOwner==owner&&!t->selecting){
        *owner=NULL;bound_map_release(t);
    }
}
int gsc_bound_map_overlap(const GscBoundMap*t,const void*p,size_t n){
    return t&&p&&n&&(Cod1ModelStringOverlap(t,sizeof(*t),p,n)||
        (t->actorIndex.cells&&Cod1ModelStringOverlap(t->actorIndex.cells,
          5u*t->actorIndex.stride*sizeof(*t->actorIndex.cells),p,n)));
}
int gsc_program_bind_map(const GscProgram*g,const GscMapAnimationNamespaceSelection*map,GscBoundMap**owner){
    AnimationNamespace*t;
    int i,k;
    if(!owner||!bound_map_program(g)||!map||Cod1ModelStringOverlap(owner,sizeof(*owner),g,sizeof(*g))||
       Cod1ModelStringOverlap(owner,sizeof(*owner),map,sizeof(*map))||*owner||!map->map_certificate.receipt||!map->map_certificate.current)return 0;
    t=GSC_RUNTIME_CALLOC(1,sizeof(*t));if(!t)return 0;
    t->program=g;t->map_certificate=map->map_certificate;t->boundProgram=gsc_program_identity(g);
    for(i=0;i<animation_namespace_count(g);i++){
        const GscAnimationCatalog*c=map->catalogs[i];
        if(!animation_namespace_catalog_valid(c,i,g)||Cod1ModelStringOverlap(owner,sizeof(*owner),c,sizeof(*c))||Cod1ModelStringOverlap(c,sizeof(*c),map,sizeof(*map)))goto failed;
        for(k=0;k<i;k++)if(Cod1ModelStringOverlap(c,sizeof(*c),map->catalogs[k],sizeof(*c)))goto failed;
        strcpy(t->catalogs[i].tree,c->tree);t->catalogs[i].declared_count=c->count;t->catalogs[i].source_token=c->token;
    }
    if(animation_namespace_whole(t,map->catalogs)&&bound_map_current(t,g,map)){
        t->boundOwner=owner;*owner=t;return 1;
    }
failed:
    bound_map_release(t);return 0;
}
GscActorLeafSelection gsc_bound_map_leaves(const GscBoundMap*t,const GscProgram*g,
                                          const GscMapAnimationNamespaceSelection*map){
    GscActorLeafSelection out={0},none={0};
    const GscAnimationCatalog*c;
    unsigned i;
    if(!bound_map_current(t,g,map)||t->selecting||!t->boundOwner||*t->boundOwner!=t)return none;
    c=map->catalogs[0];
    if(!c->count||c->count>GSC_ANIMATION_CATALOG_CAPACITY)return none;
    for(i=0;i<c->count;i++){
        const GscAnimationCatalogEntry*e=c->entries+i;
        if(!t->actorIndex.cells[i+1])continue;
        if(e->ordinal!=i+1||!dynamic_actor_lookup(&t->actorIndex,&t->catalogs[0].definition,i+1,e->parent))return none;
        if(e->flags&GSC_ANIMATION_NODE_BRANCH)continue;
        out.leaves[i>>5]|=UINT32_C(1)<<(i&31);out.count++;
    }
    out.program=gsc_program_identity(g);out.source=c->token;out.declared=c->count;
    out.definition=t->actorIndex.definition;out.nodes=t->catalogs[0].definition.count;
    return out;
}

static int animation_namespace_select_full(GscRuntime *r,const GscAnimationNamespaceSelection *input,const GscAnimationCatalog *wire,const GscMapAnimationNamespaceSelection *map,GscBoundMap**bound){
    static uint64_t serial;static int selecting;
    GscAnimationNamespaceSelection selection;AnimationNamespace *staged=NULL;
    const GscProgram *program;GscMapExecutionCertificate certificate;uint64_t runtime_identity;
    int n,k,accepted;unsigned char admitted[MAX_FUNCS],required[MAX_FUNCS];int scoped;
    const void *descriptor=map?(const void*)map:(const void*)input;size_t descriptor_size=map?sizeof(*map):sizeof(*input);
    if(selecting||serial==UINT64_MAX||!descriptor||(map&&input)||!animation_namespace_quiescent(r)||
       !r->program->animation_namespace_selected||!r->anim_data_enabled||r->animation_refs_enabled||
       r->animation_namespace_enabled||runtime_private_overlap(r,descriptor,descriptor_size)||
       (!!map!=!!r->program->map_animation_names.count))goto refused;
    const GscAnimationCatalog *catalogs[GSC_MAP_ANIMATION_CATALOGS]={0};
    if(map){GscMapAnimationNamespaceSelection copy=*map;for(n=0;n<GSC_MAP_ANIMATION_CATALOGS;n++)catalogs[n]=copy.catalogs[n];certificate=copy.map_certificate;}
    else{selection=*input;for(n=0;n<GSC_ANIMATION_NAMESPACE_CATALOGS;n++)catalogs[n]=selection.catalogs[n];catalogs[3]=wire;certificate=selection.map_certificate;}
    if(!certificate.receipt||!certificate.current||certificate.receipt!=r->anim_data.receipt||certificate.current!=r->anim_data.current)goto refused;
    if(bound){
        if(!map||!*bound||(*bound)->boundOwner!=bound||(*bound)->selecting||
           !bound_map_current(*bound,r->program,map)||runtime_private_overlap(r,bound,sizeof(*bound))||
           runtime_private_overlap(r,*bound,sizeof(**bound))||
           runtime_private_overlap(r,(*bound)->actorIndex.cells,5u*(*bound)->actorIndex.stride*sizeof(uint16_t)))return 0;
        for(n=0;n<animation_namespace_count(r->program);n++){
            const GscAnimationCatalog*c=catalogs[n];
            if(runtime_private_overlap(r,c,sizeof(*c))||Cod1ModelStringOverlap(c,sizeof(*c),descriptor,descriptor_size))return 0;
        }
        staged=*bound;scoped=0;staged->selecting=1;goto install;
    }
    staged=GSC_RUNTIME_CALLOC(1,sizeof(*staged));if(!staged)goto refused;staged->runtime_identity=r->array_token;staged->program=r->program;staged->map_certificate=certificate;
    for(n=0;n<animation_namespace_count(r->program);++n){const GscAnimationCatalog *c=catalogs[n];
        if(!c||runtime_private_overlap(r,c,sizeof(*c))||
           Cod1ModelStringOverlap(c,sizeof(*c),descriptor,descriptor_size)||!animation_namespace_catalog_valid(c,n,r->program))goto refused;
        for(k=0;k<n;++k)if(Cod1ModelStringOverlap(c,sizeof(*c),catalogs[k],sizeof(*c)))goto refused;
        strcpy(staged->catalogs[n].tree,c->tree);staged->catalogs[n].declared_count=c->count;staged->catalogs[n].source_token=c->token;
    }
    /* Legacy profiles still bind the whole retained graph. The additive
     * function-admission profile certifies each COMPLETE function's metadata,
     * before it can enter; unavailable future bodies remain real retained IR. */
    scoped=r->program->function_admission_selected&&r->program->turret_animations_selected;
    if(scoped){int f,pass;
        memcpy(admitted,r->function_admission,sizeof(admitted));memset(required,0,sizeof(required));
        if(!function_admission_collect(r->program,r->program->entry_fn,admitted,required,NULL,0))goto refused;
        /* Current direct/spawn closure owns capacity before future callbacks. */
        for(pass=1;pass>=0;pass--)for(f=0;f<r->program->func_count;f++)if(admitted[f]&&required[f]==pass){
            const Func *fn=&r->program->funcs[f];int atoms=staged->atom_count,entries=staged->entry_count;
            if(fn->expr_start<0||fn->expr_end<fn->expr_start||fn->expr_end>r->program->expr_count)goto refused;
            for(n=fn->expr_start;n<fn->expr_end;n++)if(!developer_expr_hidden(r->program,n)&&
                !animation_namespace_bind_atom(r->program,catalogs,staged,n)){
                admitted[f]=0;staged->atom_count=atoms;staged->entry_count=entries;break;
            }
        }
        for(n=0;n<r->program->expr_count;n++)if((r->program->expr[n].kind==E_ANIM_REF||r->program->expr[n].kind==E_ANIMTREE_VALUE)&&!developer_expr_hidden(r->program,n)){
            for(f=0;f<r->program->func_count;f++)if(n>=r->program->funcs[f].expr_start&&n<r->program->funcs[f].expr_end)break;
            if(f==r->program->func_count&&!animation_namespace_bind_atom(r->program,catalogs,staged,n))goto refused;
        }
        if(!function_admission_current_mask(r->program,r->program->entry_fn,admitted,NULL,0))goto refused;
        if(r->program->entity_tree_selected&&!dynamic_tree_definitions(staged,catalogs))goto refused;
    }else if(!animation_namespace_whole(staged,catalogs))goto refused;
install:
    /* No borrowed catalog/input access follows the callback. */
    program=r->program;runtime_identity=r->array_token;selecting=1;r->animation_namespace_busy=1;r->entity_certificate_busy=1;
    accepted=certificate.current(certificate.receipt);r->entity_certificate_busy=0;r->animation_namespace_busy=0;selecting=0;
    if(accepted!=1||!animation_namespace_quiescent(r)||r->program!=program||r->array_token!=runtime_identity||
       !r->anim_data_enabled||r->animation_refs_enabled||r->animation_namespace_enabled||
       r->anim_data.receipt!=certificate.receipt||r->anim_data.current!=certificate.current||!r->program->animation_namespace_selected)goto refused;
    if(bound){
        if(*bound!=staged||staged->boundOwner!=bound||!staged->selecting||staged->program!=r->program||
           staged->boundProgram!=gsc_runtime_program_identity(r)||staged->identity||staged->runtime_identity||
           staged->map_certificate.receipt!=certificate.receipt||staged->map_certificate.current!=certificate.current)goto refused;
        *bound=NULL;staged->boundOwner=NULL;staged->boundProgram=0;staged->selecting=0;staged->runtime_identity=runtime_identity;
    }
    staged->identity=++serial;r->animation_namespace=*staged;GSC_RUNTIME_FREE(staged);staged=NULL;if(scoped)memcpy(r->function_admission,admitted,sizeof(admitted));r->animation_namespace_enabled=1;return 1;
refused:
    if(bound){if(staged)staged->selecting=0;return 0;}
    if(staged)dynamic_actor_release(&staged->actorIndex);
    GSC_RUNTIME_FREE(staged);return 0;
}

static int animation_namespace_select(GscRuntime*r,const GscAnimationNamespaceSelection*input,const GscAnimationCatalog*wire){return animation_namespace_select_full(r,input,wire,NULL,NULL);}
int gsc_runtime_select_map_animation_namespace(GscRuntime*r,const GscMapAnimationNamespaceSelection*input){return animation_namespace_select_full(r,NULL,NULL,input,NULL);}
int gsc_runtime_accept_bound_map(GscRuntime*r,const GscMapAnimationNamespaceSelection*input,GscBoundMap**owner){
    return owner&&*owner&&animation_namespace_select_full(r,NULL,NULL,input,owner);
}

/* Whole-program selection appends atoms in increasing expression order.
 * Scoped admission uses two passes and may be unsorted; preserve its
 * first-match scan. Neither path bypasses the resource certificate. */
static int animation_namespace_atom_find56(const AnimationNamespace *space,int expression,int sorted){
    int n;
    if(sorted){
        int lo=0,hi=space->atom_count;
        while(lo<hi){
            int mid=lo+(hi-lo)/2;
            if(space->atoms[mid].expr<expression)lo=mid+1;
            else hi=mid;
        }
        return lo<space->atom_count&&space->atoms[lo].expr==expression?lo:-1;
    }
    for(n=0;n<space->atom_count;++n)if(space->atoms[n].expr==expression)return n;
    return -1;
}
/* Look up the copied declaration on every read, including the Results
 * path. Never retain the address of a namespace slot. */
static int animation_namespace_copy_atom(GscRuntime *r,int expression,int line,Value *out){
    int n;Value value;
    n=animation_namespace_atom_find56(&r->animation_namespace,expression,
        !(r->program->function_admission_selected&&r->program->turret_animations_selected));
    if(n>=0){
        memset(&value,0,sizeof(value));value.kind=r->animation_namespace.atoms[n].kind;
        value.object=r->animation_namespace.atoms[n].object;value.object_token=r->animation_namespace.identity;*out=value;return 1;
    }
    return rfail(r,line,"animation namespace atom has no copied declaration");
}
static int animation_namespace_reference_value(GscRuntime *r,const Expr *e,int expression,int line,Value *out){
    if(!e||!out||!animation_namespace_scope(r)||(e->kind!=E_ANIM_REF&&e->kind!=E_ANIMTREE_VALUE))return rfail(r,line,"animation namespace metadata authority unavailable");
    if(!anim_data_current(r,r->executing_task))return 0;
    return animation_namespace_copy_atom(r,expression,line,out);
}
static int animation_namespace_compare(GscRuntime *r,int op,const Value *a,const Value *b,int line,Value *out){
    uint32_t left,right;
    if((op!=T_EQ&&op!=T_NE)||a->kind!=b->kind||!animation_namespace_value_valid(r,a)||!animation_namespace_value_valid(r,b))
        return rfail(r,line,"animation metadata equality requires two current values of the same kind");
    left=a->object;right=b->object;
    if(!anim_data_current(r,r->executing_task))return 0;
    scalar_integer(out,op==T_EQ?left==right:left!=right);return 1;
}

int gsc_runtime_select_animation_namespace(GscRuntime *r,const GscAnimationNamespaceSelection *input){
    return animation_namespace_select(r,input,NULL);
}
