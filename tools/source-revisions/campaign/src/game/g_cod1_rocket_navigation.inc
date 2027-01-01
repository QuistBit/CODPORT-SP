/* A live rocket and its short-lived event have zero collision contents.
 * Keep the original entity and launcher generations through both states.
 * A classname, a WP number or a rocket event alone is not a receipt. */
#include "g_cod1_rocket_navigation.h"

typedef struct {
    GscEntityRef ref, owner, vehicle;
    uint64_t binding;
    unsigned revision, hash;
    int spawn, definition, due, damage, inner, outer, radius;
    trajectory_t position;
} C1HandheldRocket;
static C1HandheldRocket cod1HandheldRockets[MAX_GENTITIES];

static int HandheldRocketBorn(const GscEntityRef *owner, gentity_t *e, int definition) {
    C1HandheldRocket p={0};
    const cwDef_t *w=CW_Get(definition);
    if (!owner || owner->slot>=ENTITYNUM_WORLD || !G_Cod1EntitySameAllocation(owner) ||
        !e || !G_Cod1EntityCapture(e,&p.ref) || p.ref.slot<MAX_CLIENTS ||
        p.ref.slot>=ENTITYNUM_WORLD || p.ref.epoch!=owner->epoch ||
        p.ref.slot==owner->slot || e!=g_entities+p.ref.slot ||
        e->parent!=g_entities+owner->slot || e->r.ownerNum!=(int)owner->slot ||
        (owner->slot ? owner->slot<MAX_CLIENTS || g_entities[owner->slot].client :
         level.clients!=g_clients || g_entities->client!=g_clients ||
         g_clients->pers.connected!=CON_CONNECTED || g_clients->ps.aiChar) ||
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
        e->think!=G_ExplodeMissile || (int64_t)e->nextthink-level.time!=20000) return 0;
    p.owner=*owner;p.hash=w->hash;p.definition=definition;
    if(!owner->slot){
        p.spawn=g_clients->ps.persistant[PERS_SPAWN_COUNT];
        p.binding=G_Cod1PlayerVehicleLink(owner,&p.vehicle);
    }
    p.position=e->s.pos;p.due=e->nextthink;
    cod1HandheldRockets[p.ref.slot]=p;
    return 1;
}
void G_Cod1PlayerRocketBorn(const GscEntityRef *owner, gentity_t *e, int definition){
    if(owner&&!owner->slot)HandheldRocketBorn(owner,e,definition);
}

/* The actor look host has already bound the weapon and sampled the
 * muzzle. Use the same handheld flight, trigger and impact path as
 * player fire. Do not resolve a projectile with an instant bullet ray. */
int G_Cod1ActorRocketLaunch(const GscEntityRef *owner,int definition,const float *origin,
                            const float *direction,GscEntityRef *out){
    GscEntityRef ref={0};
    gentity_t *e;
    const cwDef_t *w=CW_Get(definition);
    vec3_t start,dir;
    int speed,damage,inner,outer,radius;
    unsigned revision=CW_RegistryRevision(),hash;
    const int now=level.time;
    if(!owner||owner->slot<MAX_CLIENTS||owner->slot>=ENTITYNUM_WORLD||
       !G_Cod1EntitySameAllocation(owner)||g_entities[owner->slot].client||
       !w||!revision||!(hash=w->hash)||w!=CW_WeaponDef(WP_PANZERFAUST)||
       strcmp(CW_String(w,"weaponType"),"projectile")||
       strcmp(CW_String(w,"projExplosionType"),"rocket")||CW_Number(w,"projImpactExplode")!=1||
       !NativeGrenadeInt(w,"projectileSpeed",&speed)||speed<=0||
       !NativeGrenadeInt(w,"damage",&damage)||damage<0||
       !NativeGrenadeInt(w,"explosionInnerDamage",&inner)||inner<0||
       !NativeGrenadeInt(w,"explosionOuterDamage",&outer)||outer<0||
       !NativeGrenadeInt(w,"explosionRadius",&radius)||radius<0||
       !origin||!direction||!out||!NativeGrenadeVector(origin)||!NativeGrenadeVector(direction)||
       now<0||now>INT_MAX-20000||level.spawning||level.restarted||
       (level.num_entities>=ENTITYNUM_MAX_NORMAL&&!G_EntitiesFree()))return 0;
    VectorCopy(origin,start);VectorCopy(direction,dir);
    if(!(VectorNormalize(dir)>0)||!NativeGrenadeVector(dir))return 0;
    e=fire_rocket(g_entities+owner->slot,start,dir);
    if(!e||!G_Cod1EntityCapture(e,&ref))return 0;
    if(ref.epoch!=owner->epoch||ref.slot<MAX_CLIENTS||ref.slot>=ENTITYNUM_WORLD||
       ref.slot==owner->slot||e!=g_entities+ref.slot||!G_Cod1EntitySameAllocation(owner)||
       level.time!=now||revision!=CW_RegistryRevision()||CW_Get(definition)!=w||w->hash!=hash)goto fail;
    e->s.weapon=WP_PANZERFAUST;e->damage=damage;e->splashDamage=inner;
    e->splashRadius=(float)radius;e->cod1ExplosionOuterDamage=outer;
    e->cod1ExplosionType=1;e->cod1ImpactExplode=qtrue;
    VectorScale(dir,(float)speed,e->s.pos.trDelta);
    if(!HandheldRocketBorn(owner,e,definition))goto fail;
    trap_LinkEntity(e);
    if(level.time!=now||!G_Cod1RocketNavigation(&ref))goto fail;
    *out=ref;
    return 1;
fail:
    if(ref.epoch==owner->epoch&&ref.slot!=owner->slot&&G_Cod1EntitySameAllocation(&ref))G_FreeEntity(e);
    return 0;
}

/* A script may delete the shooter and immediately reuse its slot.
 * Never attribute a live round to the replacement entity. */
static int ActorRocketRetired(gentity_t *e){
    const C1HandheldRocket *p;
    GscEntityRef ref;
    if(e->s.weapon!=WP_PANZERFAUST||!G_Cod1EntityCapture(e,&ref)||ref.slot>=ENTITYNUM_WORLD)return 0;
    p=cod1HandheldRockets+ref.slot;
    if(!p->owner.slot||memcmp(&p->ref,&ref,sizeof(ref))||G_Cod1EntitySameAllocation(&p->owner))return 0;
    G_FreeEntity(e);
    return 1;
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
        const C1HandheldRocket *p=cod1HandheldRockets+ref->slot;
        return !memcmp(ref,&p->ref,sizeof(*ref)) && G_Cod1EntitySameAllocation(&p->owner) &&
            p->revision==CW_RegistryRevision() && (w=CW_Get(p->definition)) && w->hash==p->hash &&
            (p->owner.slot ? p->owner.slot>=MAX_CLIENTS && p->owner.slot<ENTITYNUM_WORLD &&
             !g_entities[p->owner.slot].client :
             level.clients==g_clients && g_entities->client==g_clients &&
             g_clients->pers.connected==CON_CONNECTED &&
             g_clients->ps.persistant[PERS_SPAWN_COUNT]==p->spawn) &&
            e->parent==g_entities+p->owner.slot && e->r.ownerNum==(int)p->owner.slot &&
            e->think==G_ExplodeMissile &&
            e->clipmask==MASK_MISSILESHOT && e->damage==p->damage && e->splashDamage==p->inner &&
            e->cod1ExplosionOuterDamage==p->outer && e->splashRadius==(float)p->radius &&
            (flight ? e->nextthink==p->due && !memcmp(&e->s.pos,&p->position,sizeof(p->position)) :
             e->nextthink==p->due || (!e->nextthink && e->eventTime>=p->due && CR_NoMarks(&e->s)));
    }
    return 0;
}

/* The launch point can be inside the moving hull that carries the
 * player. Only retry the initial segment when a point trace identifies
 * that same hull. The second trace still sees everything beyond it. */
static void PlayerRocketRetrace(gentity_t *e,const vec3_t end,trace_t *hit){
    GscEntityRef ref,vehicle;
    const C1HandheldRocket *p;
    gentity_t *hull;
    trace_t point,flight;
    int contents;
    if(!hit->startsolid||e->s.eType!=ET_MISSILE||e->s.weapon!=WP_PANZERFAUST||e->r.ownerNum||
       !VectorCompare(e->r.currentOrigin,e->s.pos.trBase)||
       !G_Cod1EntityCapture(e,&ref)||!G_Cod1RocketNavigation(&ref))return;
    p=cod1HandheldRockets+ref.slot;
    if(!p->binding||p->owner.slot||G_Cod1PlayerVehicleLink(&p->owner,&vehicle)!=p->binding||
       memcmp(&vehicle,&p->vehicle,sizeof(vehicle)))return;
    hull=g_entities+vehicle.slot;
    contents=hull->r.contents;
    if(!hull->r.linked||!(contents&e->clipmask))return;
    trap_Trace(&point,e->r.currentOrigin,e->r.mins,e->r.maxs,e->r.currentOrigin,
               e->r.ownerNum,e->clipmask);
    if(!point.startsolid||!point.allsolid||point.entityNum!=(int)vehicle.slot||
       !G_Cod1EntitySameAllocation(&vehicle)||hull->r.contents!=contents)return;
    hull->r.contents=0;
    trap_Trace(&flight,e->r.currentOrigin,e->r.mins,e->r.maxs,end,e->r.ownerNum,e->clipmask);
    if(!G_Cod1EntitySameAllocation(&vehicle))return;
    hull->r.contents=contents;
    if(G_Cod1RocketNavigation(&ref)&&G_Cod1PlayerVehicleLink(&p->owner,&vehicle)==p->binding&&
       !memcmp(&vehicle,&p->vehicle,sizeof(vehicle)))*hit=flight;
}
