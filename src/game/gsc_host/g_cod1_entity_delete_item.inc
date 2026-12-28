/* The item is live and linked at admission and throughout death notification.
 * After structural detach and SV_UnlinkEntity it must match the predicted
 * unlinked body, never the pre-unlink interaction predicate. Only R204 owns
 * this transition. Pickup, map construction and other entity kinds do not. */
typedef struct {
    Cod1LiveItem owner;
    cod1ItemLifecycleServices_t services;
    C1CWItem link;
    GscEntityRef prior,following;
    C1LinkTag tag;
} Cod1DeleteItem;

static int DeleteItemCapture(const GscEntityRef *ref,Cod1DeleteItem *snap){
    unsigned key,n=0;
    memset(snap,0,sizeof(*snap));
    /* Static ammo has a world snapshot but no immediate-item DELETE edge. */
    if(!ref||ref->slot>=MAX_GENTITIES||cod1LiveItems.rows[ref->slot].immediate!=1||
       !G_Cod1ContactItemRead(ref,&snap->link))return 0;
    snap->owner=cod1LiveItems.rows[ref->slot];
    snap->services=cod1LiveItems.services;
    /* ContactItemRead already proved a finite, current list and exactly one
     * occurrence. Pin both neighbours of the edge removed by EntityLinkDetach. */
    if(snap->link.parent.epoch){
        for(key=snap->link.first;key!=ref->slot+1;key=cod1EntityLinks[key-1].next){
            if(!key||key>MAX_GENTITIES||++n>MAX_GENTITIES)return 0;
            snap->prior=cod1EntityLinks[key-1].owner;
        }
        if(snap->link.next)snap->following=cod1EntityLinks[snap->link.next-1].owner;
        if(snap->link.named)snap->tag=cod1LinkTags[ref->slot];
    }
    return 1;
}
static int DeleteItemBefore(const GscEntityRef *ref,const Cod1DeleteItem *snap){
    Cod1DeleteItem actual;
    return DeleteItemCapture(ref,&actual)&&!memcmp(&actual,snap,sizeof(actual));
}
static int DeleteItemRowCurrent(const GscEntityRef *ref,const Cod1DeleteItem *snap){
    return LiveItemMap()&&ScriptItemService()&&!cod1LiveItemGuard.active&&
        !cod1EntityLinkBusy&&cod1LiveItems.serial==snap->link.selection&&
        cod1LiveItems.registry.registryRevision==snap->link.registry&&
        CAR_Current(&cod1LiveItems.registry)&&G_Cod1ItemLifecycleOwns(ref)&&
        !memcmp(&cod1LiveItems.services,&snap->services,sizeof(snap->services))&&
        !memcmp(cod1LiveItems.rows+ref->slot,&snap->owner,sizeof(snap->owner));
}
static int DeleteItemDetached(const GscEntityRef *ref,const Cod1DeleteItem *snap){
    const GscEntityRef *parent=&snap->link.parent;
    unsigned first;
    if(!DeleteItemRowCurrent(ref,snap)||cod1EntityLinks[ref->slot].owner.epoch||
       cod1EntityLinkParents[ref->slot].epoch||cod1EntityLinkHeads[ref->slot])return 0;
    if(!parent->epoch)return 1;
    if(!G_Cod1EntitySameAllocation(parent)||
       !EntityLinkSame(parent,cod1EntityLinkParents+parent->slot)||
       (snap->link.named&&!EntityLinkModelCurrent(parent,&snap->tag)))return 0;
    first=cod1EntityLinkHeads[parent->slot];
    if(snap->prior.epoch){
        const C1EntityLink *edge=cod1EntityLinks+snap->prior.slot;
        if(first!=snap->link.first||!G_Cod1EntitySameAllocation(&snap->prior)||
           !EntityLinkOwner(&snap->prior)||!EntityLinkSame(parent,&edge->parent)||
           edge->next!=snap->link.next)return 0;
    }else if(first!=snap->link.next)return 0;
    return !snap->following.epoch||
        (G_Cod1EntitySameAllocation(&snap->following)&&EntityLinkOwner(&snap->following)&&
         EntityLinkSame(parent,&cod1EntityLinks[snap->following.slot].parent));
}
static int DeleteItemAfter(const GscEntityRef *ref,const Cod1DeleteItem *snap,
                           const gentity_t *expected){
    return EntityDeleteOwnerAllowed(ref)&&DeleteItemDetached(ref,snap)&&
        !memcmp(expected,g_entities+ref->slot,sizeof(*expected))&&
        LiveItemOriginalOwner(ref,&snap->owner,0);
}
