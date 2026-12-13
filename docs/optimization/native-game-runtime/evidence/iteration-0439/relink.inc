/* GAME 450C0 runs after DObj replacement and before entity publication.
 * Only a confirmed missing name or a cleared model authorizes detach. */
int G_Cod1ScriptRelink(const GscEntityRef *parent,const GscTreeModel *previous) {
    ScriptModelThreadOwner *r;
    GscTreeModel current;
    uint32_t next;
    unsigned limit=0;
    int ok=0;
    if(!parent || !previous || parent->slot>=MAX_GENTITIES)return 0;
    next=cod1EntityLinkHeads[parent->slot];
    if(!next)return 1;
    if(cod1EntityLinkBusy){cod1EntityLinkCancelled=1;return 0;}
    r=scriptModelThreads+parent->slot;
    if(!EntityLinkSame(parent,cod1EntityLinkParents+parent->slot) ||
       !G_Cod1ScriptFrameEntered() || !G_Cod1ScriptTreeCurrent(parent,&r->tree) ||
       memcmp(&previous->key,&r->tree.key,sizeof(previous->key)) ||
       r->tree.revision<=previous->revision)return 0;
    current=r->tree;
    cod1EntityLinkBusy=1;
    cod1EntityLinkCancelled=0;
    while(next){
        C1EntityLink *edge;
        C1LinkTag *tag;
        GscEntityRef child;
        cod1ScriptTagResult_t row;
        int found=0;
        if(next>MAX_GENTITIES || ++limit>MAX_GENTITIES)goto done;
        edge=cod1EntityLinks+next-1;
        child=edge->owner;
        if(child.slot!=next-1 || !EntityLinkCapable(&child) ||
           !EntityLinkSame(&edge->parent,parent))goto done;
        next=edge->next;
        if(!edge->named)continue;
        tag=cod1LinkTags+child.slot;
        if(!tag->name[0] || memcmp(&tag->model,previous,sizeof(*previous)))goto done;
        if(current.topology){
            C1LinkTag saved=*tag;
            int missing=0;
            found=ScriptTagQuery(parent,&r->tree,saved.name,-1,&row,NULL,0,&missing);
            if((!found && !missing) || cod1EntityLinkCancelled ||
               !EntityLinkCapable(&child) || !EntityLinkSame(&edge->parent,parent) ||
               edge->next!=next || !edge->named || memcmp(tag,&saved,sizeof(saved)) ||
               !EntityLinkSame(parent,cod1EntityLinkParents+parent->slot) ||
               memcmp(&current,&r->tree,sizeof(current)))goto done;
        }
        if(found){
            tag->model=current;
            tag->index=row.index;
        }else if(!EntityLinkDetach(&child,1))goto done;
    }
    ok=!cod1EntityLinkCancelled;
done:
    cod1EntityLinkBusy=0;
    cod1EntityLinkCancelled=0;
    if(!ok && !memcmp(&r->owner,parent,sizeof(*parent)) &&
       !memcmp(&current,&r->tree,sizeof(current)))r->broken=1;
    return ok;
}
