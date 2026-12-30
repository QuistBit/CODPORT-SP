/* Input order is declaration preorder. ENGINE inserts at the head of
 * each child list, reserves the whole sibling range, then visits branches. */
typedef struct {
    uint16_t head, next;
    unsigned char referenced, all, keep;
} DynamicTreeWork;
static int dynamic_tree_index(const GscAnimationCatalog *catalog,const DynamicTreeWork *work,
    DynamicTreeDefinition *out,unsigned parent,unsigned index,unsigned depth){
    unsigned child,start=out->count,pos=start;
    if(depth>63||index>=start||parent>catalog->count)return 0;
    for(child=work[parent].head;child;child=work[child].next){
        if(!work[child].keep)continue;
        if(pos<DYNAMIC_TREE_MAX){
            out->rows[pos].ordinal=(uint16_t)child;
            out->rows[pos].parent=(uint16_t)index;
        }
        ++pos;
    }
    if(pos==start){
        /* An empty retained branch gets one implicit leaf, root included. */
        if(pos<DYNAMIC_TREE_MAX){
            out->rows[pos].ordinal=parent&&(catalog->entries[parent-1].flags&GSC_ANIMATION_NODE_LOOPSYNC)
                ? TREE_VOID_LOOP : TREE_VOID;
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
           !dynamic_tree_index(catalog,work,out,child,start,depth+1))return 0;
        ++start;
    }
    return 1;
}
static int dynamic_tree_compile(const GscAnimationCatalog *catalog,const AnimationNamespace *space,
    unsigned tree,int checkAll,DynamicTreeWork *work,DynamicTreeDefinition *out){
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
    if(!dynamic_tree_index(catalog,work,out,0,0,0))return 0;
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
        if(!dynamic_tree_compile(catalogs[i],space,i,0,work,d)||serial==UINT64_MAX)break;
        d->identity=++serial;
    }
    GSC_RUNTIME_FREE(work);
    return i==count;
}
