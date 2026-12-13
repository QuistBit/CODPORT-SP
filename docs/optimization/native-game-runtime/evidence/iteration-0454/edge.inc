int G_Cod1PlayerLinkOccupied(int slot){
    return slot>=0 && slot<MAX_CLIENTS && cod1EntityLinks[slot].parent.epoch!=0;
}
/* This observes a binding, not a pose. Never acquire a DObj, advance
 * a clock or authorize tag reads in the command phase. */
int G_Cod1PlayerLinkEdge(const GscEntityRef *child,cod1CommandEdge_t *out){
    const C1EntityLink *edge;
    const GscEntityRef *parent;
    const C1LinkTag *tag;
    if(!out || !child || child->slot>=MAX_CLIENTS || cod1EntityLinkBusy ||
       !G_Cod1EntityLinkPlayerBound(child) || !EntityLinkCapable(child))return 0;
    edge=cod1EntityLinks+child->slot;
    parent=&edge->parent;
    if(parent->slot>=MAX_GENTITIES || parent->epoch!=child->epoch ||
       !G_Cod1EntitySameAllocation(parent) ||
       !EntityLinkSame(parent,cod1EntityLinkParents+parent->slot) ||
       !cod1PlayerBinding[child->slot])return 0;
    tag=edge->named?cod1LinkTags+child->slot:NULL;
    if(tag && !EntityLinkModelCurrent(parent,tag))return 0;
    out->parent=*parent;
    out->binding=cod1PlayerBinding[child->slot];
    out->revision=tag?tag->model.revision:0;
    return 1;
}
