/* GAME 254B0 is a linear projectile. Do not assign a player inventory
 * weapon, a grenade timer or a forecast slot to a vehicle round. */
#include "g_cod1_world_shot.h"
#include "bg_cod1_vehicle_ordnance.h"
typedef struct {
    GscEntityRef ref,owner;
    unsigned revision,hash;
    int item,damage,inner,outer,radius,lastFrame,busy,failed;
    C1VFire14Rocket launch;
} C1VehicleProjectile;
static C1VehicleProjectile cod1VehicleRounds[MAX_GENTITIES];
static int cod1VehicleLaunching;

/* A mounted projectile rifle has an impact fuse but no explicit explosion
 * type. Keep that default local to this firing path. The ordinary vehicle
 * request must still supply an explicit rocket. */
static int TurretRoundWeapon(const cwDef_t *w,const C1VFire14Rocket *launch){
    const float *v=launch->velocity;
    double length2=(double)v[0]*v[0]+(double)v[1]*v[1]+(double)v[2]*v[2];
    int speed;
    if(strcmp(CW_String(w,"weaponClass"),"turret")||strcmp(CW_String(w,"stance"),"prone")||
       *CW_String(w,"projExplosionType")||!*CW_String(w,"fireSound")||
       CW_Number(w,"projImpactExplode")!=1||
       !NativeGrenadeInt(w,"projectileSpeed",&speed)||speed<=0)return 0;
    /* Two float normalizations and a rounded multiply in C1VFire14_Launch. */
    return fabs(length2-(double)speed*speed)<=(double)speed*speed*1e-6;
}
static int VehicleRoundWeapon(C1VehicleProjectile *p,int mounted){
    const cwDef_t *w;
    if(p->item<=0||p->item>CW_MAX_DEFS||!(w=CW_Get(p->item-1))||
       !w->hash||!(p->revision=CW_RegistryRevision())||
       strcmp(CW_String(w,"weaponType"),"projectile")||
       (mounted?!TurretRoundWeapon(w,&p->launch):strcmp(CW_String(w,"projExplosionType"),"rocket"))||
       !CW_Number(w,"projImpactExplode")||
       /* The SP tank and artillery rounds have no flight model or trail. */
       *CW_String(w,"projectileModel")||(*CW_String(w,"projectileTrail")&&
       strcmp(CW_String(w,"projectileTrail"),"none"))||
       !NativeGrenadeInt(w,"damage",&p->damage)||p->damage<0||
       !NativeGrenadeInt(w,"explosionInnerDamage",&p->inner)||p->inner<0||
       !NativeGrenadeInt(w,"explosionOuterDamage",&p->outer)||p->outer<0||
       !NativeGrenadeInt(w,"explosionRadius",&p->radius)||p->radius<0)return 0;
    p->hash=w->hash;
    return 1;
}
static int VehicleRoundBody(const C1VehicleProjectile *p){
    const gentity_t *e;
    const C1VFire14Rocket *a=&p->launch;
    if(!G_Cod1EntitySameAllocation(&p->ref)||p->ref.slot>=ENTITYNUM_WORLD||
       p->owner.slot>=ENTITYNUM_WORLD)return 0;
    e=g_entities+p->ref.slot;
    return e->s.eType==ET_MISSILE&&e->s.weapon==WP_NONE&&
        C1VO14_Item(e->s.time2,0)==p->item&&e->s.otherEntityNum==(int)p->owner.slot&&
        e->r.ownerNum==(int)p->owner.slot&&e->parent==g_entities+p->owner.slot&&
        e->s.pos.trType==TR_LINEAR&&e->s.pos.trTime==a->baseTime&&
        VectorCompare(e->s.pos.trBase,a->origin)&&VectorCompare(e->s.pos.trDelta,a->velocity)&&
        e->s.apos.trType==TR_STATIONARY&&VectorCompare(e->s.apos.trBase,a->angles)&&
        !e->s.eFlags&&e->clipmask==COD1_GRENADE_TRACE_MASK&&
        e->nextthink==a->due&&!e->think&&!e->freeAfterEvent&&
        e->methodOfDeath==MOD_ROCKET&&e->splashMethodOfDeath==MOD_ROCKET_SPLASH&&
        e->damage==p->damage&&e->splashDamage==p->inner&&e->cod1ExplosionOuterDamage==p->outer&&
        e->splashRadius==(float)p->radius&&e->cod1ExplosionType==1&&e->cod1ImpactExplode;
}
/* This is a synchronous launch fence only. Once the missile is in the
 * world it belongs to the gun, even if the player leaves the seat. */
typedef struct {
    const GscEntityRef *player,*gun;
    const C1VFire14Rocket *launch;
    int (*current)(void *);
    void *context;
    GscEntityRef seated;
    int now;
} C1MountedLaunch;
static int TurretRoundAttached(const C1MountedLaunch *seat,const C1VehicleProjectile *p){
    const gentity_t *player=g_entities,*gun=g_entities+p->owner.slot;
    return level.time==seat->now&&!memcmp(seat->player,&seat->seated,sizeof(seat->seated))&&
        !memcmp(seat->gun,&p->owner,sizeof(p->owner))&&!memcmp(seat->launch,&p->launch,sizeof(p->launch))&&
        G_Cod1EntitySameAllocation(&seat->seated)&&G_Cod1EntitySameAllocation(&p->owner)&&
        player->client&&player->r.ownerNum==(int)p->owner.slot&&
        player->client->ps.viewlocked_entNum==(int)p->owner.slot&&gun->r.ownerNum==0&&
        gun->classname&&!strcmp(gun->classname,"misc_turret")&&gun->r.linked&&!gun->client&&
        gun->s.eType==ET_GENERAL&&gun->damage==p->damage;
}
static int VehicleLaunchCurrent(const cod1WorldShot_t *shot,const C1MountedLaunch *seat,
                                const C1VehicleProjectile *p,int frame){
    const cwDef_t *w;
    if(cod1VehicleLaunching!=1)return 0;
    if(seat){
        if(!TurretRoundAttached(seat,p)||seat->current(seat->context)!=1||!TurretRoundAttached(seat,p))return 0;
    }else if(!C1WSPost(shot,SH_CHECK,NULL,0)||level.time!=shot->request->now_ms||
             p->owner.epoch!=shot->request->epoch||memcmp(&p->owner,&shot->request->vehicle,sizeof(p->owner)))return 0;
    return cod1VehicleLaunching==1&&level.framenum==frame&&!level.spawning&&!level.restarted&&
        G_Cod1EntitySameAllocation(&p->owner)&&(!p->ref.epoch||G_Cod1EntitySameAllocation(&p->ref))&&
        CW_RegistryRevision()==p->revision&&(w=CW_Get(p->item-1))!=NULL&&w->hash==p->hash;
}
static int VehicleRoundLaunch(const cod1WorldShot_t *shot,C1MountedLaunch *seat,int item,
                              const C1VFire14Rocket *launch){
    C1VehicleProjectile p={0};
    gentity_t *e=NULL;
    int ok=0,frame=level.framenum,now=level.time;
    if(cod1VehicleLaunching){cod1VehicleLaunching=-1;return 0;}
    if(seat){
        if(!seat->current||!seat->gun||!seat->player||seat->player->slot||
           seat->player->epoch!=seat->gun->epoch||seat->gun->slot<MAX_CLIENTS)return 0;
        seat->seated=*seat->player;seat->now=now;p.owner=*seat->gun;
    }else{
        if(!shot||!shot->request||!shot->request->program)return 0;
        p.owner=shot->request->vehicle;
    }
    if(!launch||now<0||now>INT_MAX-30000||
       launch->baseTime!=now-50||launch->due!=now+30000||
       !NativeGrenadeVector(launch->origin)||!NativeGrenadeVector(launch->velocity)||
       !NativeGrenadeVector(launch->angles)||(!launch->velocity[0]&&!launch->velocity[1]&&!launch->velocity[2]))return 0;
    p.item=item;p.launch=*launch;p.lastFrame=-1;
    if(!p.owner.slot||p.owner.slot>=ENTITYNUM_WORLD||!C1VO14_Word(item,0)||!VehicleRoundWeapon(&p,seat!=NULL))return 0;
    cod1VehicleLaunching=1;
    if(!VehicleLaunchCurrent(shot,seat,&p,frame)||
       (level.num_entities>=ENTITYNUM_MAX_NORMAL&&!G_EntitiesFree())||
       !VehicleLaunchCurrent(shot,seat,&p,frame))goto done;
    e=G_Spawn();
    if(!e||!G_Cod1EntityCapture(e,&p.ref)||p.ref.slot>=ENTITYNUM_WORLD||
       p.ref.slot==p.owner.slot||p.ref.epoch!=p.owner.epoch||e!=g_entities+p.ref.slot||
       !VehicleLaunchCurrent(shot,seat,&p,frame))goto done;
    e->classname="rocket";
    e->s.eType=ET_MISSILE;e->s.weapon=WP_NONE;e->s.time2=C1VO14_Word(item,0);
    e->s.otherEntityNum=e->r.ownerNum=(int)p.owner.slot;e->parent=g_entities+p.owner.slot;
    e->r.svFlags=SVF_USE_CURRENT_ORIGIN|SVF_BROADCAST;
    e->damage=p.damage;e->splashDamage=p.inner;e->cod1ExplosionOuterDamage=p.outer;
    e->splashRadius=(float)p.radius;e->methodOfDeath=MOD_ROCKET;e->splashMethodOfDeath=MOD_ROCKET_SPLASH;
    e->cod1ExplosionType=1;e->cod1ImpactExplode=qtrue;e->clipmask=COD1_GRENADE_TRACE_MASK;
    e->nextthink=p.launch.due;e->s.pos.trType=TR_LINEAR;e->s.pos.trTime=p.launch.baseTime;
    VectorCopy(p.launch.origin,e->s.pos.trBase);VectorCopy(p.launch.origin,e->r.currentOrigin);
    VectorCopy(p.launch.velocity,e->s.pos.trDelta);
    e->s.apos.trType=TR_STATIONARY;
    VectorCopy(p.launch.angles,e->s.apos.trBase);VectorCopy(p.launch.angles,e->r.currentAngles);
    trap_LinkEntity(e);
    if(!VehicleLaunchCurrent(shot,seat,&p,frame)||!VehicleRoundBody(&p)||!e->r.linked||
       !VectorCompare(e->r.currentOrigin,p.launch.origin)||!VectorCompare(e->r.currentAngles,p.launch.angles))goto done;
    cod1VehicleRounds[p.ref.slot]=p;
    ok=1;
done:
    if(!ok&&p.ref.epoch&&p.ref.slot<ENTITYNUM_WORLD&&p.ref.slot!=p.owner.slot&&
       e==g_entities+p.ref.slot&&G_Cod1EntitySameAllocation(&p.ref))G_FreeEntity(e);
    cod1VehicleLaunching=0;
    return ok;
}
int G_Cod1VehicleProjectile(const cod1WorldShot_t *shot,int item,const C1VFire14Rocket *launch){
    return VehicleRoundLaunch(shot,NULL,item,launch);
}
int G_Cod1TurretPlayerProjectile(const GscEntityRef *player,const GscEntityRef *gun,int item,
                                  const C1VFire14Rocket *launch,int (*current)(void *),void *context){
    C1MountedLaunch seat={player,gun,launch,current,context};
    return VehicleRoundLaunch(NULL,&seat,item,launch);
}
