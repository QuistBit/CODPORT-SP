/* Owned by the same edge as local[]. Keep the name out of the hot
 * entity snapshot. A reused model index cannot renew this binding. */
typedef struct {
    GscTreeModel model;
    int index;
    char name[128];
} C1LinkTag;
static C1LinkTag cod1LinkTags[MAX_GENTITIES];

static int EntityLinkModelCurrent(const GscEntityRef *parent,const C1LinkTag *tag) {
    const GscTreeModel *current;
    if(!parent || parent->slot>=MAX_GENTITIES || !tag->name[0])return 0;
    current=&scriptModelThreads[parent->slot].tree;
    return G_Cod1ScriptTreeCurrent(parent,current) && !memcmp(current,&tag->model,sizeof(*current));
}

static int EntityLinkLookup(const GscEntityLinkRequest *q,C1LinkTag *tag) {
    const GscTreeModel *model;
    cod1ScriptTagResult_t lookup;
    if(q->parent.slot>=MAX_GENTITIES || !G_Cod1ScriptFrameEntered())return 0;
    model=&scriptModelThreads[q->parent.slot].tree;
    if(!G_Cod1ScriptTag(&q->parent,model,q->tag,-1,&lookup))return 0;
    tag->model=*model;
    tag->index=lookup.index;
    strcpy(tag->name,q->tag);
    return 1;
}

/* E0435 lookup can precede the first pose. A bound row is always
 * sampled against the current physical entry and the live parent pose. */
static int EntityLinkParentFrame(const GscEntityRef *child,const GscEntityRef *parent,
        const C1LinkTag *tag,uint64_t turn,float frame[12]) {
    cod1ScriptTagResult_t row;
    const gentity_t *p;
    const GscTreeModel *model;
    float origin[3],angles[3];
    if(!G_Cod1EntitySameAllocation(parent) || !G_Cod1EntitySameAllocation(child))return 0;
    p=g_entities+parent->slot;
    if(!tag)return C1EL_Parent(p->r.currentOrigin,p->r.currentAngles,0,NULL,frame);
    if(!EntityLinkModelCurrent(parent,tag))return 0;
    model=&scriptModelThreads[parent->slot].tree;
    memcpy(origin,p->r.currentOrigin,sizeof(origin));
    memcpy(angles,p->r.currentAngles,sizeof(angles));
    if(!ScriptTagRead(parent,model,tag->name,tag->index,&row,child,turn) ||
       !G_Cod1EntitySameAllocation(child) || !G_Cod1EntitySameAllocation(parent) ||
       !EntityLinkModelCurrent(parent,tag) || memcmp(origin,p->r.currentOrigin,sizeof(origin)) ||
       memcmp(angles,p->r.currentAngles,sizeof(angles)))return 0;
    return C1EL_Parent(origin,angles,1,row.matrix,frame);
}
