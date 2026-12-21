/* Combat publication retains the existing busy/Session and native-tail
 * separation. Selected native source validation never authorizes reentry. */
#include "g_cod1_world_event.inc"
#include "g_cod1_actor_bullet.h"
static int GscTestCombatEvent( const GscCombatEventTicket *ticket,
    const char *event, int take, int damage, int *delivered ) {
    GscCombatEventTicket snapshot;
    GscEventValue values[2];
    char error[GSC_SESSION_ERROR_CAP];
    int accepted = 0, awakened = 0;
    size_t count = damage ? 2 : 1;
    if (!ticket || !ticket->tracked) return 1;
    /* Both the target and attacker belong to the original combat operation.
     * Never recapture a replacement after cvar or native callbacks. */
    snapshot = *ticket;
    if (!G_Cod1GscTestCombatCurrent(&snapshot)) return 0;
    if ((damage && !take) || !gscTestSession || gscTestCompleted ||
        (gscTestEntityMode != 16 && gscTestEntityMode != 17 && gscTestEntityMode != 18 && gscTestEntityMode != 19 && gscTestEntityMode != 20 && gscTestEntityMode != 21 && gscTestEntityMode!=22 && gscTestEntityMode!=23 && gscTestEntityMode!=24 && gscTestEntityMode!=25 && (gscTestEntityMode!=26 && gscTestEntityMode!=27 && (gscTestEntityMode!=28 && (gscTestEntityMode!=29 && (gscTestEntityMode!=30 && (gscTestEntityMode!=31 && (gscTestEntityMode!=32 && (gscTestEntityMode!=33 && (gscTestEntityMode!=34 && (gscTestEntityMode!=35 && (gscTestEntityMode!=36 && (gscTestEntityMode!=37 && (gscTestEntityMode!=38 && (gscTestEntityMode!=39 && (gscTestEntityMode!=40&&(gscTestEntityMode!=41&&(gscTestEntityMode!=42&&gscTestEntityMode!=43)))))))))))))))) && (gscTestEntityMode < 12 || gscTestEntityMode > 13)))
        return G_Cod1GscTestCombatCurrent(&snapshot);
    if(gscTestBusy&&GscNativeTurretCombat(ticket,&snapshot,take,damage)!=0)
        return G_Cod1GscTestCombatCurrent(&snapshot);
    memset(values, 0, sizeof(values));
    if (damage) {
        values[0].kind = GSC_EVENT_NUMBER; values[0].number = (float)take;
        values[1] = snapshot.attacker;
    } else {
        values[0] = snapshot.attacker;
    }
    if (gscTestBusy) {
        if ((gscTestEntityMode==20 || gscTestEntityMode==21 || (gscTestEntityMode==22 || gscTestEntityMode==23 || gscTestEntityMode==24 || gscTestEntityMode==25 || (gscTestEntityMode==26 || (gscTestEntityMode==27 || (gscTestEntityMode==28 || (gscTestEntityMode==29 || (gscTestEntityMode==30 || (gscTestEntityMode==31 || (gscTestEntityMode==32 || (gscTestEntityMode==33 || (gscTestEntityMode==34 || gscTestEntityMode==35 || gscTestEntityMode==36 || gscTestEntityMode==37 || gscTestEntityMode==38 || gscTestEntityMode==39 || (gscTestEntityMode==40||(gscTestEntityMode==41||(gscTestEntityMode==42||gscTestEntityMode==43)))))))))))))) && GscTestBlastEventsProducerActive())
            return GscTestBlastEventsCapture(&snapshot,take,damage);
        gscTestStopRequested = 1;
        (void)gsc_session_notify_entity_with_payload(gscTestSession, gscTestId,
            NULL, event, values, count, &awakened, error, sizeof(error));
        return G_Cod1GscTestCombatCurrent(&snapshot);
    }
    if(!GscTestCombatSourceCurrent(&snapshot))
        return G_Cod1GscTestCombatCurrent(&snapshot);
    if (!GscTestEnter()) return G_Cod1GscTestCombatCurrent(&snapshot);
    /* New combat producers use the bounded six-query lease check. It is not
     * an atomic snapshot of arbitrary engine callback mutations. */
    if(snapshot.sourceTracked==1&&snapshot.source.kind==COD1_DAMAGE_SOURCE_WORLD)
        accepted=GscTestWorldEvent(&snapshot,take,damage,&awakened);
    else if (G_Cod1MapEntities() && g_gametype.integer == GT_SINGLE_PLAYER &&
        GscTestModuleReadCurrent() && gscTestEntityMode >= 12 && gscTestEntityMode<=43 &&
        !gscTestStopRequested && !level.restarted &&
        GscTestCombatSourceCurrent(&snapshot) && G_Cod1GscTestCombatCurrent(&snapshot)) {
        accepted = gsc_session_notify_entity_with_payload(gscTestSession,
            gscTestId, &snapshot.owner, event, values, count, &awakened,
            error, sizeof(error));
    }
    if (accepted && !gscTestStopRequested && awakened > 0)
        G_Printf("[GSC R97] combat event entity=%u generation=%u name=%s awakened=%d\n",
            (unsigned)snapshot.owner.slot, (unsigned)snapshot.owner.generation,
            event, awakened);
    if(delivered)*delivered=accepted&&!gscTestStopRequested;
    GscTestLeave();
    /* Even a refused/cancelled event must not allow the old combat tail to
     * write into another object allocated in this target's former slot. */
    return G_Cod1GscTestCombatCurrent(&snapshot);
}

int G_Cod1GscTestCombatDamageEvent( const GscCombatEventTicket *ticket, int take ) {
    return GscTestCombatEvent(ticket, "damage", take, 1,NULL);
}

int G_Cod1GscTestCombatDeathEvent( const GscCombatEventTicket *ticket ) {
    return GscTestCombatEvent(ticket, "death", 0, 0,NULL);
}

/* A native player impact needs both VM delivery and the same victim after
 * notification. Older callers only ask whether their target still exists. */
int G_Cod1GscPlayerImpactEvent(const GscCombatEventTicket*ticket,int take,int damage){
    int delivered=0;
    if(!ticket||!ticket->tracked||ticket->attacker.kind!=GSC_EVENT_ENTITY||
       ticket->attacker.entity.slot||ticket->attackerAddress!=g_entities||
       !G_Cod1EntitySameAllocation(&ticket->attacker.entity)||
       (damage!=0&&damage!=1)||(damage?take<=0:take!=0)||
       gscTestBusy||gscTestStopRequested||gscTestCompleted)return 0;
    return GscTestCombatEvent(ticket,damage?"damage":"death",take,damage,&delivered)&&delivered;
}
