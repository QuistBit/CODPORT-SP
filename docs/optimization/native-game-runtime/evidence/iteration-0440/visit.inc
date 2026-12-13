void G_Cod1EntityLinkPlayerBorn(const GscEntityRef *r){
    if(!r || r->slot>=MAX_CLIENTS || !G_Cod1PlayerLinkReady(r) ||
       cod1EntityLinks[r->slot].owner.epoch)return;
    cod1EntityLinks[r->slot].owner=*r;
}
int G_Cod1EntityLinkPlayerBound(const GscEntityRef *r){
    return EntityLinkOwner(r) && r->slot<MAX_CLIENTS && cod1EntityLinks[r->slot].parent.epoch;
}

/* Same edge as a structural child. A player uses the physical tail,
 * never the ordinary entity transform writer. Keep the edge busy until
 * publication returns. A deleted child cannot receive the PS copy. */
int G_Cod1EntityLinkPlayerVisit(const GscEntityRef *child,uint64_t turn,
        int (*publish)(void *,const float *),void *context){
    C1EntityLink before;
    C1LinkTag *tag;
    float frame[12],world[12],origin[3],angles[3];
    const gentity_t *p;
    int ok=0;
    if(cod1EntityLinkBusy){cod1EntityLinkCancelled=1;return 0;}
    if(!publish || !context || !turn || G_Cod1LinkReadStamp(child)!=turn ||
       !G_Cod1EntityLinkPlayerBound(child) || !EntityLinkCapable(child))return 0;
    before=cod1EntityLinks[child->slot];
    if(!G_Cod1EntitySameAllocation(&before.parent))return 0;
    p=g_entities+before.parent.slot;
    tag=before.named?cod1LinkTags+child->slot:NULL;
    memcpy(origin,p->r.currentOrigin,12);memcpy(angles,p->r.currentAngles,12);
    cod1EntityLinkBusy=1;cod1EntityLinkCancelled=0;
    if(!EntityLinkParentFrame(child,&before.parent,tag,turn,frame) ||
       cod1EntityLinkCancelled || !EntityLinkCapable(child) ||
       G_Cod1LinkReadStamp(child)!=turn ||
       memcmp(&before,cod1EntityLinks+child->slot,sizeof(before)) ||
       !C1EL_Multiply(before.local,frame,world) || !publish(context,world))goto done;
    ok=!cod1EntityLinkCancelled && G_Cod1LinkReadStamp(child)==turn &&
       EntityLinkCapable(child) && G_Cod1EntitySameAllocation(&before.parent) &&
       !memcmp(&before,cod1EntityLinks+child->slot,sizeof(before)) &&
       !memcmp(origin,p->r.currentOrigin,12) && !memcmp(angles,p->r.currentAngles,12) &&
       (!tag || EntityLinkModelCurrent(&before.parent,tag));
done:
    cod1EntityLinkBusy=0;cod1EntityLinkCancelled=0;
    return ok;
}
