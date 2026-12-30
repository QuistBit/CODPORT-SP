/* Immutable compiled order and winning VFS resources. Shared within one
 * allocation epoch and runtime definition. No mutable playback here. */
struct cdAssets_s {
    cdAssets_t *next;
    uint64_t epoch;
    cod1PlaySpace_t space;
    cod1PlayLayout_t layout;
    c1agt14Definition_t def[32];
    c1agf14Topology_t topology;
    float hz[32];
    const c1ar14Root_t *clips[32];
    const c1anm14Metadata_t *meta[32];
    unsigned refs;
};
static cdAssets_t *cdAssetList;
static int cdPlayBusy;
static uint64_t cdPlaySerial;

static void CDPA_Dispose(cdAssets_t *a) {
    unsigned i;
    for (i=0;i<a->space.nodes;++i) {
        if (a->clips[i]) C1AR14_Free((c1ar14Root_t *)a->clips[i]);
        if (a->meta[i]) Z_Free((void *)a->meta[i]);
    }
    Z_Free(a);
}
static void CDPA_Release(cdAssets_t *a) {
    cdAssets_t **link;
    if (!a || --a->refs) return;
    for (link=&cdAssetList;*link;link=&(*link)->next) if (*link==a) {
        *link=a->next;
        CDPA_Dispose(a);
        return;
    }
}
static cdTree_t *CDPA_Find(const cod1PlayRequest_t *q,cdScriptSpace_t *space) {
    cdTree_t *tree;
    const cdTreeSlot_t *s;
    sharedEntity_t *ent;
    space->runtime=q->space.runtime;space->program=q->space.program;
    space->catalog=q->space.catalog;space->index=q->space.index;
    tree=CDP_Current(&q->key,q->topology,q->revision,q->space.definition,
        q->space.nodes,q->gameTime,space);
    if (!tree || (tree->playback ? tree->playback->cursor : 0)!=q->cursor) return NULL;
    s=cdTrees+q->key.slot;
    ent=s->script;
    if (ent->r.bmodel || ent->r.contents || ent->s.solid ||
        ent->s.eType!=ET_GENERAL || ent->s.density!=COD1_SCRIPT_MODEL_NET_MARKER ||
        (ent->r.svFlags&(SVF_BOT|SVF_CASTAI)) || cod1SpatialActors[q->key.slot].active ||
        !CD_QueryResourcesValid(s->server.model)) return NULL;
    return tree;
}
static int CDPA_Still(const cod1PlayRequest_t *q,uint64_t mutation,uint64_t frame) {
    cdScriptSpace_t space;
    return mutation==cod1DObjMutation && frame==SV_Cod1DObjFrameWorkCurrent().generation &&
        CDPA_Find(q,&space)!=NULL;
}
static int CDPA_Decode(cdAssets_t *a,unsigned i,const cod1PlayRequest_t *q,uint64_t mutation,uint64_t frame) {
    char path[80];
    void *bytes=NULL;
    int n,ok;
    c1ar14Root_t *clip=NULL;
    c1anm14Metadata_t *meta;
    strcpy(path,"xanim/");
    strcat(path,a->layout.row[i].name);
    n=FS_ReadFile(path,&bytes);
    ok=n>0 && n<=C1AR14_CLIP_LIMIT && bytes && CDPA_Still(q,mutation,frame) &&
        C1AR14_Decode(bytes,(size_t)n,&clip);
    if (bytes) FS_FreeFile(bytes);
    if (!ok) return 0;
    a->clips[i]=clip;
    if (!CDPA_Still(q,mutation,frame)) return 0;
    meta=Z_Malloc(sizeof(*meta));
    if (!meta) return 0;
    a->meta[i]=meta;
    if (!C1AGM14_Build(clip,meta)) return 0;
    a->hz[i]=meta->frequency;
    return 1;
}
static int CDPA_Load(cdTree_t *tree,const cod1PlayRequest_t *q,const cod1PlayLayout_t *input,uint64_t frame) {
    uint64_t mutation=cod1DObjMutation;
    cdAssets_t *a;
    unsigned i,order[32],count=q->space.nodes;
    if (!input || count<2 || count>32) return 0;
    for (a=cdAssetList;a;a=a->next) {
        if (a->epoch!=q->key.epoch || memcmp(&a->space,&q->space,sizeof(q->space))) continue;
        if (memcmp(&a->layout,input,count*sizeof(input->row[0]))) return 0;
        if (tree->assets) return tree->assets==a;
        if (a->refs==UINT_MAX) return 0;
        ++a->refs;
        tree->assets=a;
        return 1;
    }
    if (tree->assets) return 0;
    a=Z_Malloc(sizeof(*a));
    if (!a) return 0;
    memset(a,0,sizeof(*a));
    a->space=q->space;
    a->epoch=q->key.epoch;
    memcpy(&a->layout,input,count*sizeof(input->row[0]));
    for (i=0;i<count;++i) {
        const cod1PlayRow_t *row=&a->layout.row[i];
        if ((i && row->parent>=i) || (!i && (row->parent || !row->children)) ||
            row->children>=count || (row->children ? row->name[0]!=0 : !CD_Path(row->name,sizeof(row->name)))) goto fail;
        a->def[i].parent=row->parent;
        a->def[i].children=row->children;
        order[i]=i;
    }
    if (!C1AGF14_Build(a->def,count,order,&a->topology)) goto fail;
    for (i=1;i<count;++i) if (!a->def[i].children && !CDPA_Decode(a,i,q,mutation,frame)) goto fail;
    if (!CDPA_Still(q,mutation,frame) || tree->assets) goto fail;
    a->refs=1;a->next=cdAssetList;cdAssetList=a;
    tree->assets=a;
    return 1;
fail:
    CDPA_Dispose(a);
    return 0;
}
