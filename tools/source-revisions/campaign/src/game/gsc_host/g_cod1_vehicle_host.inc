/* Native GAME vehicle constructor shared by map and runtime owners. */
#include "../g_cod1_vehicle.h"
#include "g_cod1_vehicle_bullet.h"
#include "g_cod1_actor_bullet.h"
#include <limits.h>
#include "../bg_cod1_vehicle_resources14.h"
#include "../bg_cod1_script_entity.h"
#include "../g_cod1_vehicle_nodes.h"
#include "../bg_cod1_vehicle_methods14.h"
#include "../bg_cod1_vehicle_frame14.h"
extern int G_Cod1ScriptModelResolve(const char*,const char**);
typedef struct {
 int present,committed,broken,freeing,dobj,modelIndex,deleteAttempted;uint64_t serial,program,treeRevision;
 cod1PlaySpace_t treeSpace;
 uint64_t treeCursor;uint32_t treePending;
 unsigned mode;cod1VehiclePathLease_t pathLease;int firstThink,nextThink;float currentSpeed;
 float childOrigin[2][3],childAngles[2][3];int childLinked[2];
 float bodyAngles[3],gunAngles[3];
 /* Entity trajectory owned by a direct origin write until physics publishes. */
 int fieldOriginActive;
 float fieldOrigin[3];
 int spawnFlags;
 int maxHealth; /* Native entity +1dc, reset with this exact vehicle allocation. */
 int weaponItem;
 unsigned weaponRevision,weaponHash;
 uint64_t weaponEpoch,weaponIncarnation;
 GscEntityRef driver;
 uint64_t driverLife,driverBinding;
 GscEntityRef ejectedDriver;
 uint64_t ejectedLife;
 int driverFollow,driverBlocked;
 GscEntityRef owner,children[2],target;C1V14Record record;cod1DObjSummary_t topology;
 /* The constructor installs collision bounds once. A later model can
  * have a different serialized radius and a different skeleton. */
 c1mBounds_t hull;
 unsigned primaryBones;
 char model[128],targetname[128];
} GscVehicleRow;
/* BSP owners are allocated in the map's original entity order. Model
 * registration, sound children and DObjs require the prepared program
 * and the vehicle bank, which are bound before dispatching map main. */
typedef struct {
    GscEntityRef owner;
    GscVehicleSpawnRequest request;
    uint64_t session;
} GscPlacedVehicle;
static GscPlacedVehicle gscPlacedVehicles[C1V14_CAPACITY];
static unsigned gscPlacedVehicleCount;
static GscVehicleRow gscVehicles[32];
/* Kept outside the hot physics/weapon row. A new serial always starts
 * with an empty list, including a pooled row reused in the same frame. */
static cod1ScriptParts_t gscVehicleParts[32];
static C1V14PathNode gscVehicleGraph[GSC_VEHICLE_NODE_CAPACITY];
static C1VR14Bank gscVehicleBank,gscVehicleScratch;
static uint64_t gscVehicleBankEpoch,gscVehicleSerial;
static int gscVehicleBusy,gscVehicleCancelled;
static int gscVehicleResourceListCount,gscVehicleResourceLength,gscVehicleResourceRead;
static char gscVehicleResourceFile[80];
static int GscVehicleRef(const GscEntityRef*,const GscEntityRef*);
/* The vehicle pool can be reused as soon as the controller detaches.
 * A retained body is indexed by physical allocation, not by vehicle row. */
typedef struct {
    GscEntityRef owner;
    uint64_t serial,topology,treeRevision;
    int modelIndex,published,freeing,contents,deleteAttempted;
    vec3_t origin,angles,mins,maxs;
    cod1PlaySpace_t treeSpace;
    uint64_t treeCursor;
    unsigned boneCount;
    char model[128];
} GscVehicleBodyReceipt;
static GscVehicleBodyReceipt gscVehicleBodies[MAX_GENTITIES];
static int GscVehicleNotifyOwner(const GscEntityRef*,uint64_t);
static int GscVehicleBodyMatches(const GscVehicleBodyReceipt *b,const GscEntityRef *ref){
    const gentity_t *e;
    if(!b->serial||b->freeing||!b->topology||!GscVehicleRef(ref,&b->owner)||
       !G_Cod1EntitySameAllocation(ref))return 0;
    e=g_entities+ref->slot;
    return e->classname&&!strcmp(e->classname,"script_vehicle_corpse")&&
        !e->health&&!e->takedamage&&e->s.eType==ET_GENERAL&&
        e->s.density==COD1_VEHICLE_NET_MARKER&&e->s.modelindex==b->modelIndex;
}
int G_Cod1VehicleBodyPublished(const GscEntityRef *ref){
    return ref&&ref->slot<MAX_GENTITIES&&gscVehicleBodies[ref->slot].published&&
        GscVehicleBodyMatches(gscVehicleBodies+ref->slot,ref);
}
static int GscVehicleReturnedBody(const GscEntityRef *ref,uint64_t serial){
    return serial&&G_Cod1VehicleBodyPublished(ref)&&gscVehicleBodies[ref->slot].serial==serial;
}
static int GscVehicleReleaseBody(const GscEntityRef *ref){
    GscVehicleBodyReceipt *b=gscVehicleBodies+ref->slot,expected;
    cod1DObjFree_t q,request;int status;
    if(!b->serial)return 1;
    if(b->freeing||!GscVehicleRef(ref,&b->owner))return 0;
    b->freeing=1;expected=*b;
    memset(&q,0,sizeof(q));q.version=COD1_DOBJ_VERSION;q.bytes=sizeof(q);
    q.key.epoch=ref->epoch;q.key.slot=ref->slot;q.key.generation=ref->generation;q.key.lease=b->serial;
    request=q;status=trap_Cod1DObjFree(&request);
    if(memcmp(b,&expected,sizeof(expected)))return 0;
    if(status!=COD1_DOBJ_OK||memcmp(&q,&request,sizeof(q))){b->freeing=0;return 0;}
    memset(b,0,sizeof(*b));return 1;
}
static int GscVehicleReleaseMapBodies(void){
    int i,ok=1;
    for(i=0;i<MAX_GENTITIES;i++)if(gscVehicleBodies[i].serial){
        GscEntityRef ref=gscVehicleBodies[i].owner;
        if(G_Cod1EntitySameAllocation(&ref))G_FreeEntity(g_entities+i);
        else if(!GscVehicleReleaseBody(&ref))ok=0;
        if(gscVehicleBodies[i].serial||G_Cod1EntitySameAllocation(&ref))ok=0;
    }
    return ok;
}
static int GscVehicleDeleteStoragePrivate(const void*,size_t);
static int GscVehicleDeleteInProgress(void);
static int GscVehicleDeleteBeforeFree(const GscEntityRef*);
static int GscVehiclePrivate(const void*p,size_t n){return C1V14_Overlap(p,n,gscVehicleParts,sizeof(gscVehicleParts))||C1V14_Overlap(p,n,gscVehicleBodies,sizeof(gscVehicleBodies))||GscVehicleDeleteStoragePrivate(p,n)|| C1V14_Overlap(p,n,gscVehicleGraph,sizeof(gscVehicleGraph))||C1V14_Overlap(p,n,gscVehicles,sizeof(gscVehicles))||C1V14_Overlap(p,n,&gscVehicleBank,sizeof(gscVehicleBank))||C1V14_Overlap(p,n,&gscVehicleScratch,sizeof(gscVehicleScratch))||C1V14_Overlap(p,n,gscSoundIndices,sizeof(gscSoundIndices))||C1V14_Overlap(p,n,g_entities,sizeof(g_entities))||C1V14_Overlap(p,n,&level,sizeof(level));}
typedef struct {uint64_t epoch,soundEpoch;int time;char registry[256][128];} GscVehicleResourceLease;
static int GscVehicleResourceCurrent(void*u){GscVehicleResourceLease*l=u;
 return !gscVehicleCancelled&&G_Cod1EntityMapEpoch()==l->epoch&&l->epoch&&level.time==l->time&&!level.spawning&&!level.restarted&&
  G_Cod1MapEntities()&&g_gametype.integer==GT_SINGLE_PLAYER&&gscSoundEpoch==l->soundEpoch&&!memcmp(gscSoundIndices,l->registry,sizeof(l->registry));}
static int GscVehicleFilesList(void*u,char*out,size_t cap){(void)u;gscVehicleResourceListCount=trap_FS_GetFileList("vehicles","",out,(int)cap);return gscVehicleResourceListCount;}
static int GscVehicleFilesRead(void*u,const char*path,char**out,size_t*bytes){
 fileHandle_t file=0;int length,got;char*p;(void)u;
 Q_strncpyz(gscVehicleResourceFile,path,sizeof(gscVehicleResourceFile));gscVehicleResourceRead=-1;
 length=trap_FS_FOpenFile(path,&file,FS_READ);gscVehicleResourceLength=length;
 if(length<12||length>=8203||!file){if(file)trap_FS_FCloseFile(file);return 0;}
 p=malloc((size_t)length);if(!p){trap_FS_FCloseFile(file);return 0;}
 got=trap_FS_ReadCount(p,length,file);gscVehicleResourceRead=got;trap_FS_FCloseFile(file);
 if(got!=length){free(p);return 0;}*out=p;*bytes=(size_t)length;return 1;
}
static int GscVehicleResourcesBegin(void){GscVehicleResourceLease lease;C1VR14Files files;int ok;
 if(gscVehicleBusy){gscVehicleCancelled=1;return 0;}
 if(gscVehicleBankEpoch)return gscVehicleBankEpoch==G_Cod1EntityMapEpoch();
 memset(&lease,0,sizeof(lease));lease.epoch=G_Cod1EntityMapEpoch();lease.soundEpoch=gscSoundEpoch;lease.time=level.time;memcpy(lease.registry,gscSoundIndices,sizeof(lease.registry));
 gscVehicleBusy=1;gscVehicleCancelled=0;gscVehicleResourceListCount=-1;gscVehicleResourceFile[0]=0;gscVehicleResourceLength=gscVehicleResourceRead=0;
 files.user=&lease;files.current=GscVehicleResourceCurrent;files.list=GscVehicleFilesList;files.read=GscVehicleFilesRead;files.release=GscSoundRelease;
 ok=C1VR14_Load(&files,lease.registry,&gscVehicleScratch,&gscVehicleBank)&&GscVehicleResourceCurrent(&lease);
 if(ok){memcpy(gscSoundIndices,gscVehicleBank.aliases,sizeof(gscSoundIndices));gscSoundEpoch=lease.epoch;gscVehicleBankEpoch=lease.epoch;}
 else {G_Printf("[vehicle resources] refused count=%d file=%s length=%d read=%d current=%d epoch=%llu sound=%llu time=%d/%d spawning=%d restart=%d map=%d gt=%d cancelled=%d\n",gscVehicleResourceListCount,gscVehicleResourceFile,gscVehicleResourceLength,gscVehicleResourceRead,GscVehicleResourceCurrent(&lease),(unsigned long long)lease.epoch,(unsigned long long)gscSoundEpoch,lease.time,level.time,level.spawning,level.restarted,G_Cod1MapEntities(),g_gametype.integer,gscVehicleCancelled);memset(&gscVehicleBank,0,sizeof(gscVehicleBank));}
 gscVehicleBusy=0;return ok;
}
static int GscVehicleRef(const GscEntityRef*a,const GscEntityRef*b){return a->epoch==b->epoch&&a->slot==b->slot&&a->generation==b->generation;}
static cod1SpatialActorKey_t GscVehicleKey(const GscVehicleRow*r){cod1SpatialActorKey_t k;memset(&k,0,sizeof(k));k.epoch=r->owner.epoch;k.slot=r->owner.slot;k.generation=r->owner.generation;k.lease=r->serial;return k;}
static GscVehicleRow*GscVehicleFind(const GscEntityRef*ref){int i;if(!ref)return NULL;for(i=0;i<32;i++)if(gscVehicles[i].present&&GscVehicleRef(&gscVehicles[i].owner,ref))return gscVehicles+i;return NULL;}
static int GscVehicleBody(GscVehicleRow*r){const gentity_t*e;
 if(!r||!r->present||r->broken||!G_Cod1EntitySameAllocation(&r->owner))return 0;e=g_entities+r->owner.slot;
 return e->classname&&!strcmp(e->classname,"script_vehicle")&&!e->client&&!e->aiCharacter&&!e->item&&!e->r.bmodel&&!e->neverFree&&
  e->s.eType==ET_GENERAL&&e->s.density==COD1_VEHICLE_NET_MARKER&&e->s.modelindex==r->modelIndex&&e->model&&!strcmp(e->model,r->model)&&
  e->targetname&&!strcmp(e->targetname,r->targetname)&&!e->touch&&!e->use;
}
/* GAME 3AA9F, 40480 and 404B0. Contents 200000 is the use channel in
 * the campaign. Do not copy the host game's meaning of that bit. */
static int GscVehicleContents(int flags){
 return 0x2080|((flags&1)?0x200000:0);
}
static int GscVehicleDriverCurrent(const GscVehicleRow*r,const gentity_t*vehicle){
 const GscEntityRef *driver=&r->driver;
 const gentity_t *player;
 if(!driver->epoch)return !driver->slot&&!driver->generation&&vehicle->r.ownerNum==ENTITYNUM_NONE;
 if(driver->epoch!=r->owner.epoch||!driver->generation||driver->slot==r->owner.slot||
    driver->slot>=MAX_GENTITIES||vehicle->r.ownerNum!=(int)driver->slot||
    !G_Cod1EntitySameAllocation(driver))return 0;
 player=g_entities+driver->slot;
 return player->client&&player->r.ownerNum==(int)r->owner.slot;
}
static int GscVehicleWeaponReady(const GscVehicleRow*);
static int GscVehicleRegisterWeapon(GscVehicleRow*,const GscVehicleSpawnRequest*,char*,size_t);
static int GscVehiclePreparedHull(GscVehicleRow*r,int health,int contents){gentity_t*e;int i;
 if(!GscVehicleBody(r)||!r->dobj||!r->topology.topologySerial||!GscVehicleWeaponReady(r))return 0;e=g_entities+r->owner.slot;
 if(!e->r.linked||(e->r.svFlags&SVF_NOCLIENT)||
  (r->fieldOriginActive?
   (r->fieldOriginActive!=1||e->s.pos.trType!=TR_STATIONARY||
    e->s.pos.trTime||e->s.pos.trDuration||memcmp(e->s.pos.trBase,r->fieldOrigin,12)||
    e->s.pos.trDelta[0]!=0||e->s.pos.trDelta[1]!=0||e->s.pos.trDelta[2]!=0):
   e->s.pos.trType!=TR_INTERPOLATE)||e->s.apos.trType!=TR_INTERPOLATE||e->r.contents!=contents||e->clipmask!=0x810211||!e->takedamage||e->health!=health||
  e->spawnflags!=r->spawnFlags||!GscVehicleDriverCurrent(r,e)||
  (uint32_t)e->s.effect1Time!=(uint32_t)(r->owner.epoch>>32)||
  (uint32_t)e->s.effect2Time!=r->owner.generation||(uint32_t)e->s.effect3Time!=(uint32_t)r->owner.epoch||
  memcmp(e->s.origin2,r->bodyAngles,12)||memcmp(e->s.cod1TurretAngles,r->gunAngles,12)||
  memcmp(e->r.currentOrigin,r->fieldOriginActive?r->fieldOrigin:r->record.origin,12)||memcmp(e->r.currentAngles,r->record.angles,12)||
  memcmp(e->r.mins,r->hull.mins,12)||memcmp(e->r.maxs,r->hull.maxs,12))return 0;
 if(r->target.epoch){
  if(!r->record.targetActive||r->target.epoch!=r->owner.epoch||r->target.slot>=MAX_GENTITIES||
     r->record.targetEntity!=(int)r->target.slot||!G_Cod1EntitySameAllocation(&r->target))return 0;
 }else if(r->record.targetEntity!=2047||r->target.slot||r->target.generation)return 0;
 for(i=0;i<2;i++)if(r->record.soundEntities[i]!=2047){
  const gentity_t*c;if(!G_Cod1EntitySameAllocation(r->children+i)||r->record.soundEntities[i]!=(int)r->children[i].slot)return 0;
  c=g_entities+r->children[i].slot;if(!c->classname||strcmp(c->classname,"sound_blend")||c->client||c->aiCharacter||c->r.contents||c->r.bmodel||c->neverFree||c->touch||c->use||c->model||c->s.modelindex||c->health||c->takedamage||c->s.eType!=ET_GENERAL||!(c->r.svFlags&SVF_NOCLIENT)||
    c->r.linked!=r->childLinked[i]||memcmp(c->r.currentOrigin,r->childOrigin[i],12)||memcmp(c->r.currentAngles,r->childAngles[i],12))return 0;
 }
 return 1;
}
static int GscVehiclePreparedAtHealth(GscVehicleRow*r,int health){
 return r&&GscVehiclePreparedHull(r,health,GscVehicleContents(r->spawnFlags));
}
static int GscVehicleHealth(const GscVehicleRow*r){
 return r && r->present && G_Cod1EntitySameAllocation(&r->owner) ? g_entities[r->owner.slot].health : 0;
}
static int GscVehiclePrepared(GscVehicleRow*r){return GscVehiclePreparedAtHealth(r,GscVehicleHealth(r));}
static int GscVehicleCommitted(const GscVehicleRow*r,const GscEntityRef*ref,uint64_t serial){
 return r&&r->present&&r->committed&&!r->freeing&&r->serial==serial&&GscVehicleRef(&r->owner,ref);
}
/* GAME 3EEB0. Resolve the physical receiver before applying a live
 * vehicle's damage filters. After script handoff the vehicle pool
 * slot can already have been reused. Only the retained body remains. */
static int GscVehicleRetainedHull(const GscEntityRef*ref,int masked){
    const GscVehicleBodyReceipt*b;
    const gentity_t*e;
    if(!G_Cod1VehicleBodyPublished(ref))return 0;
    b=gscVehicleBodies+ref->slot;e=g_entities+ref->slot;
    return (b->contents==GscVehicleContents(0)||b->contents==GscVehicleContents(1))&&
        e->r.contents==(masked?0:b->contents)&&e->r.linked&&!e->r.bmodel&&
        !e->client&&!e->aiCharacter&&!e->item&&!e->neverFree&&!e->freeAfterEvent&&
        !e->think&&!e->nextthink&&!e->s.loopSound&&
        e->s.pos.trType==TR_STATIONARY&&e->s.apos.trType==TR_STATIONARY&&
        !memcmp(e->r.currentOrigin,b->origin,12)&&!memcmp(e->r.currentAngles,b->angles,12)&&
        !memcmp(e->r.mins,b->mins,12)&&!memcmp(e->r.maxs,b->maxs,12);
}
/* The source MOD is the GAME value, distinct from the donor
 * enum. The definition selects a separate bit for each pair. A script hit
 * (24) passes the filter regardless of those bits. */
static int GscVehicleHitRead(const GscEntityRef*ref,int incident,int mod,cod1VehicleBullet_t*out){
 GscVehicleRow*r;const gentity_t*e;cod1VehicleBullet_t v;
 int index;
 if(!ref||!out||!ref->slot||ref->slot>=ENTITYNUM_WORLD||incident<0||
    gscVehicleBusy||gscVehicleCancelled||!gscTestSession||!gscTestId||
    level.spawning||level.restarted||g_gametype.integer!=GT_SINGLE_PLAYER||
    ref->epoch!=gscVehicleBankEpoch||gscVehicleBankEpoch!=G_Cod1EntityMapEpoch()||
    !G_Cod1MapEntities()||!G_Cod1EntitySameAllocation(ref))return 0;
 r=GscVehicleFind(ref);
 e=g_entities+ref->slot;
 memset(&v,0,sizeof(v));
 v.owner=*ref;v.now=level.time;v.links=e->r.linkcount;v.flags=e->flags;
 v.before=v.after=e->health;v.incident=incident;
 if(!r){
  /* The physical wreck still stops bullets. Pin its published body for
   * the whole ray, without reusing a definition or sending damage to
   * the former script owner. A masked navigation hull cannot be hit. */
  const GscVehicleBodyReceipt*b=gscVehicleBodies+ref->slot;
  if(mod!=1||!GscVehicleRetainedHull(ref,0))return 0;
  v.serial=b->serial;v.topology=b->topology;v.definition=-1;
  memcpy(out,&v,sizeof(v));
  return 1;
 }
 if(!r->serial||!r->program||r->deleteAttempted||
    !GscVehicleCommitted(r,ref,r->serial)||r->record.entity!=(int)ref->slot||
    !GscVehiclePrepared(r))return 0;
 index=r->record.definition;
 if(index<0||(unsigned)index>=gscVehicleBank.count||gscVehicleBank.count>C1V14_DEFINITIONS)return 0;
 v.serial=r->serial;v.topology=r->topology.topologySerial;v.definition=index;
 if(!(v.flags&FL_GODMODE)&&(
     ((mod==1||mod==2)&&gscVehicleBank.definitions[index].bulletDamage)||
     ((mod==3||mod==4)&&gscVehicleBank.definitions[index].grenadeDamage)||
     ((mod==5||mod==6)&&gscVehicleBank.definitions[index].projectileDamage)||mod==24)){
  int64_t health;
  v.damage=incident?incident:1;health=(int64_t)v.before-v.damage;
  v.after=health< -999?-999:(int)health;
 }
 memcpy(out,&v,sizeof(v));
 return 1;
}
int G_Cod1VehicleBulletRead(const GscEntityRef*ref,int incident,cod1VehicleBullet_t*out){
 return GscVehicleHitRead(ref,incident,1,out);
}
int G_Cod1VehicleBulletCurrent(const cod1VehicleBullet_t*v){
 cod1VehicleBullet_t after;
 return v&&G_Cod1VehicleBulletRead(&v->owner,v->incident,&after)&&
   !memcmp(v,&after,sizeof(after));
}
static int GscVehicleRoundCurrent(const cod1VehicleBullet_t*v,int mod,const GscEntityRef*launcher,int health){
 cod1VehicleBullet_t after;
 if(!G_Cod1EntitySameAllocation(launcher)||!GscVehicleHitRead(&v->owner,v->incident,mod,&after)||
    after.before!=health)return 0;
 /* Compare the same physical receiver, including flags and topology.
  * The next projected hit is not part of this contact. */
 after.before=v->before;after.after=v->after;
 return !memcmp(v,&after,sizeof(after));
}
int G_Cod1VehicleProjectileHit(const GscEntityRef*launcher,const GscEntityRef*target,int amount,int splash){
 GscCombatEventTicket ticket={0};
 cod1VehicleBullet_t v;
 int mod=splash?6:5;
 if(!launcher||!target||!launcher->slot||launcher->slot>=ENTITYNUM_WORLD||
    target->slot>=ENTITYNUM_WORLD||target->epoch!=launcher->epoch||amount<0||(unsigned)splash>1||
    !G_Cod1EntitySameAllocation(target)||!G_Cod1EntitySameAllocation(launcher))return -1;
 if(!GscVehicleFind(target))return 0;
 if(!GscVehicleHitRead(target,amount,mod,&v))return -1;
 if(!v.damage)return 1;
 G_Cod1GscTestCombatCapture(g_entities+target->slot,g_entities+launcher->slot,&ticket);
 if(!ticket.tracked||!GscVehicleRef(&ticket.owner,target)||ticket.attacker.kind!=GSC_EVENT_ENTITY||
    !GscVehicleRef(&ticket.attacker.entity,launcher)||!GscVehicleRoundCurrent(&v,mod,launcher,v.before))return -1;
 g_entities[target->slot].health=v.after;
 if(!G_Cod1GscVehicleImpactEvent(&ticket,v.damage,1)||!GscVehicleRoundCurrent(&v,mod,launcher,v.after))return -1;
 if(v.after<=0&&(!G_Cod1GscVehicleImpactEvent(&ticket,0,0)||!GscVehicleRoundCurrent(&v,mod,launcher,v.after)||
      !G_Cod1VehicleAfterDeath(&v.owner)||!GscVehicleRoundCurrent(&v,mod,launcher,v.after)))return -1;
 return 1;
}
extern int MapSessionVehicleBullet(GscSession*,uint64_t,int(*)(void*),void*,const GscActorLookRequest*,
                                   const GscEntityRef*,int,int);
int G_Cod1VehicleBulletStage(int(*current)(void*),void*ctx,const GscActorLookRequest*q,
                             const cod1VehicleBullet_t*v){
 if(!q||q->method!=GSC_ACTOR_LOOK_SHOOT||q->now_ms!=level.time||
    !G_Cod1EntitySameAllocation(&q->entity)||!G_Cod1VehicleBulletCurrent(v))return 0;
 return !v->damage||
   (MapSessionVehicleBullet(gscTestSession,gscTestId,current,ctx,q,&v->owner,v->damage,v->after<=0)&&
    G_Cod1VehicleBulletCurrent(v)&&G_Cod1EntitySameAllocation(&q->entity));
}
/* Native GAME 3AB4A sets flag 0x1000. This permits the node-placement
 * bracket to mask the hull. It does not by itself disconnect a link.
 * A sound child is a distinct, nonsolid allocation of that same owner. */
int G_Cod1VehiclePathState(const GscEntityRef *ref,int masked) {
    GscVehicleRow *r;
    if (!ref || !G_Cod1EntitySameAllocation(ref)) return 0;
    r=GscVehicleFind(ref);
    if (r) {
        if (!GscVehicleCommitted(r,ref,r->serial) ||
            !GscVehiclePreparedHull(r,GscVehicleHealth(r),masked?0:GscVehicleContents(r->spawnFlags))) return 0;
        return 1;
    }
    if(GscVehicleRetainedHull(ref,masked))return 1;
    if (masked) return 0;
    for (unsigned i=0;i<C1V14_CAPACITY;i++) {
        r=gscVehicles+i;
        if (!r->present || !r->committed || r->freeing || r->broken) continue;
        for (unsigned j=0;j<2;j++) {
            const gentity_t *child;
            if (!GscVehicleRef(ref,r->children+j)) continue;
            child=g_entities+ref->slot;
            return GscVehicleBody(r) && r->record.soundEntities[j]==(int)ref->slot &&
                child->classname && !strcmp(child->classname,"sound_blend") &&
                !child->client && !child->aiCharacter && !child->r.contents && !child->r.bmodel &&
                !child->touch && !child->use && !child->takedamage && !child->s.modelindex &&
                child->s.eType==ET_GENERAL && (child->r.svFlags&SVF_NOCLIENT) &&
                child->r.linked==r->childLinked[j] &&
                !memcmp(child->r.currentOrigin,r->childOrigin[j],12) &&
                !memcmp(child->r.currentAngles,r->childAngles[j],12) ? 2 : 0;
        }
    }
    return 0;
}
int G_Cod1VehicleThreadCurrent(const GscEntityRef*ref,uint64_t serial){GscVehicleRow*r=GscVehicleFind(ref);
 if(!GscVehicleCommitted(r,ref,serial))return ref&&GscVehicleNotifyOwner(ref,serial);
 if(!GscVehicleBody(r)){r->broken=1;return 0;}return 1;
}
int G_Cod1VehicleThreadRead(const GscEntityRef*ref,GscEntityExecutionCertificate*out){GscVehicleRow*r;GscEntityExecutionCertificate c;
 if(!ref||!out||GscVehiclePrivate(ref,sizeof(*ref))||GscVehiclePrivate(out,sizeof(*out))||C1V14_Overlap(ref,sizeof(*ref),out,sizeof(*out)))return 0;
 r=GscVehicleFind(ref);if(!r||!G_Cod1VehicleThreadCurrent(ref,r->serial))return 0;
 memset(&c,0,sizeof(c));c.owner=*ref;c.serial=r->serial;c.current=G_Cod1VehicleThreadCurrent;*out=c;return 1;
}
static int GscVehicleSameRow(const GscVehicleRow*r,const GscVehicleRow*copy){return r->present&&r->serial==copy->serial&&GscVehicleRef(&r->owner,&copy->owner);}
/* GAME 46090 clears references on allocation retirement. This is
 * distinct from 3E180. Do not fetch a detach tag or teleport here.
 * The old endpoint may already have gone through memset in 46200. */
static void GscVehicleForgetDriver(GscVehicleRow *r,const GscEntityRef *ref){
    gentity_t *other;
    cod1PlayerLifetime_t life={0};
    if(!r->driver.epoch)return;
    if(GscVehicleRef(&r->owner,ref)){
        if(G_Cod1PlayerLinkSerialCurrent(&r->driver,r->driverBinding)&&
           G_Cod1PlayerLifetimeRead(&r->driver,&life)&&life.completion==r->driverLife){
            other=g_entities+r->driver.slot;
            if(other->client&&other->r.ownerNum==(int)r->owner.slot){
                other->r.ownerNum=ENTITYNUM_NONE;
                other->client->ps.stats[STAT_COD1_MODE]&=~COD1_VEHICLE_WEAPON;
                if(other->client->ps.viewlocked_entNum==(int)r->owner.slot)
                    other->client->ps.viewlocked_entNum=ENTITYNUM_NONE;
                G_Cod1PlayerLifetimeActivity(other);
            }
        }
    }else if(GscVehicleRef(&r->driver,ref)){
        if(GscVehicleBody(r)){
            other=g_entities+r->owner.slot;
            if(other->r.ownerNum==(int)ref->slot)other->r.ownerNum=ENTITYNUM_NONE;
        }
    }else return;
    memset(&r->driver,0,sizeof(r->driver));
    r->driverLife=r->driverBinding=0;r->driverFollow=r->driverBlocked=0;
}
static int GscVehicleDestroy(GscVehicleRow*r,int releaseOwner){GscVehicleRow copy;cod1DObjFree_t freeRequest;int i,status;
 if(!r||!r->present)return 1;if(r->freeing)return 0;copy=*r;r->freeing=1;r->broken=1;
 if(copy.dobj){memset(&freeRequest,0,sizeof(freeRequest));freeRequest.version=COD1_DOBJ_VERSION;freeRequest.bytes=sizeof(freeRequest);freeRequest.key=GscVehicleKey(&copy);
  status=trap_Cod1DObjFree(&freeRequest);if(!GscVehicleSameRow(r,&copy))return status==COD1_DOBJ_OK;
  if(status!=COD1_DOBJ_OK){r->freeing=0;return 0;}r->dobj=0;}
 for(i=0;i<2;i++)if(copy.children[i].epoch&&G_Cod1EntitySameAllocation(copy.children+i)){
  G_FreeEntity(g_entities+copy.children[i].slot);if(!GscVehicleSameRow(r,&copy))return 0;
  if(G_Cod1EntitySameAllocation(copy.children+i)){r->freeing=0;return 0;}
 }
 if(releaseOwner&&G_Cod1EntitySameAllocation(&copy.owner)){
  GscVehicleForgetDriver(r,&copy.owner);
  /* Remove the exact row before ordinary free calls back into this owner. */
  memset(r,0,sizeof(*r));G_FreeEntity(g_entities+copy.owner.slot);
  return !G_Cod1EntitySameAllocation(&copy.owner);
 }
 memset(r,0,sizeof(*r));return 1;
}
/* GAME 3E940. On slot retirement only the matching reference is lost.
 * A missing target leaves the active flag and last offset intact. */
static GscVehicleRow *GscVehicleRetireReferences(const GscEntityRef *ref){
    GscVehicleRow *owner=NULL;int i,k;
    for(i=0;i<32;++i){
        GscVehicleRow *r=gscVehicles+i;
        if(!r->present)continue;
        GscVehicleForgetDriver(r,ref);
        if(GscVehicleRef(&r->owner,ref))owner=r;
        for(k=0;k<2;k++)if(r->children[k].epoch&&GscVehicleRef(&r->children[k],ref)){
            r->record.soundEntities[k]=2047;
            memset(&r->children[k],0,sizeof(r->children[k]));
            r->childLinked[k]=0;
        }
        if(r->target.epoch&&GscVehicleRef(&r->target,ref)){
            r->record.targetEntity=2047;
            memset(&r->target,0,sizeof(r->target));
        }
    }
    return owner;
}
int G_Cod1VehicleBeforeFree(const GscEntityRef*ref){GscVehicleRow*r;
 if(GscVehicleDeleteInProgress())return GscVehicleDeleteBeforeFree(ref);
 if(!ref||ref->slot>=MAX_GENTITIES)return 0;
 r=GscVehicleRetireReferences(ref);
 if(r)return GscVehicleDestroy(r,0);
 return GscVehicleReleaseBody(ref);}
int G_Cod1VehicleMapCleanup(void){int i,ok=1;
 if(gscVehicleBusy){gscVehicleCancelled=1;return 0;}
 gscPlacedVehicleCount=0;
 for(i=0;i<32;i++)if(gscVehicles[i].present&&!GscVehicleDestroy(gscVehicles+i,1))ok=0;
 if(!GscVehicleReleaseMapBodies())ok=0;
 if(ok){memset(&gscVehicleBank,0,sizeof(gscVehicleBank));memset(&gscVehicleScratch,0,sizeof(gscVehicleScratch));gscVehicleBankEpoch=0;}return ok;
}
typedef struct {GscVehicleSpawnRequest request;const GscVehicleSpawnRequest*borrowed;GscVehicleRow*row;GscEntityRef owner;uint64_t serial,epoch;int time;int(*current)(void*);void*context;} GscVehicleLease;
static int GscVehicleCurrent(GscVehicleLease*l){return !gscVehicleCancelled&&gscVehicleBusy&&level.time==l->time&&l->epoch==G_Cod1EntityMapEpoch()&&l->epoch==gscVehicleBankEpoch&&
 !memcmp(l->borrowed,&l->request,sizeof(l->request))&&!level.restarted&&!level.spawning&&l->current(l->context)==1&&
 !gscVehicleCancelled&&!memcmp(l->borrowed,&l->request,sizeof(l->request))&&level.time==l->time&&l->epoch==G_Cod1EntityMapEpoch()&&(!l->row||(l->row->present&&l->row->serial==l->serial&&GscVehicleRef(&l->row->owner,&l->owner)&&G_Cod1EntitySameAllocation(&l->owner)));}
static const char *const gscVehicleTagName[C1VT14_COUNT]={
 C1VT14_NAMES
};
/* Initial roles on the primary model. Subsequent refreshes bind the
 * same names on the candidate DObj before publishing its topology. */
static int GscVehicleBindTags(GscVehicleLease*l){
 GscVehicleRow*r=l->row,before=*r;
 int32_t tags[C1VT14_COUNT];
 unsigned i,index=(unsigned)r->record.definition;
 if(index>=gscVehicleBank.count||index>=C1V14_DEFINITIONS)return 0;
 for(i=0;i<C1VT14_COUNT;i++){
  cod1DObjQuery_t q={0},expected;
  cod1DObjQueryResult_t result={0};
  int status;
  q.version=COD1_DOBJ_QUERY_VERSION;q.bytes=sizeof(q);
  q.key=GscVehicleKey(&before);q.topologySerial=before.topology.topologySerial;
  q.phase=COD1_DOBJ_QUERY_BONE;strcpy(q.tag,gscVehicleTagName[i]);expected=q;
  status=trap_Cod1DObjQuery(&q,&result);
  if(!GscVehicleCurrent(l)||memcmp(r,&before,sizeof(before))||!GscVehiclePrepared(r)||
     memcmp(&q,&expected,sizeof(q))||status!=COD1_DOBJ_OK||
     result.version!=q.version||result.bytes!=sizeof(result)||
     result.topologySerial!=q.topologySerial||result.modelCount!=1||
     result.boneCount!=before.topology.boneCount||!memchr(result.model,0,sizeof(result.model))||
     strcmp(result.model,before.model))return 0;
  tags[i]=result.boneIndex;
 }
 if(!C1V14_TagsValid(gscVehicleBank.definitions[index].type,before.topology.boneCount,tags))return 0;
 memcpy(r->record.tags,tags,sizeof(tags));
 return 1;
}
static int GscVehicleCreateEntity(GscEntityRef*out){gentity_t*e;
 if(level.num_entities<MAX_CLIENTS||level.num_entities>ENTITYNUM_MAX_NORMAL||(level.num_entities==ENTITYNUM_MAX_NORMAL&&!G_EntitiesFree()))return 0;
 e=G_Spawn();return G_Cod1EntityCapture(e,out);
}
static int GscVehicleConstruct(const GscEntityRef*placed,const GscVehicleSpawnRequest*input,GscVehicleSpawnTicket*out,char*error,size_t cap,int(*current)(void*),void*context){
 GscVehicleLease lease;GscVehicleRow*r=NULL;GscEntityRef mainRef;gentity_t*e;const C1V14Definition*d;const char*modelPath=NULL;
 cod1DObjBuild_t build;cod1DObjSummary_t topology;int i,index=-1,modelIndex,children[2]={2047,2047},ok=0;
 if(gscVehicleBusy){gscVehicleCancelled=1;return 0;}
 if(!input||!out||!current||(cap&&!error)||GscVehiclePrivate(input,sizeof(*input))||GscVehiclePrivate(out,sizeof(*out))||GscVehiclePrivate(error,cap)||C1V14_Overlap(input,sizeof(*input),out,sizeof(*out))||C1V14_Overlap(input,sizeof(*input),error,cap)||C1V14_Overlap(out,sizeof(*out),error,cap)||!input->program||!memchr(input->model,0,128)||!memchr(input->targetname,0,128)||!memchr(input->definition,0,128))return 0;
 if(!gscVehicleBankEpoch||gscVehicleBankEpoch!=G_Cod1EntityMapEpoch()||gscVehicleSerial==UINT64_MAX)return 0;
 if(gscSoundEpoch!=gscVehicleBankEpoch)return 0;
 index=C1VR14_Definition(&gscVehicleBank,gscSoundIndices,input->definition);
 if(index<0)return 0;d=gscVehicleBank.definitions+index;
 if(d->type<0||d->type>4||(d->type>=2&&(d->steerWheels||d->textureScroll)))return 0;
 for(i=0;i<3;i++)if(!isfinite(input->origin[i])||!isfinite(input->angles[i]))return 0;
 for(i=0;i<32;i++)if(!gscVehicles[i].present){r=gscVehicles+i;break;}if(!r)return 0;
 memset(&lease,0,sizeof(lease));lease.request=*input;lease.borrowed=input;lease.epoch=G_Cod1EntityMapEpoch();lease.time=level.time;lease.current=current;lease.context=context;
 gscVehicleBusy=1;gscVehicleCancelled=0;
 if(!GscVehicleCurrent(&lease))goto done;
 if(placed){
  mainRef=*placed;
  if(!G_Cod1EntitySameAllocation(&mainRef)||GscVehicleFind(&mainRef))goto done;
  e=g_entities+mainRef.slot;
  if(!e->classname||strcmp(e->classname,"script_vehicle")||!e->model||strcmp(e->model,input->model)||
     strcmp(e->targetname?e->targetname:"",input->targetname)||e->r.linked||e->r.bmodel||
     memcmp(e->s.origin,input->origin,12)||memcmp(e->s.angles,input->angles,12))goto done;
 }else if(!GscVehicleCreateEntity(&mainRef))goto done;
 /* Keep a cancellation receipt even if the caller expired in G_Spawn. The
  * receipt is for the captured allocation only, never a new map's slot. */
 if(mainRef.epoch!=lease.epoch||!G_Cod1EntitySameAllocation(&mainRef))goto done;
 memset(r,0,sizeof(*r));r->present=1;r->owner=mainRef;r->serial=++gscVehicleSerial;r->program=lease.request.program;lease.row=r;lease.serial=r->serial;lease.owner=mainRef;
 memset(gscVehicleParts+(r-gscVehicles),0,sizeof(gscVehicleParts[0]));
 memset(out,0,sizeof(*out));out->operation=r->serial;out->program=r->program;out->entity=mainRef;
 if(!GscVehicleCurrent(&lease))goto done;e=g_entities+mainRef.slot;
 strcpy(r->model,lease.request.model);strcpy(r->targetname,lease.request.targetname);
 if(!placed)e->classname=G_NewString("script_vehicle");
 if(!e->targetname)e->targetname=G_NewString(r->targetname);
 if(!GscVehicleCurrent(&lease))goto done;
 modelIndex=G_Cod1ScriptModelResolve(r->model,&modelPath);
 if(!GscVehicleCurrent(&lease)||modelIndex<=0||!modelPath)goto done;
 r->modelIndex=modelIndex;e->model=(char*)modelPath;e->s.modelindex=modelIndex;
 e->s.eType=ET_GENERAL;e->s.density=COD1_VEHICLE_NET_MARKER;VectorSet(e->s.angles2,1,1,1);
 /* Local body angles travel independently of trajectory and model scale.
  * Stamp the vehicle allocation to prevent blending across slot reuse. */
 VectorClear(e->s.origin2);VectorClear(e->s.cod1TurretAngles);
 e->s.effect1Time=(int)(mainRef.epoch>>32);
 e->s.effect2Time=(int)mainRef.generation;e->s.effect3Time=(int)mainRef.epoch;
 /* Stage topology before publishing the ordinary native hull. No frame or
  * script may observe this hidden, nonsolid intermediate allocation. */
 e->r.contents=0;e->r.svFlags|=SVF_NOCLIENT;e->clipmask=0x810211;e->takedamage=qtrue;
 G_SetOrigin(e,lease.request.origin);G_SetAngle(e,lease.request.angles);e->s.pos.trType=e->s.apos.trType=TR_INTERPOLATE;
 memset(&build,0,sizeof(build));memset(&topology,0,sizeof(topology));build.version=COD1_DOBJ_VERSION;build.bytes=sizeof(build);build.key=GscVehicleKey(r);build.modelCount=1;strcpy(build.models[0].model,r->model);
 i=trap_Cod1DObjBuild(&build,&topology);
 if(!GscVehicleCurrent(&lease)){
  if(i==COD1_DOBJ_OK){cod1DObjFree_t old;memset(&old,0,sizeof(old));old.version=COD1_DOBJ_VERSION;old.bytes=sizeof(old);old.key=build.key;(void)trap_Cod1DObjFree(&old);}goto done;
 }
 if(i==COD1_DOBJ_OK)r->dobj=1;
 if(i!=COD1_DOBJ_OK||!topology.topologySerial||topology.modelCount!=1||!topology.boneCount||topology.boneCount>=128)goto done;
 r->topology=topology;r->hull=topology.firstModelBounds;r->primaryBones=topology.boneCount;
 VectorCopy(topology.firstModelBounds.mins,e->r.mins);VectorCopy(topology.firstModelBounds.maxs,e->r.maxs);
 r->spawnFlags=e->spawnflags;
 e->r.contents=GscVehicleContents(r->spawnFlags);e->r.svFlags&=~SVF_NOCLIENT;
 trap_LinkEntity(e);if(!GscVehicleCurrent(&lease)||!e->r.linked||!GscVehicleBody(r))goto done;
 for(i=0;i<2;i++)if(d->soundIndexes[i*2]||d->soundIndexes[i*2+1]){
  gentity_t*child;GscEntityRef childRef;if(!GscVehicleCreateEntity(&childRef))goto done;
  if(childRef.epoch!=lease.epoch)goto done;
  if(!r->present||r->serial!=lease.serial||!GscVehicleRef(&r->owner,&lease.owner)){
   if(G_Cod1EntitySameAllocation(&childRef))G_FreeEntity(g_entities+childRef.slot);goto done;
  }
  r->children[i]=childRef;if(!GscVehicleCurrent(&lease))goto done;
  child=g_entities+r->children[i].slot;child->classname=G_NewString("sound_blend");child->s.eType=ET_GENERAL;child->r.svFlags|=SVF_NOCLIENT;
  child->r.contents=0;children[i]=(int)r->children[i].slot;
 }
 if(!C1V14_RecordInit(mainRef.slot,(unsigned)index,lease.request.origin,lease.request.angles,children,&r->record)||!GscVehicleCurrent(&lease)||
    !GscVehiclePrepared(r)||!GscVehicleBindTags(&lease))goto done;
 if(!placed&&(!GscVehicleRegisterWeapon(r,&lease.request,error,cap)||
              !GscVehicleCurrent(&lease)||!GscVehiclePrepared(r)))goto done;
 ok=1;
done:
 gscVehicleBusy=0;if(!ok)GscTestError(error,cap,"vehicle constructor resource/allocation/world boundary refused");return ok;
}
static int GscVehicleFinish(void*u,const GscVehicleSpawnTicket*input,int commit,char*error,size_t cap,int(*current)(void*),void*context){GscVehicleRow*r;(void)u;(void)error;(void)cap;
 if(!input||(commit!=0&&commit!=1)||!input->operation||gscVehicleBusy||GscVehiclePrivate(input,sizeof(*input))||GscVehiclePrivate(error,cap)||C1V14_Overlap(input,sizeof(*input),error,cap))return 0;r=GscVehicleFind(&input->entity);
 if(!r)return !commit;if(r->serial!=input->operation||r->program!=input->program)return 0;
 if(!commit)return GscVehicleDestroy(r,1);
 if(!current||!current(context)||!GscVehiclePrepared(r)||r->committed||level.time>INT_MAX-50)return 0;
 r->committed=1;
 if(!G_Cod1NodeGraphVehicleBirth(gscTestSession,gscTestId,&r->owner)){
  r->committed=0;GscTestError(error,cap,"vehicle path owner birth refused");return 0;
 }
 r->firstThink=1;r->nextThink=level.time+50;return 1;
}
static int GscVehiclePrepare(void*u,const GscVehicleSpawnRequest*input,GscVehicleSpawnTicket*out,
 char*error,size_t cap,int(*current)(void*),void*context){
 (void)u;return GscVehicleConstruct(NULL,input,out,error,cap,current,context);
}
int G_Cod1VehicleStageMap(gentity_t *e) {
    GscPlacedVehicle v={0};
    GscVehicleSpawnRequest *r=&v.request;
    char *type=NULL;
    if (!gscVehicleFramesSelected || !gscOrdinaryBspSelected) return -1;
    if (!level.spawning || level.restarted || !gscTestSession || !gscTestId ||
        gscVehicleBusy || gscPlacedVehicleCount>=C1V14_CAPACITY ||
        !G_Cod1EntityCapture(e,&v.owner) || e->r.linked || e->r.bmodel ||
        !e->classname || strcmp(e->classname,"script_vehicle") ||
        !e->model || !e->model[0] || strlen(e->model)>=sizeof(r->model) ||
        (e->targetname && strlen(e->targetname)>=sizeof(r->targetname)) ||
        !G_SpawnString("vehicletype","",&type) || !type || !*type ||
        strlen(type)>=sizeof(r->definition)) return 0;
    v.session=gscTestId;
    r->program=gsc_session_prepared_program_identity(gscTestSession,v.session);
    if (!r->program) return 0;
    strcpy(r->definition,type);
    strcpy(r->model,e->model);
    if (e->targetname) strcpy(r->targetname,e->targetname);
    VectorCopy(e->s.origin,r->origin);
    VectorCopy(e->s.angles,r->angles);
    gscPlacedVehicles[gscPlacedVehicleCount++]=v;
    return 1;
}
static int GscPlacedVehicleCurrent(void *context) {
    const GscPlacedVehicle *v=context;
    return gscVehicleFramesSelected && gscOrdinaryBspSelected &&
        !gscTestStopRequested && !level.spawning && !level.restarted &&
        gscTestSession && v->session==gscTestId && gscTestId &&
        v->request.program==gsc_session_prepared_program_identity(gscTestSession,gscTestId) &&
        v->owner.epoch==gscVehicleBankEpoch && G_Cod1EntitySameAllocation(&v->owner);
}
static int GscPlacedVehiclesStart(void) {
    unsigned i;
    for (i=0;i<gscPlacedVehicleCount;i++) {
        GscPlacedVehicle v=gscPlacedVehicles[i];
        GscVehicleSpawnTicket ticket={0};
        char error[192]={0};
        v.request.now_ms=level.time;
        if (!GscPlacedVehicleCurrent(&v) ||
            !GscVehicleConstruct(&v.owner,&v.request,&ticket,error,sizeof(error),GscPlacedVehicleCurrent,&v) ||
            !GscVehicleFinish(NULL,&ticket,1,error,sizeof(error),GscPlacedVehicleCurrent,&v)) {
            G_Printf("[vehicle] BSP owner=%u type=%s model=%s construction refused %s\n",
                     v.owner.slot,v.request.definition,v.request.model,error);
            if (ticket.operation && !GscVehicleFinish(NULL,&ticket,0,error,sizeof(error),NULL,NULL))
                G_Printf("[vehicle] BSP rollback refused owner=%u\n",v.owner.slot);
            return 0;
        }
        if (g_debugMove.integer>1)
            G_Printf("[vehicle] BSP owner=%u type=%s name=%s model=%s\n",
                     v.owner.slot,v.request.definition,v.request.targetname,v.request.model);
    }
    if(gscOrdinaryBspSelected)
        G_Printf("[Campaign] BSP vehicles ready=%u, trigger_multiple contacts enabled\n",
                 (unsigned)gscPlacedVehicleCount);
    gscPlacedVehicleCount=0;
    return 1;
}
static const GscVehicleSpawnHost gscVehicleHost={NULL,GscVehiclePrepare,GscVehicleFinish};
#include "g_cod1_vehicle_methods.inc"
#include "g_cod1_vehicle_driver.inc"
#include "g_cod1_vehicle_seat.inc"
#include "g_cod1_vehicle_frame.inc"
#include "g_cod1_vehicle_delete.inc"
#include "../bg_cod1_vehicle_compass14.h"
/* The 3F0B0 cache key is the physical pool index, not the entity slot.
 * Collect after all movement, damage and script turns, including ticks on
 * which the hull did not move. Only write a stamp to its own allocation. */
void G_Cod1VehicleCompassFrame(void){
    uint64_t epoch=G_Cod1EntityMapEpoch();
    int draw=gscVehicleFramesSelected&&!gscVehicleBusy&&gscVehicleBankEpoch==epoch&&
        !level.spawning&&!level.restarted&&G_Cod1CompassEnabled(epoch);
    int i;
    for(i=0;i<C1VCM14_COUNT;i++){
        GscVehicleRow *r=gscVehicles+i;
        gentity_t *e;
        unsigned d;
        if(!r->present||!r->committed||r->owner.epoch!=epoch||
           !G_Cod1EntitySameAllocation(&r->owner))continue;
        e=g_entities+r->owner.slot;
        if(e->s.density!=COD1_VEHICLE_NET_MARKER||e->s.eType!=ET_GENERAL)continue;
        e->s.otherEntityNum2=0;
        d=(unsigned)r->record.definition;
        if(draw&&!r->freeing&&!r->deleteAttempted&&r->record.onCompass&&
           r->record.entity==(int)r->owner.slot&&e->health>0&&!r->driver.epoch&&
           e->r.ownerNum==ENTITYNUM_NONE&&d<gscVehicleBank.count&&d<C1V14_DEFINITIONS&&
           gscVehicleBank.definitions[d].type==1&&GscVehiclePrepared(r))
            e->s.otherEntityNum2=C1VCM14_FLAG+i;
    }
}

/* A scripted hull starts damageable with both health fields zero.
 * It remains an event owner during path following, including the wait
 * for the shell that sinks a barge. A destroyed or retired hull and a
 * later allocation of its slot must never receive this callback. */
static int GscVehicleSoundCurrent(const GscEntityRef*ref){
 GscVehicleRow*r=GscVehicleFind(ref);
 return r&&r->serial&&r->program&&!gscVehicleCancelled&&!r->deleteAttempted&&
    ref->epoch==gscVehicleBankEpoch&&GscVehicleCommitted(r,ref,r->serial)&&
    !r->maxHealth&&GscVehiclePreparedAtHealth(r,0);
}
