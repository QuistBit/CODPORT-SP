/* A live rocket and its short-lived event have zero collision contents.
 * Keep the original entity and launcher generations through both states.
 * A classname, a WP number or a rocket event alone is not a receipt. */
#include "g_cod1_rocket_navigation.h"

typedef struct {
    GscEntityRef ref, owner;
    unsigned revision, hash;
    int spawn, definition, due, damage, inner, outer, radius;
    trajectory_t position;
} C1PlayerRocket;
static C1PlayerRocket cod1PlayerRockets[MAX_GENTITIES];

void G_Cod1PlayerRocketBorn(const GscEntityRef *owner, gentity_t *e, int definition) {
    C1PlayerRocket p={0};
    const cwDef_t *w=CW_Get(definition);
    if (!owner || owner->slot || !G_Cod1EntitySameAllocation(owner) ||
        !e || !G_Cod1EntityCapture(e,&p.ref) || p.ref.slot<MAX_CLIENTS ||
        p.ref.slot>=ENTITYNUM_WORLD || p.ref.epoch!=owner->epoch ||
        e!=g_entities+p.ref.slot || e->parent!=g_entities || e->r.ownerNum ||
        level.clients!=g_clients || g_entities->client!=g_clients ||
        g_clients->pers.connected!=CON_CONNECTED || g_clients->ps.aiChar ||
        !w || !w->hash || w!=CW_WeaponDef(WP_PANZERFAUST) ||
        strcmp(CW_String(w,"weaponType"),"projectile") ||
        strcmp(CW_String(w,"projExplosionType"),"rocket") ||
        CW_Number(w,"projImpactExplode")!=1 || !(p.revision=CW_RegistryRevision()) ||
        !NativeGrenadeInt(w,"damage",&p.damage) || !NativeGrenadeInt(w,"explosionInnerDamage",&p.inner) ||
        !NativeGrenadeInt(w,"explosionOuterDamage",&p.outer) || !NativeGrenadeInt(w,"explosionRadius",&p.radius) ||
        e->s.eType!=ET_MISSILE || e->s.weapon!=WP_PANZERFAUST ||
        e->s.pos.trType!=TR_LINEAR || (int64_t)level.time-e->s.pos.trTime!=MISSILE_PRESTEP_TIME ||
        !NativeGrenadeVector(e->s.pos.trBase) || !NativeGrenadeVector(e->s.pos.trDelta) ||
        !VectorCompare(e->r.currentOrigin,e->s.pos.trBase) ||
        e->think!=G_ExplodeMissile || (int64_t)e->nextthink-level.time!=20000) return;
    p.owner=*owner;p.hash=w->hash;p.definition=definition;
    p.spawn=g_clients->ps.persistant[PERS_SPAWN_COUNT];
    p.position=e->s.pos;p.due=e->nextthink;
    cod1PlayerRockets[p.ref.slot]=p;
}

/* G_AddEvent uses a ring. Read the actual final event and its direction.
 * A handheld impact retains the original think deadline until event cleanup.
 * G_RunThink clears it before timeout. Native shells clear it on both paths. */
static int RocketNavigationEvent(const gentity_t *e) {
    unsigned last=((unsigned)e->s.eventSequence-1)&(MAX_EVENTS-1);
    int event=e->s.events[last];
    return e->s.eType==ET_GENERAL && e->freeAfterEvent && e->s.eventSequence>0 &&
        e->eventTime>0 && e->eventTime==e->r.eventTime && e->eventTime<=level.time &&
        e->s.pos.trType==TR_STATIONARY && !e->s.pos.trTime && !e->s.pos.trDuration &&
        !e->s.pos.trDelta[0] && !e->s.pos.trDelta[1] && !e->s.pos.trDelta[2] &&
        VectorCompare(e->s.pos.trBase,e->r.currentOrigin) && CR_IsEvent(&e->s) &&
        !(e->s.time2&CI_RIFLE) && (unsigned)e->s.frame<NUMVERTEXNORMALS &&
        e->s.eventParms[last]==e->s.frame && e->s.eventParm==e->s.frame &&
        event==(CR_NoMarks(&e->s)?EV_COD1_ROCKET_EXPLODE_NOMARKS:EV_COD1_ROCKET_EXPLODE);
}

int G_Cod1RocketNavigation(const GscEntityRef *ref) {
    const gentity_t *e;
    const cwDef_t *w;
    int flight;
    if (!ref || ref->slot<MAX_CLIENTS || ref->slot>=ENTITYNUM_WORLD ||
        !G_Cod1EntitySameAllocation(ref)) return 0;
    e=g_entities+ref->slot;
    if (e->s.number!=(int)ref->slot || !e->classname || strcmp(e->classname,"rocket") ||
        !e->r.linked || e->r.contents || e->r.bmodel || e->client || e->takedamage ||
        e->touch || e->use || e->unlinkAfterEvent || e->neverFree || e->s.eFlags ||
        e->r.svFlags!=(SVF_USE_CURRENT_ORIGIN|SVF_BROADCAST) ||
        !NativeGrenadeVector(e->r.currentOrigin) || e->methodOfDeath!=MOD_ROCKET ||
        e->splashMethodOfDeath!=MOD_ROCKET_SPLASH || e->cod1ExplosionType!=1 ||
        !e->cod1ImpactExplode) return 0;
    flight=e->s.eType==ET_MISSILE;
    if (flight ? (e->freeAfterEvent || e->s.eventSequence || e->eventTime || e->r.eventTime) :
        !RocketNavigationEvent(e)) return 0;
    if (e->s.weapon==WP_NONE) {
        const C1VehicleProjectile *p=cod1VehicleRounds+ref->slot;
        return !memcmp(ref,&p->ref,sizeof(*ref)) && !p->failed &&
            G_Cod1EntitySameAllocation(&p->owner) && p->revision==CW_RegistryRevision() &&
            (w=CW_Get(p->item-1)) && w->hash==p->hash &&
            (flight ? VehicleRoundBody(p) :
             !e->think && !e->nextthink && e->clipmask==COD1_GRENADE_TRACE_MASK &&
             e->parent==g_entities+p->owner.slot && e->r.ownerNum==(int)p->owner.slot &&
             e->s.otherEntityNum==(int)p->owner.slot && e->damage==p->damage &&
             e->splashDamage==p->inner && e->cod1ExplosionOuterDamage==p->outer &&
             e->splashRadius==(float)p->radius);
    }
    if (e->s.weapon==WP_PANZERFAUST) {
        const C1PlayerRocket *p=cod1PlayerRockets+ref->slot;
        return !memcmp(ref,&p->ref,sizeof(*ref)) && G_Cod1EntitySameAllocation(&p->owner) &&
            p->revision==CW_RegistryRevision() && (w=CW_Get(p->definition)) && w->hash==p->hash &&
            level.clients==g_clients && g_entities->client==g_clients &&
            g_clients->pers.connected==CON_CONNECTED &&
            g_clients->ps.persistant[PERS_SPAWN_COUNT]==p->spawn &&
            e->parent==g_entities && !e->r.ownerNum && e->think==G_ExplodeMissile &&
            e->clipmask==MASK_MISSILESHOT && e->damage==p->damage && e->splashDamage==p->inner &&
            e->cod1ExplosionOuterDamage==p->outer && e->splashRadius==(float)p->radius &&
            (flight ? e->nextthink==p->due && !memcmp(&e->s.pos,&p->position,sizeof(p->position)) :
             e->nextthink==p->due || (!e->nextthink && e->eventTime>=p->due && CR_NoMarks(&e->s)));
    }
    return 0;
}
