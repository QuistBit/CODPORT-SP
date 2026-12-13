/* During CG_SetNextSnap, before CG_TransitionEntity. The caller supplies
 * a member of the accepted next snapshot. No authority for unrelated rows.
 * Profile mode requires publication by the checked native server path.
 * Never mutate renderer state or borrow one generation's pose for another. */
#ifndef BG_COD1_CONTACT_ROW_H
#define BG_COD1_CONTACT_ROW_H
static int BG_ContactActorProfile(const entityState_t *s,int time){
    if(!s || s->number<=0 || s->number>=ENTITYNUM_WORLD ||
       s->cod1TurretActorTick!=time || s->solid==SOLID_BMODEL)return 0;
    switch(s->cod1TurretActorVersion){
    case COD1_UNMOUNTED_ACTOR_WIRE_VERSION:return C1UAW_Valid(s,time);
    case COD1_SCRIPTED_ACTOR_WIRE_VERSION:return C1ScriptedWireValid(s,time);
    default:return 0;
    }
}
static const entityState_t *BG_ContactActorRow(const entityState_t *current,int currentTime,
        const entityState_t *next,int nextTime){
    if(nextTime<=currentTime || !BG_ContactActorProfile(next,nextTime))return NULL;
    if(!current)return next;
    if(current->number!=next->number)return NULL;
    if(!current->cod1TurretActorVersion){
        if(current->cod1TurretActorGeneration || current->cod1TurretActorTick)return NULL;
        return next;
    }
    if(!BG_ContactActorProfile(current,currentTime))return NULL;
    if(current->cod1TurretEpochLo!=next->cod1TurretEpochLo ||
       current->cod1TurretEpochHi!=next->cod1TurretEpochHi ||
       current->cod1TurretActorGeneration!=next->cod1TurretActorGeneration ||
       ((current->eFlags^next->eFlags)&EF_TELEPORT_BIT))return next;
    return current;
}
#endif
