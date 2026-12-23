/* Training and ordinary campaign maps own different frame providers.
 * The vehicle factory probe alone is not a map Actor selection. */
static int GscTestNativeCombatProfile(void){
    if(gscTestEntityMode!=43)return 0;
#if defined(GSC_TEST_MAP_COMBAT) && GSC_TEST_MAP_COMBAT
    if(gscVehicleFramesSelected||gscOrdinaryBspSelected)
        return gscVehicleFramesSelected&&gscOrdinaryBspSelected&&!gscTestTurret.selected;
#endif
    return gscTestTurret.nativeThreads==1;
}
void G_Cod1GscTestCombatCapture( struct gentity_s *owner,
    struct gentity_s *attacker, GscCombatEventTicket *ticket ) {
    GscCombatEventTicket snapshot;
    GscEntityRef actor;
    if (!ticket) return;
    GscNativeTurretCapture(owner,attacker,ticket);
    memset(ticket, 0, sizeof(*ticket));
    /* The older constructors, absent and completed sessions need no new
     * captures or trap calls. Native combat continues through its old path. */
    if (!gscTestSession || gscTestCompleted ||
        (gscTestEntityMode != 16 && gscTestEntityMode != 17 && gscTestEntityMode != 18 && gscTestEntityMode != 19 && gscTestEntityMode != 20 && gscTestEntityMode != 21 && gscTestEntityMode!=22 && gscTestEntityMode!=23 && gscTestEntityMode!=24 && gscTestEntityMode!=25 && (gscTestEntityMode!=26 && gscTestEntityMode!=27 && (gscTestEntityMode!=28 && (gscTestEntityMode!=29 && (gscTestEntityMode!=30 && (gscTestEntityMode!=31 && (gscTestEntityMode!=32 && (gscTestEntityMode!=33 && (gscTestEntityMode!=34 && (gscTestEntityMode!=35 && (gscTestEntityMode!=36 && (gscTestEntityMode!=37 && (gscTestEntityMode!=38 && (gscTestEntityMode!=39 && (gscTestEntityMode!=40&&(gscTestEntityMode!=41&&(gscTestEntityMode!=42&&gscTestEntityMode!=43)))))))))))))))) && (gscTestEntityMode < 12 || gscTestEntityMode > 13))) return;
    memset(&snapshot, 0, sizeof(snapshot));
    if (!G_Cod1EntityCapture(owner, &snapshot.owner)) return;
    snapshot.ownerAddress = owner; snapshot.attackerAddress = attacker;
    snapshot.tracked = 1;
    snapshot.attacker.kind = GSC_EVENT_UNDEFINED;
    if (GscTestNativeCombatProfile()) {
        snapshot.sourceTracked=G_Cod1DamageSourceCapture(attacker,&snapshot.source)?1:-1;
        if(snapshot.sourceTracked==1&&snapshot.source.kind==COD1_DAMAGE_SOURCE_ENTITY){
            snapshot.attacker.kind=GSC_EVENT_ENTITY;snapshot.attacker.entity=snapshot.source.entity;
        }
    } else if (G_Cod1EntityCapture(attacker, &actor)) {
        snapshot.attacker.kind = GSC_EVENT_ENTITY;
        snapshot.attacker.entity = actor;
    }
    /* The engine's reserved world is not an allocated host entity yet.
     * Keep that limitation explicit rather than manufacture an actor ID. */
    *ticket = snapshot;
}

int G_Cod1GscTestCombatCurrent( const GscCombatEventTicket *ticket ) {
    return !ticket || !ticket->tracked ||
        G_Cod1EntitySameAllocation(&ticket->owner);
}

/* Payload validity is independent of native victim continuation safety. A
 * removed attacker must not stop C cleanup of a still-current victim. */
static int GscTestCombatSourceCurrent(const GscCombatEventTicket*ticket){
    if(!ticket||!ticket->sourceTracked)return 1;
    if(ticket->sourceTracked!=1||!G_Cod1DamageSourceCurrent(&ticket->source))return 0;
    if(ticket->source.kind==COD1_DAMAGE_SOURCE_ENTITY)
        return ticket->attacker.kind==GSC_EVENT_ENTITY&&
            !memcmp(&ticket->attacker.entity,&ticket->source.entity,sizeof(ticket->source.entity));
    /* Preserve the old external payload subset; native WORLD and NONE remain
     * distinct. The internal map adapters construct the VM WORLD object. */
    return ticket->attacker.kind==GSC_EVENT_UNDEFINED;
}
