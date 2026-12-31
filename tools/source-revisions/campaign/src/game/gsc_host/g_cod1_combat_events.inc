/* Combat publication retains the existing busy/Session and native-tail
 * separation. Selected native source validation never authorizes reentry. */
#include "g_cod1_world_event.inc"
#include "g_cod1_actor_bullet.h"
/* Inside script radiusDamage, the native WORLD ticket remains typed.
 * Keep the original queue for other producers and older Session profiles.
 * No raw engine address or borrowed frame escapes a callback. */
typedef struct {
    GscWorldCombat world;
    uint64_t incarnation;
} GscBlastWorldCombat;
static int GscTestBlastWorldCurrent(const void *p,GscWorldEvent e){
    const GscBlastWorldCombat *b=p;
    const GscWorldCombat *w=&b->world;
    return GscTestBlastEventsProducerActive()&&!gscTestBlastEvents.failed&&
        GscTestBlastEventsLeaseIdentity(w->session,w->id,e.epoch,b->incarnation)&&
        GscTestWorldCurrent(w,e)&&GscTestBlastEventsProducerActive()&&!gscTestBlastEvents.failed&&
        GscTestBlastEventsLeaseIdentity(w->session,w->id,e.epoch,b->incarnation);
}
/* Validate the allocation and VM at the damage boundary, before either
 * health copy can change. A player grenade or magicbullet has no such scope. */
int G_Cod1GscBlastActorCurrent(const GscCombatEventTicket*ticket,uint64_t serial,uint64_t runtime,int now){
    const GscTestBlastEventQueue *q=&gscTestBlastEvents;
    GscWorldCombat b={0};
    GscWorldEvent e={0};
    if(!ticket||!serial||!runtime||now!=level.time||ticket->attacker.kind!=GSC_EVENT_UNDEFINED||
       !GscTestBlastEventsProducerActive()||q->failed||ticket->owner.epoch!=q->epoch||
       !GscTestBlastEventsLeaseIdentity(q->session,q->id,q->epoch,q->incarnation))return 0;
    b.session=q->session;b.id=q->id;b.actorSerial=serial;b.ticket=*ticket;
    b.frame=level.framenum;b.time=now;
    e.owner=ticket->owner;e.epoch=q->epoch;
    return GscTestWorldScope(&b,e)&&
        gsc_session_blast_world_identity(q->session,q->id,q->epoch,q->logical_ms)==runtime;
}
static int GscTestBlastWorldPublish(const GscCombatEventTicket*ticket,int take,int damage,int trigger){
    GscBlastWorldCombat b={0};
    GscWorldEvent e;
    b.incarnation=gscTestBlastEvents.incarnation;
    b.world.session=gscTestSession;b.world.id=gscTestId;b.world.ticket=*ticket;
    b.world.frame=level.framenum;b.world.time=level.time;b.world.damage=damage;b.world.take=take;
    e.owner=ticket->owner;e.epoch=e.owner.epoch;e.damage=damage;e.take=take;
    b.world.actorSerial=G_Cod1ActorDamageIdentity(e.owner);
    if(!GscTestBlastWorldCurrent(&b,e)||
       (trigger?gsc_session_blast_world_trigger(b.world.session,b.world.id,e,GscTestBlastWorldCurrent,&b):
                gsc_session_blast_world_event(b.world.session,b.world.id,e,GscTestBlastWorldCurrent,&b))<0||
       !GscTestBlastWorldCurrent(&b,e))
        return GscTestBlastEventsFailLease(b.world.session,b.world.id,e.epoch,b.incarnation,
            "script radius WORLD notification lost its target, source or Session",NULL,0);
    return 1;
}
static int GscTestBlastWorldEvent(const GscCombatEventTicket*ticket,int take,int damage){
    return GscTestBlastWorldPublish(ticket,take,damage,0);
}
/* GAME 19127 reads the same map bit for script and physical radius damage.
 * The active statement already snapshots it. The missile turn runs idle. */
int G_Cod1MapBlastPlayerFilter(uint64_t epoch){
    if(!GscTestNativeCombatProfile()||gscTestBusy||gscTestCompleted||gscTestStopRequested||
       !epoch||epoch!=G_Cod1EntityMapEpoch())return -1;
    return gsc_session_blast_player_filter(gscTestSession,gscTestId,epoch);
}
int G_Cod1GscBlastTriggerCurrent(void){
    const GscTestBlastEventQueue *q=&gscTestBlastEvents;
    return gscTestBusy&&gscTestSession&&gscTestId&&GscTestBlastEventsProducerActive()&&
        !q->failed&&GscTestBlastEventsLeaseIdentity(gscTestSession,gscTestId,q->epoch,q->incarnation)&&
        gsc_session_blast_world_identity(gscTestSession,gscTestId,q->epoch,q->logical_ms)!=0;
}
int G_Cod1GscBlastBrushEvent(const GscEntityRef*receiver,int take,int death){
    GscCombatEventTicket ticket={0};
    if(!receiver||receiver->slot>=ENTITYNUM_WORLD||(unsigned)death>1||(death?take!=0:take<=0)||
       !G_Cod1GscBlastTriggerCurrent()||!G_Cod1EntitySameAllocation(receiver))return 0;
    G_Cod1GscTestCombatCapture(g_entities+receiver->slot,g_entities+ENTITYNUM_WORLD,&ticket);
    return ticket.tracked&&!memcmp(&ticket.owner,receiver,sizeof(ticket.owner))&&
        GscTestBlastWorldPublish(&ticket,take,!death,0);
}
int G_Cod1GscBlastTriggerInline(const GscEntityRef*receiver){
    GscCombatEventTicket ticket={0};
    if(!receiver||receiver->slot>=ENTITYNUM_WORLD||!GscTestBlastEventsProducerActive()||
       !G_Cod1EntitySameAllocation(receiver))return 0;
    G_Cod1GscTestCombatCapture(g_entities+receiver->slot,g_entities+ENTITYNUM_WORLD,&ticket);
    return ticket.tracked&&!memcmp(&ticket.owner,receiver,sizeof(ticket.owner))&&
        GscTestBlastWorldPublish(&ticket,0,0,1);
}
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
        if(gscTestEntityMode==43&&GscTestBlastEventsProducerActive()&&
           snapshot.attackerAddress==&g_entities[ENTITYNUM_WORLD]&&
           gsc_session_blast_world_selected(gscTestSession))
            return GscTestBlastWorldEvent(&snapshot,take,damage);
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
    if(ticket&&ticket->tracked&&!GscTurretFactoryDamage(&ticket->owner,ticket->ownerAddress,take))return 0;
    return GscTestCombatEvent(ticket, "damage", take, 1,NULL);
}

int G_Cod1GscTestCombatDeathEvent( const GscCombatEventTicket *ticket ) {
    if(!GscTestCombatEvent(ticket, "death", 0, 0,NULL))return 0;
    return !ticket||!ticket->tracked||G_Cod1VehicleAfterDeath(&ticket->owner);
}

/* The projectile's movement turn is outside a script statement.
 * The registered launcher was checked at launch and again on this turn.
 * Never substitute the driver, a new occupant of the slot or worldspawn. */
int G_Cod1GscVehicleImpactEvent(const GscCombatEventTicket*ticket,int take,int damage){
    int delivered=0;
    if(!ticket||!ticket->tracked||ticket->sourceTracked!=1||ticket->attacker.kind!=GSC_EVENT_ENTITY||
       !ticket->attacker.entity.slot||ticket->attacker.entity.slot>=ENTITYNUM_WORLD||
       ticket->attackerAddress!=g_entities+ticket->attacker.entity.slot||
       !GscTestCombatSourceCurrent(ticket)||!G_Cod1EntitySameAllocation(&ticket->attacker.entity)||
       (damage!=0&&damage!=1)||(damage?take<=0:take!=0)||
       gscTestBusy||gscTestStopRequested||gscTestCompleted)return 0;
    return GscTestCombatEvent(ticket,damage?"damage":"death",take,damage,&delivered)&&delivered&&
           GscTestCombatSourceCurrent(ticket);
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
/* 6D230 from an external player impact. This event has no payload.
 * A script-fired bullet uses the invoking VM's ordered shot instead. */
int G_Cod1GscPlayerGunRelease(const GscCombatEventTicket*ticket,const GscEntityRef*gun){
    GscEntityRef owner;
    GscCombatEventTicket hit;
    char error[GSC_SESSION_ERROR_CAP];
    int accepted,awakened=0;
    if(!ticket||!ticket->tracked||ticket->attacker.kind!=GSC_EVENT_ENTITY||
       ticket->attacker.entity.slot||ticket->attackerAddress!=g_entities||
       !gun||!gun->slot||gun->slot>=ENTITYNUM_WORLD||gun->slot==ticket->owner.slot||
       gun->epoch!=ticket->owner.epoch||!gun->generation||!gscTestSession||
       gscTestBusy||gscTestStopRequested||gscTestCompleted)return 0;
    owner=*gun;hit=*ticket;
    if(!GscTestEnter())return 0;
    accepted=G_Cod1MapEntities()&&g_gametype.integer==GT_SINGLE_PLAYER&&
       GscTestModuleReadCurrent()&&gscTestEntityMode==43&&!gscTestStopRequested&&!level.restarted&&
       GscTestCombatSourceCurrent(&hit)&&G_Cod1GscTestCombatCurrent(&hit)&&
       G_Cod1EntitySameAllocation(&owner)&&G_Cod1EntitySameAllocation(&hit.attacker.entity)&&
       gsc_session_notify_entity(gscTestSession,gscTestId,&owner,"turretownerchange",&awakened,error,sizeof(error))&&
       !gscTestStopRequested&&!level.restarted;
    GscTestLeave();
    return accepted&&G_Cod1EntitySameAllocation(&owner)&&G_Cod1EntitySameAllocation(&hit.attacker.entity)&&
           G_Cod1GscTestCombatCurrent(&hit);
}
