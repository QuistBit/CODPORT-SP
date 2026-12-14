#include "../cod1_gsc/gsc_world_event.h"
/* Native idle combat only. No reentry into a running VM, and no new
 * authority for the already separate deferred and in-flight producers. */
typedef struct {
    GscSession *session;
    uint64_t id;
    GscCombatEventTicket ticket;
    int frame,time,damage,take;
} GscWorldCombat;
static int GscTestWorldScope(const GscWorldCombat *b,GscWorldEvent e){
    const GscCombatEventTicket *t=&b->ticket;
    return gscTestBusy&&!gscTestCompleted&&!gscTestStopRequested&&!level.restarted&&
        !level.spawning&&level.time==b->time&&level.framenum==b->frame&&
        gscTestSession==b->session&&gscTestId==b->id&&gscTestEntityMode==43&&
        gscTestTurret.nativeThreads&&g_gametype.integer==GT_SINGLE_PLAYER&&
        e.damage==b->damage&&e.take==b->take&&e.epoch==t->source.worldEpoch&&
        t->tracked&&t->sourceTracked==1&&t->source.kind==COD1_DAMAGE_SOURCE_WORLD&&
        t->attackerAddress==&g_entities[ENTITYNUM_WORLD]&&e.owner.slot<ENTITYNUM_WORLD&&
        t->ownerAddress==&g_entities[e.owner.slot]&&
        !memcmp(&t->owner,&e.owner,sizeof(t->owner))&&
        G_Cod1GscTestCombatCurrent(t)&&GscTestCombatSourceCurrent(t);
}
static int GscTestWorldCurrent(const void *p,GscWorldEvent e){
    const GscWorldCombat *b=p;
    return GscTestWorldScope(b,e)&&G_Cod1MapEntities()&&GscTestModuleReadCurrent()&&
           GscTestWorldScope(b,e);
}
static int GscTestWorldEvent(const GscCombatEventTicket *ticket,int take,int damage,int *awakened){
    GscWorldCombat b;
    GscWorldEvent e;
    int count;
    b.session=gscTestSession;b.id=gscTestId;b.ticket=*ticket;
    b.frame=level.framenum;b.time=level.time;b.damage=damage;b.take=take;
    e.owner=b.ticket.owner;e.epoch=b.ticket.source.worldEpoch;e.damage=damage;e.take=take;
    if(!GscTestWorldCurrent(&b,e))return 0;
    count=gsc_session_world_event(b.session,b.id,e,GscTestWorldCurrent,&b);
    if(count<0)return 0;
    *awakened=count;return 1;
}
