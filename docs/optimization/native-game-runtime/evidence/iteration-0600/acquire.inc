#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
/* The ordinary inventory path handles slot exchange and ownership. Only
 * the caller owns consumption, notification and freeing the script item. */
int G_Cod1ScriptItemAcquire(const GscEntityRef *item,const GscEntityRef *player,
        int32_t *accepted,int (*current)(void *),void *context) {
    GscEntityRef i,p;
    gentity_t *ent,*other;
    int event,index,wp,outcome;
    if(!item||!player||!accepted||!current||!current(context))return 0;
    i=*item;p=*player;
    if(!G_Cod1EntitySameAllocation(&i)||!G_Cod1EntitySameAllocation(&p)||
       i.slot<MAX_CLIENTS||p.slot>=MAX_CLIENTS||g_gametype.integer!=GT_SINGLE_PLAYER)return 0;
    ent=g_entities+i.slot;other=g_entities+p.slot;index=ent->s.modelindex;
    if(!other->client||other->client->ps.aiChar||!ent->item||index<=0||
       index>=bg_numItems||index>=MAX_ITEMS||ent->item!=&bg_itemlist[index]||
       ent->item->giType!=IT_WEAPON||ent->s.eType!=ET_ITEM||ent->cod1DroppedAmmo||
       ent->spawnflags&~1||!ent->r.linked||!ent->touch||!(ent->r.contents&CONTENTS_TRIGGER))return 0;
    wp=ent->item->giTag;
    if(wp<=0||wp>=WP_NUM_WEAPONS||!CW_WeaponDef(wp))return 0;
    if(!BG_CanItemBeGrabbed(&ent->s,&other->client->ps)){*accepted=0;return 1;}
    event=COM_BitCheck(other->client->ps.weapons,wp)?EV_COD1_WEAPON_AMMO_PICKUP:EV_ITEM_PICKUP;
    if(!current(context)||!G_Cod1EntitySameAllocation(&i)||!G_Cod1EntitySameAllocation(&p))return 0;
    outcome=G_Cod1PickupWeapon(ent,other);
    if(!outcome){*accepted=0;return 1;}
    if(outcome!=RESPAWN_SP)return 0;
    *accepted=1;
    if(G_Cod1EntitySameAllocation(&p)&&other->client){
        if(other->client->pers.predictItemPickup)G_AddPredictableEvent(other,event,index);
        else G_AddEvent(other,event,index);
    }
    if(G_Cod1EntitySameAllocation(&i)&&G_Cod1EntitySameAllocation(&p)&&ent->target)
        G_UseTargets(ent,other);
    return 1;
}
#endif
