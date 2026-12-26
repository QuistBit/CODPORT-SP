#include "../bg_cod1_vehicle_frame14.h"
/* 11E10 selects the vehicle channel (8), contacts the actual inline brush,
 * then notifies the brush and toucher, in that order. The multiple's
 * 43A40 handler queues "trigger" even while 43980 has a wait pending. */
extern int G_Cod1PathTriggerMultipleCurrent(const GscEntityRef *);
extern int G_Cod1PathTriggerRole(const GscEntityRef *);
extern void multi_wait(gentity_t *);
static int GscMapTriggerSelected(void);
static int GscMapTriggerOffer(const GscEntityRef *,const GscEntityRef *,int);

/* 43890 publishes native 405C0008 for a damage brush regardless of
 * damage filters. The port's trigger-only physical mask lacks bit 8.
 * Only the completed, current BSP owner can supply that missing channel. */
static int GscVehicleBrushRole(const GscEntityRef *brush){
    const gentity_t *e;
    if(!brush||brush->slot>=MAX_GENTITIES)return 0;
    e=g_entities+brush->slot;
    if(!e->classname||!e->inuse)return 0;
    if(!strcmp(e->classname,"trigger_hurt"))
    return G_Cod1PathTriggerRole(brush)==16?16:0;
 if(!strcmp(e->classname,"trigger_damage"))
        return G_Cod1PathTriggerRole(brush)==5?5:0;
    return (!strcmp(e->classname,"trigger_multiple")||!strcmp(e->classname,"trigger_once"))&&
           (e->r.contents&8)&&
           (e->spawnflags&16)&&G_Cod1PathTriggerMultipleCurrent(brush)?2:0;
}
static int GscVehicleBrushCurrent(GscVehicleMethodLease *l,const GscEntityRef *brush,
                                  const gentity_t *before,int role) {
    return GscVehicleMethodCurrent(l)&&GscVehicleBrushRole(brush)==role&&
           !memcmp(g_entities+brush->slot,before,sizeof(*before));
}

/* 43A40 issues an activation on every actual contact. 43980 only
 * schedules a wait when there is no timer already pending. Recheck
 * both allocations after the queue callback and the optional RNG draw. */
static int GscMultipleCurrent(const GscEntityRef*trigger,const GscEntityRef*source,
                              const gentity_t*before,int(*current)(void*),void*ctx){
    GscEntityRef live;
    return source->slot<(unsigned)level.num_entities&&source->slot<MAX_GENTITIES&&
        current(ctx)==1&&G_Cod1PathTriggerMultipleCurrent(trigger)&&
        !memcmp(before,g_entities+trigger->slot,sizeof(*before))&&
        G_Cod1EntityCapture(g_entities+source->slot,&live)&&!memcmp(source,&live,sizeof(live));
}
enum { C1_MULTI_FRAME, C1_MULTI_SCRIPT, C1_MULTI_INACTIVE };
#include "g_cod1_hurt_trigger.inc"
static int GscMultipleActivate(const GscEntityRef*brush,const GscEntityRef*actor,
                               const gentity_t*before,int(*current)(void*),void*ctx,int producer){
    GscEntityRef trigger=*brush,source=*actor;
    gentity_t*e;
    int linked;
    int64_t due=(int64_t)level.time+100;
    if(trigger.slot>=MAX_GENTITIES||trigger.slot>=(unsigned)level.num_entities)return 0;
    e=g_entities+trigger.slot;
    linked=G_Cod1TriggerLinkEnabled(&trigger);
    if(trigger.slot==source.slot||!GscMapTriggerSelected()||!gscTestSession||!gscTestId||
       (e->think&&e->think!=multi_wait)||(e->nextthink&&e->think!=multi_wait)||
       (!linked&&e->wait>0&&!e->nextthink&&!G_Cod1RngOwnerReady())||
       !GscMultipleCurrent(brush,actor,before,current,ctx)||
       (producer!=C1_MULTI_INACTIVE&&!GscMapTriggerOffer(&trigger,&source,producer==C1_MULTI_SCRIPT))||
       memcmp(&trigger,brush,sizeof(trigger))||memcmp(&source,actor,sizeof(source))||
       !GscMultipleCurrent(brush,actor,before,current,ctx)||
       linked!=G_Cod1TriggerLinkEnabled(&trigger))return 0;
    /* 43987 leaves the activation and activator intact, but think 25
     * suppresses both the one-shot free and the random wait. */
    if(!linked&&!e->nextthink){
        if(e->wait>0){
            uint32_t draw;
            double delay;
            if(!G_Cod1RngDraw15(&draw)||!GscMultipleCurrent(brush,actor,before,current,ctx))return 0;
            delay=(e->wait+(((double)draw/16384.0)-1.0)*e->random)*1000.0;
            if(!(delay>=INT_MIN&&delay<=INT_MAX))return 0;
            due=(int64_t)level.time+(int)delay;
        }
        if(due<INT_MIN||due>INT_MAX)return 0;
        e->nextthink=(int)due;
        e->think=e->wait>0?multi_wait:G_FreeEntity;
        if(e->wait<=0)e->touch=NULL;
    }
    e->activator=g_entities+source.slot;
    return 1;
}
static int GscVehicleTouchOwner(void*ctx){
    return GscVehicleMethodCurrent((GscVehicleMethodLease*)ctx);
}

static int GscVehicleTouchBrush(GscVehicleMethodLease *l,const GscEntityRef *brush,
                                 const gentity_t *before,int role) {
    GscEntityRef trigger=*brush,vehicle=l->q.owner;
    gentity_t *e=g_entities+trigger.slot;
    GscEventValue payload={0};
    char error[GSC_SESSION_ERROR_CAP]={0};
    int side,wake[2]={-1,-1};
    if(!GscVehicleBrushCurrent(l,brush,before,role) || trigger.slot==vehicle.slot ||
       !GscMapTriggerSelected() || !gscTestSession || !gscTestId)return 0;
    if(role==2&&(
       (e->think && e->think!=multi_wait) || (e->nextthink && e->think!=multi_wait) ||
       (!G_Cod1TriggerLinkEnabled(brush) && e->wait>0 && !e->nextthink && !G_Cod1RngOwnerReady())))return 0;
    payload.kind=GSC_EVENT_ENTITY;
    for(side=0;side<2;side++) {
        const GscEntityRef *receiver=side?&vehicle:&trigger;
        payload.entity=side?trigger:vehicle;
        if(!gsc_session_notify_entity_with_payload(gscTestSession,gscTestId,receiver,
             "touch",&payload,1,wake+side,error,sizeof(error)) || wake[side]<0 ||
           !GscVehicleBrushCurrent(l,brush,before,role) ||
           !GscVehicleRef(&vehicle,&l->q.owner) || !GscVehicleRef(&trigger,brush) ||
           payload.kind!=GSC_EVENT_ENTITY || !GscVehicleRef(&payload.entity,side?brush:&l->q.owner)){
            G_Printf("[vehicle] touch refused owner=%u trigger=%u side=%d %s\n",
                     l->q.owner.slot,brush->slot,side,error);
            return 0;
        }
    }
    /* 3AA88 sets vehicle touch handler 4. 11F60 admits the pair
     * even if the brush has no touch handler. 1201A then skips 43A40
     * for a damage brush. A collision is not a segment hit. */
    if(role==5)return 1;
 if(role==16){
    int hit,stamp;
    if(!GscHurtBegin(brush,&vehicle,before,GscVehicleTouchOwner,l,C1_MULTI_FRAME,
            0,g_entities[vehicle.slot].takedamage,&hit))return 0;
    if(!hit)return 1;
    stamp=e->timestamp;
    /* GAME 3eeb0 admits bullet, grenade, projectile and script damage.
     * MOD 23 is filtered for a vehicle, after the trigger and sound. */
    return GscHurtSound(brush,&vehicle,GscVehicleTouchOwner,l)&&
        GscHurtEnd(brush,stamp)&&GscVehicleMethodCurrent(l);
 }
    if(!GscMultipleActivate(brush,&l->q.owner,before,GscVehicleTouchOwner,l,C1_MULTI_FRAME)||
       !GscVehicleRef(&vehicle,&l->q.owner)||!GscVehicleRef(&trigger,brush))return 0;
    if(g_debugMove.integer>1)
        G_Printf("[vehicle touch] owner=%u trigger=%u tick=%d touch=%d/%d due=%d\n",
                 vehicle.slot,trigger.slot,level.time,wake[0],wake[1],e->nextthink);
    return GscVehicleMethodCurrent(l) && G_Cod1PathTriggerMultipleCurrent(brush);
}

static int GscVehicleTouches(GscVehicleMethodLease*l){
 vec3_t queryMin,queryMax,mins,maxs;float expectedBounds[12];static const float half[3]={40,40,52};
 uint32_t seen[(MAX_GENTITIES+31)/32]={0};
 int entities[MAX_GENTITIES],count,i,j;GscEntityRef ref;gentity_t before;const gentity_t*e;
 if(!GscVehicleMethodCurrent(l))return 0;
 for(i=MAX_CLIENTS;i<level.num_entities;i++){
  e=g_entities+i;
  if(!e->inuse||!e->classname||strncmp(e->classname,"trigger_",8))continue;
  if(!(e->spawnflags&16)&&strcmp(e->classname,"trigger_damage")&&
       strcmp(e->classname,"trigger_hurt"))continue;
  if(!G_Cod1EntityCapture(e,&ref)||!GscVehicleBrushRole(&ref))return 0;
 }
 for(i=0;i<3;i++){
  queryMin[i]=l->row->record.origin[i]-half[i];queryMax[i]=l->row->record.origin[i]+half[i];
  mins[i]=l->row->record.origin[i]+l->row->topology.firstModelBounds.mins[i];maxs[i]=l->row->record.origin[i]+l->row->topology.firstModelBounds.maxs[i];
 }
 memcpy(expectedBounds,queryMin,12);memcpy(expectedBounds+3,queryMax,12);memcpy(expectedBounds+6,mins,12);memcpy(expectedBounds+9,maxs,12);
 count=trap_EntitiesInBox(queryMin,queryMax,entities,MAX_GENTITIES);
 if(!GscVehicleMethodCurrent(l)||memcmp(expectedBounds,queryMin,12)||memcmp(expectedBounds+3,queryMax,12)||count<0||count>=MAX_GENTITIES)return 0;
 for(i=0;i<count;i++){
  unsigned slot=(unsigned)entities[i];
  if(slot>=MAX_GENTITIES||slot>=(unsigned)level.num_entities||
     (seen[slot/32]&(1u<<(slot%32))))return 0;
  seen[slot/32]|=1u<<(slot%32);
 }
 for(i=0;i<count;i++){
  int role;
  e=g_entities+entities[i];if(!e->inuse)continue;
  if(!(e->r.contents&8)&&(!e->classname||strcmp(e->classname,"trigger_damage")))continue;
  if(!G_Cod1EntityCapture(e,&ref)||!(role=GscVehicleBrushRole(&ref)))return 0;
  if(role==2&&!e->touch&&e->wait<=0&&e->think==G_FreeEntity&&e->nextthink>0)continue;
  before=*e;j=trap_EntityContact(mins,maxs,e);
  if((j!=0&&j!=1)||memcmp(expectedBounds+6,mins,12)||memcmp(expectedBounds+9,maxs,12)||
     !GscVehicleBrushCurrent(l,&ref,&before,role))return 0;
  if(j&&!GscVehicleTouchBrush(l,&ref,&before,role))return 0;
 }
 return 1;
}
#include "../../qcommon/cod1_native_start_origin.h"
static int GscVehicleTagPoint(GscVehicleMethodLease*l,unsigned tag,float point[3]){
 const GscVehicleRow*r=&l->expected;
 cod1ScriptTagResult_t result={0};
 return tag<C1VT14_COUNT&&GscVehicleMethodCurrent(l)&&r->record.tags[tag]>=0&&
        GscVehicleDObjTag(r,gscVehicleTagName[tag],r->record.tags[tag],&result)==1&&
        GscVehicleMethodCurrent(l)&&
        C1NSO_Transform(r->record.origin,r->record.angles,result.matrix[3],point);
}
/* 3F590..3F66D takes the world heights of the six optional wheel tags,
 * then the current distance between the first flash and barrel. A mesh
 * does not need a named first root. The following ground step owns wheel
 * contact heights on a four- or six-wheel chassis. */
static int GscVehicleFirstPose(GscVehicleMethodLease*l,C1V14Record*next){
 float flash[3],barrel[3],point[3];
 unsigned i;
 if(!GscVehicleWheelTags(l))return 0;
 for(i=0;i<6;i++)if(next->tags[C1VT14_WHEEL+i]>=0){
  if(!GscVehicleTagPoint(l,C1VT14_WHEEL+i,point))return 0;
  next->wheelB[i]=point[2];
 }
 if(next->tags[C1VT14_FLASH]>=0){
  if(!GscVehicleTagPoint(l,C1VT14_FLASH,flash))return 0;
  if(next->tags[C1VT14_BARREL]>=0){
   float x,y,z;
   if(!GscVehicleTagPoint(l,C1VT14_BARREL,barrel))return 0;
   x=(float)((double)flash[0]-barrel[0]);y=(float)((double)flash[1]-barrel[1]);
   z=(float)((double)flash[2]-barrel[2]);
   next->barrelLength=(float)sqrt((double)z*z+(double)y*y+(double)x*x);
   if(!isfinite(next->barrelLength))return 0;
  }
 }
 return 1;
}
/* CGAME 15B27..15C24 reads the two local angles on tag_body.
 * Do not turn the collision hull, the path or its mounted children. */
static int GscVehicleJoltFrame(GscVehicleMethodLease*l){
 GscVehicleRow*r=l->row;
 if(r->firstThink||r->record.jolt.gain<=0)return 1;
 if(!GscVehicleMethodCurrent(l)||!C1VF14_BodyStep(&r->record.jolt,r->bodyAngles))return 0;
 memcpy(g_entities[r->owner.slot].s.origin2,r->bodyAngles,12);
 l->expected=*r;
 return GscVehicleMethodCurrent(l);
}
#include "../bg_cod1_vehicle_aim14.h"
typedef int (*GscVehicleNotify)(void*,const GscEntityRef*,const char*);
static int GscVehicleFrameNote(GscVehicleMethodLease*l,GscVehicleNotify notify,void*context,const char*name){
 GscEntityRef owner=l->expected.owner;
 return GscVehicleMethodCurrent(l)&&notify(context,&owner,name)&&
        GscVehicleRef(&owner,&l->expected.owner)&&GscVehicleMethodCurrent(l);
}
#include "g_cod1_vehicle_driver_weapon.inc"
static int GscVehicleAimCurrent(GscVehicleDriveLease*drive,const float origin[3]){
 GscVehicleMethodLease*l=drive->frame;
 const GscEntityRef *target=&l->expected.target;
 return GscVehicleDriveCurrent(drive)&&(!target->epoch||
        (target->slot<MAX_GENTITIES&&G_Cod1EntitySameAllocation(target)&&
         !memcmp(g_entities[target->slot].r.currentOrigin,origin,12)));
}
/* 3CC70 is after hull publication and trigger contacts, before 3D140.
 * The current barrel matrix is also the start of the later sight query.
 * Do not sample it again after changing the local turret angles. */
static int GscVehicleAimFrame(GscVehicleDriveLease*drive,GscVehicleNotify notify,void*context){
 GscVehicleMethodLease*l=drive->frame;
 GscVehicleRow*r=l->row;
 C1V14Record*v=&r->record;
 C1VA14Input q={0};C1VA14Result result;
 float origin[3]={0};
 unsigned i;
 if(r->firstThink)return 1;
 if(!v->targetActive||l->health<=0){
  if(v->turretTurning){
   v->turretTurning=C1VA14_Decay(v->turretTurning);
   l->expected=*r;
  }
  return 1;
 }
 if(v->tags[C1VT14_BARREL]<0)return 1;
 if(!GscVehicleDriveCurrent(drive))return 0;
 if(r->driver.epoch){
  if(r->target.epoch||r->mode!=2)return 0;
  q.occupied=1;q.follow=r->driverFollow;q.viewYaw=drive->sample.angles[1];
 }
 if(r->target.epoch){
  if(r->target.slot>=MAX_GENTITIES||!G_Cod1EntitySameAllocation(&r->target))return 0;
  memcpy(origin,g_entities[r->target.slot].r.currentOrigin,12);
  for(i=0;i<3;i++)q.target[i]=(float)((double)origin[i]+v->values190[3+i]);
 }else memcpy(q.target,v->values190,12);
 if(!GscVehicleTagPoint(l,C1VT14_BARREL,q.barrel)||!GscVehicleAimCurrent(drive,origin))return 0;
 memcpy(q.hull,v->angles,12);
 q.pitch=r->gunAngles[0];q.yaw=r->gunAngles[1];q.turning=v->turretTurning;
 if(!C1VA14_Aim(gscVehicleBank.definitions+v->definition,&q,&result))return 0;
 r->gunAngles[0]=result.pitch;r->gunAngles[1]=result.yaw;
 v->turretTurning=result.turning;
 memcpy(g_entities[r->owner.slot].s.cod1TurretAngles,r->gunAngles,12);
 l->expected=*r;
 if(!result.onTarget)return 1;
 if(!GscVehicleFrameNote(l,notify,context,"turret_on_target")||!GscVehicleAimCurrent(drive,origin))return 0;
 if(r->target.epoch){
  cod1SpatialTraceQuery_t trace={0},sent;
  int hit=-2,status;
  trace.version=COD1_SPATIAL_VERSION;trace.bytes=sizeof(trace);
  memcpy(trace.start,q.barrel,12);memcpy(trace.end,q.target,12);
  trace.passEntity[0]=(int)r->owner.slot;trace.passEntity[1]=(int)r->target.slot;
  trace.contentsMask=COD1_SPATIAL_SIGHT_MASK;
  sent=trace;
  status=trap_Cod1SpatialPointSight(&sent,v->turretSight,&hit);
  if(status!=COD1_SPATIAL_OK||hit< -1||memcmp(&trace,&sent,sizeof(sent))||
     !GscVehicleAimCurrent(drive,origin))return 0;
  v->turretSight=hit;l->expected=*r;
  if(!hit&&(!GscVehicleFrameNote(l,notify,context,"turret_on_vistarget")||
            !GscVehicleAimCurrent(drive,origin)))return 0;
 }
 return 1;
}
static int GscVehicleFrameOne(GscVehicleRow*r,int now,int(*current)(void*),void*context,
 int(*notify)(void*,const GscEntityRef*,const char*),void*notifyContext){
 GscVehicleDriveLease drive={0};
 GscVehicleMethodRequest request;GscVehicleMethodLease l;C1V14Record next;C1VC14Result result;unsigned i;int ok=0;
 static const char*events[]={"","reached_wait_node","reached_end_node","reached_wait_speed"};
 if(!r->present)return 1;if(!r->committed||r->freeing||r->broken||r->nextThink<=0||now<0||level.time!=now||now>INT_MAX-50||gscVehicleBusy)return 0;
 if(now<r->nextThink)return GscVehiclePrepared(r);
 if(!r->firstThink&&r->driver.epoch&&!GscVehicleEject(r,0,current,context))return 0;
 memset(&l,0,sizeof(l));memset(&request,0,sizeof(request));request.owner=r->owner;request.program=r->program;
 l.input=&request;l.q=request;l.row=r;l.expected=*r;l.time=now;l.epoch=r->owner.epoch;l.current=current;l.context=context;l.graph=r->pathLease;l.health=GscVehicleHealth(r);
 gscVehicleBusy=1;gscVehicleCancelled=0;
 if(!GscVehicleMethodCurrent(&l)||(unsigned)r->record.definition>=gscVehicleBank.count||
    (unsigned)r->record.definition>=C1V14_DEFINITIONS)goto done;
 if(!C1VF14_Frame(gscVehicleGraph,l.graph.count,gscVehicleBank.definitions+r->record.definition,&r->record,r->mode,r->firstThink,r->currentSpeed,&next,&result))goto done;
 if(r->firstThink&&!GscVehicleFirstPose(&l,&next))goto done;
 if(!r->firstThink&&r->mode==2&&!GscVehicleDriveFrame(&l,&next,&result))goto done;
 if(!GscVehicleGround(&l,&next,r->firstThink)||!GscVehicleMethodPublish(&l,&next)||!GscVehicleTouches(&l))goto done;
 for(i=0;i<result.count;i++)
  if(result.events[i]<1||result.events[i]>3||
     !GscVehicleFrameNote(&l,notify,notifyContext,events[result.events[i]]))goto done;
 drive.frame=&l;
 if(!r->firstThink&&r->mode==2&&!GscVehicleDriverWeapon(&drive,notify,notifyContext))goto done;
 if(!GscVehicleAimFrame(&drive,notify,notifyContext)||!GscVehicleJoltFrame(&l))goto done;
 if(!r->firstThink)for(i=0;i<2;i++)if(r->children[i].epoch){
  gentity_t*child=g_entities+r->children[i].slot;r->childLinked[i]=1;l.expected=*r;
  trap_LinkEntity(child);if(!GscVehicleMethodCurrent(&l))goto done;
 }
 r->firstThink=0;r->nextThink=now+50;r->currentSpeed=result.speed;l.expected=*r;
 ok=GscVehicleMethodCurrent(&l);
done:if(!ok&&GscVehicleSameRow(r,&l.expected)){
 G_Printf("[vehicle] frame refused owner=%u tick=%d first=%d mode=%u node=%d\n",
          r->owner.slot,now,r->firstThink,r->mode,r->record.nodeIndex);
 r->broken=1;
}gscVehicleBusy=0;return ok;
}
static int GscVehicleFrames(int now,int(*current)(void*),void*context,int(*notify)(void*,const GscEntityRef*,const char*),void*notifyContext){
 unsigned i;if(!current||!notify)return 0;
 for(i=0;i<32;i++)if(gscVehicles[i].present&&(!GscVehiclePrepared(gscVehicles+i)||gscVehicles[i].mode>2||
    (gscVehicles[i].driver.epoch&&gscVehicles[i].mode!=2)))return 0;
 for(i=0;i<32;i++)if(!GscVehicleFrameOne(gscVehicles+i,now,current,context,notify,notifyContext))return 0;
 return 1;
}
