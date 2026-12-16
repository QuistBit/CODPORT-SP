/* Only a bound immediate item owns this transform. Its frame must not
 * enter item trajectory integration a second time after the parent visit. */
static int ScriptItemAttached(const GscEntityRef *r){
    return EntityLinkOwner(r)&&cod1EntityLinks[r->slot].parent.epoch!=0;
}
static int ScriptItemLinkBorn(const GscEntityRef *r){
    C1EntityLink *edge;
    if(!ScriptItemBody(r)||EntityLinkOwner(r))return 0;
    edge=cod1EntityLinks+r->slot;
    memset(edge,0,sizeof(*edge));
    edge->owner=*r;
    return 1;
}
int G_Cod1ScriptItemLinkFrame(gentity_t *e){
    int slot;
    GscEntityRef ref;
    if(!e||(slot=e->s.number)<MAX_CLIENTS||slot>=ENTITYNUM_MAX_NORMAL||
       !cod1EntityLinks[slot].parent.epoch)return 0;
    if(e!=g_entities+slot||!G_Cod1EntityCapture(e,&ref)||
       !ScriptItemAttached(&ref)||!ScriptItemBody(&ref)||
       !G_Cod1EntityLinkRunEntity(e)||!ScriptItemBody(&ref))return -1;
    return 1;
}
