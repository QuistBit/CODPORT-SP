/* Sole owner g_spawn.c via mapspawn. No saved/network struct changes. */
#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
#include "g_cod1_entity_host.h"
#include "g_cod1_path_entity_host.h"
#include "g_cod1_actor.h"
#include "g_cod1_spawner.h"
#include "../qcommon/cod1_exact_bytes_r242.h"
#include <stddef.h>
typedef struct {
 GscEntityRef entity;uint32_t flags,nativeContents;int present,birth,kind,projected,zeroAngles,modelThread;uint64_t spawnerIntake;
 entityShared_t shape;int model,type,spawnflags,takedamage;
 GscEntityRef doorPeer;int doorStage,doorDue;
 int once,implicitModel;
 int hurtDamage,hurtSound;float hurtLife;
 float multipleWait,multipleRandom;
 entityState_t modelState;unsigned modelEpoch;int modelPortFlags;char modelName[MAX_QPATH];
 void (*touch)(gentity_t*,gentity_t*,trace_t*);
 void (*use)(gentity_t*,gentity_t*,gentity_t*);
} C1PathEntityRecord;
static C1PathEntityRecord cod1PathEntities[MAX_GENTITIES];
static int Cod1PathProjectionActive(const GscEntityRef*,uint32_t);
static void Cod1PathNodeWorldReset(void);
static void Cod1LateDisconnectReset(void);
static void Cod1PathEntitiesReset(void){Cod1PathNodeWorldReset();Cod1LateDisconnectReset();memset(cod1PathEntities,0,sizeof(cod1PathEntities));}
/* Native map init1E2B6 clears the entity pool; free464CF clears each recycled
 * record. Ordinary G_Spawn45FA0 slots therefore enter field parsing with
 * flags134=0. The original field table8A200 does not write flags134.
 * Capture that provenance ONLY at our actual BSP allocation call, before
 * parsing. A classname query, runtime spawn or bare constructor is no proof.
 * birth: 1=allocation,2=typed dispatch,3=completed,4=invalid. */
static void Cod1PathEntityMapBirth(gentity_t*ent){
 GscEntityRef ref;C1PathEntityRecord*r;
 if(!g_cod1MapEntities||!level.spawning||!G_Cod1EntityCapture(ent,&ref)||
    ent->client||ent->r.linked||!ent->classname||strcmp(ent->classname,"noclass"))return;
 r=&cod1PathEntities[ref.slot];
 if((r->birth||r->present)&&r->entity.epoch==ref.epoch&&r->entity.generation==ref.generation){
  r->present=0;r->birth=4;return;
 }
 memset(r,0,sizeof(*r));r->entity=ref;r->birth=1;
}
static void Cod1PathEntityDispatch(gentity_t*ent){
 GscEntityRef ref;C1PathEntityRecord*r;
 if(!G_Cod1EntityCapture(ent,&ref))return;r=&cod1PathEntities[ref.slot];
 if(!r->birth||r->entity.epoch!=ref.epoch||r->entity.generation!=ref.generation)return;
 r->present=0;
 if(!g_cod1MapEntities||!level.spawning||r->birth!=1||!ent->classname){r->birth=4;return;}
 r->kind=!strcmp(ent->classname,"func_door_rotating")?12:
  !strcmp(ent->classname,"trigger_friendlychain")?14:
  !strcmp(ent->classname,"info_notnull")?15:
  !strcmp(ent->classname,"trigger_hurt")?16:
  !strcmp(ent->classname,"script_origin")?1:
  (!strcmp(ent->classname,"trigger_multiple")||!strcmp(ent->classname,"trigger_once"))?2:
  !strcmp(ent->classname,"trigger_use")?3:!strcmp(ent->classname,"trigger_lookat")?4:
  !strcmp(ent->classname,"trigger_damage")?5:!strcmp(ent->classname,"info_player_start")?6:!strcmp(ent->classname,"script_model")?7:
  (!strcmp(ent->classname,"item_health")||!strcmp(ent->classname,"item_health_small")||!strcmp(ent->classname,"item_health_large"))?8:
  /* A possible dynamic row. Completion requires an exact first table
   * match, a real inventory slot and a live registered model. */
  !strncmp(ent->classname,"weapon_",7)?9:(!Q_stricmp(ent->classname,"misc_mg42")||!Q_stricmp(ent->classname,"misc_turret"))?10:(!strncmp(ent->classname,"actor_",6)&&(ent->spawnflags&1))?11:0;
 /* InitTrigger/G_SetMovedir can erase the parsed angle. A later zero is
  * not proof of the admitted native zero-angle brush contract. */
 r->zeroAngles=ent->s.angles[0]==0&&ent->s.angles[1]==0&&ent->s.angles[2]==0;
 r->once=r->kind==2&&!strcmp(ent->classname,"trigger_once");
 r->implicitModel=r->kind==2&&!ent->model&&!ent->s.modelindex;
 if(r->kind==2||r->kind==14||r->kind==16||r->kind==12){
  r->spawnflags=ent->spawnflags;
  if(ent->model&&strlen(ent->model)<sizeof(r->modelName))memcpy(r->modelName,ent->model,strlen(ent->model)+1);
 }
 r->birth=r->kind?2:4;
}
static C1PathEntityRecord*Cod1PathEntityPending(gentity_t*ent,const GscEntityRef*ref,int kind){
 C1PathEntityRecord*r;
 if(!g_cod1MapEntities||!level.spawning||!G_Cod1EntitySameAllocation(ref)||
    ent!=&g_entities[ref->slot]||ent->client||!ent->r.linked)return NULL;
 r=&cod1PathEntities[ref->slot];
 if(r->birth!=2||r->kind!=kind||r->entity.epoch!=ref->epoch||
    r->entity.generation!=ref->generation||r->present)return NULL;
 return r;
}
static void Cod1PathEntityOriginBorn(gentity_t*ent,const GscEntityRef*ref){
 C1PathEntityRecord*r=Cod1PathEntityPending(ent,ref,1);
 if(!r||!ent->classname||strcmp(ent->classname,"script_origin")||ent->r.bmodel||
    ent->s.eType!=ET_GENERAL||ent->s.modelindex||ent->r.contents)return;
 /* Script origins have no model or tree. The typed constructor owns
  * the receiver for the entire allocation, including sound waits. */
 r->modelThread=G_Cod1PlacedModelThreadRole(ref)==2?2:-1;
 /* Native39640 OR8000 does not set either dynamic-path bit. */
 r->flags=0;r->present=1;r->birth=3;
}
/* These real typed constructors preserve allocation flags134 but their
 * native contents differ from the port's accepted interaction lane. Keep
 * physical contents unchanged until the scoped world transaction owns them.
 * No model/player/item/default-zero producer is admitted here. */
void G_Cod1PathTriggerProjectedBorn(gentity_t*ent,const GscEntityRef*ref,int kind){
 C1PathEntityRecord*r;int i;
 if(kind<3||kind>5)return;r=Cod1PathEntityPending(ent,ref,kind);
 if(!r||!r->zeroAngles||!ent->classname||strcmp(ent->classname,kind==3?"trigger_use":kind==4?"trigger_lookat":"trigger_damage")||
    !ent->r.bmodel||ent->s.modelindex<=0||ent->s.eType!=ET_INVISIBLE||
    ent->r.contents!=CONTENTS_TRIGGER||!(ent->r.svFlags&SVF_NOCLIENT)||ent->touch||
    (kind==3?!ent->use:!!ent->use)||
    /* GAME 44050 calls 43890 unconditionally. Damage class filters
     * are consumed later by 43DD0, not by the inline brush constructor. */
    (kind==5?(unsigned)ent->spawnflags>511u:ent->spawnflags!=0))return;
 for(i=0;i<3;i++)if(ent->r.currentAngles[i]!=0||!isfinite(ent->r.currentOrigin[i])||
    !isfinite(ent->r.mins[i])||!isfinite(ent->r.maxs[i])||ent->r.mins[i]>ent->r.maxs[i])return;
 r->flags=0;r->nativeContents=kind==3?0x00200000u:kind==4?0x20000000u:0x405c0008u;
 r->shape=ent->r;r->model=ent->s.modelindex;r->type=ent->s.eType;r->spawnflags=ent->spawnflags;
 r->takedamage=ent->takedamage;r->touch=ent->touch;r->use=ent->use;
 r->projected=1;r->present=1;r->birth=3;
}
static C1PathEntityRecord*Cod1PathProjectionRecord(const GscEntityRef*ref){
 C1PathEntityRecord*r;gentity_t*e;
 const size_t after=offsetof(entityShared_t,contents)+sizeof(e->r.contents);
 if(!G_Cod1EntitySameAllocation(ref))return NULL;r=&cod1PathEntities[ref->slot];e=&g_entities[ref->slot];
 if(!r->present||r->birth!=3||!r->projected||r->entity.epoch!=ref->epoch||
    r->entity.generation!=ref->generation||r->entity.slot!=ref->slot||e->client)return NULL;
 /* Only the collision contents may be projected. Compare the original
  * byte ranges on either side, retaining padding and all shared state. */
 if(!R242ExactATRBytesEqual(&e->r,&r->shape,offsetof(entityShared_t,contents))||
    memcmp((const unsigned char*)&e->r+after,(const unsigned char*)&r->shape+after,sizeof(e->r)-after)||
    e->s.modelindex!=r->model||e->s.eType!=r->type||
    e->spawnflags!=r->spawnflags||e->takedamage!=r->takedamage||e->touch!=r->touch||e->use!=r->use)return NULL;
 return r;
}
int G_Cod1TowerDamageBrushCurrent(const GscEntityRef *ref){
 C1PathEntityRecord *r=Cod1PathProjectionRecord(ref);
 const gentity_t *e;
 if(!r || r->kind!=5 || r->model!=2 || r->nativeContents!=0x405c0008u || r->shape.contents!=CONTENTS_TRIGGER)return 0;
 e=&g_entities[ref->slot];
 return e->r.linked && e->r.contents==r->shape.contents && e->s.modelindex==r->model &&
   e->classname && !strcmp(e->classname,"trigger_damage") && e->targetname && !strcmp(e->targetname,"moody_damage");
}
/* 43d00 retains the full 43890 mask. A use or a once contact may
 * disable touch without removing the volume from the spatial world. */
extern void hurt_touch(gentity_t *,gentity_t *,trace_t *);
extern void hurt_use(gentity_t *,gentity_t *,gentity_t *);
extern void hurt_think(gentity_t *);
static int Cod1HurtBound(const C1PathEntityRecord *r,const gentity_t *e){
    return r->zeroAngles&&!r->flags&&!r->projected&&e->inuse&&!e->client&&!e->item&&
        e->classname&&!strcmp(e->classname,"trigger_hurt")&&e->s.eType==ET_INVISIBLE&&
        e->r.linked&&e->r.bmodel&&(e->r.svFlags&SVF_NOCLIENT)&&
        r->model>0&&e->s.modelindex==r->model&&e->model&&!strcmp(e->model,r->modelName)&&
        r->nativeContents==0x405c0008u&&(unsigned)e->r.contents==r->nativeContents&&
        !memcmp(e->r.mins,r->shape.mins,12)&&!memcmp(e->r.maxs,r->shape.maxs,12)&&
        e->spawnflags==r->spawnflags&&(unsigned)e->spawnflags<=63u&&
        !e->takedamage&&e->damage==r->hurtDamage&&e->noise_index==r->hurtSound&&
        e->delay==r->hurtLife&&e->use==hurt_use&&(!e->touch||e->touch==hurt_touch)&&
        ((!e->think&&!e->nextthink)||(e->think==hurt_think&&e->delay&&isfinite(e->wait)&&e->nextthink>0));
}
int G_Cod1PathTriggerHurtCurrent(const GscEntityRef *q){
    const C1PathEntityRecord *r;
    if(!G_Cod1EntitySameAllocation(q))return 0;
    r=cod1PathEntities+q->slot;
    return r->kind==16&&r->present&&r->birth==3&&!memcmp(&r->entity,q,sizeof(*q))&&
        Cod1HurtBound(r,g_entities+q->slot);
}
int G_Cod1PathTriggerHurtBorn(gentity_t *e,const GscEntityRef *q){
    C1PathEntityRecord *r=Cod1PathEntityPending(e,q,16);
    if(!r||!r->modelName[0]||!e->damage||e->noise_index<=0||e->noise_index>=MAX_SOUNDS||
       !isfinite(e->delay)||e->think||e->nextthink||e->timestamp||
       ((e->spawnflags&1)?e->touch!=NULL:e->touch!=hurt_touch))return 0;
    r->nativeContents=0x405c0008u;r->shape=e->r;r->model=e->s.modelindex;
    r->hurtDamage=e->damage;r->hurtSound=e->noise_index;r->hurtLife=e->delay;
    if(!Cod1HurtBound(r,e))return 0;
    r->present=1;r->birth=3;return 1;
}
/* Freeze only construction data. A real triggerOff/On may relink the same
 * brush at another origin, but may not exchange its model or channel mask. */
static int Cod1MultipleBound(const C1PathEntityRecord*r,const gentity_t*e){
 return !e->client&&e->classname&&
  (r->kind==14?(!strcmp(e->classname,"trigger_friendlychain")&&e->target&&*e->target):
                (r->kind==2&&!strcmp(e->classname,r->once?"trigger_once":"trigger_multiple")&&
                 (!r->once||e->wait==-1.0f)))&&
  e->s.eType==ET_INVISIBLE&&(e->r.svFlags&SVF_NOCLIENT)&&e->r.bmodel&&e->r.linked&&
  e->s.modelindex==r->model&&
  (r->implicitModel?(r->kind==2&&!e->model&&!r->model&&!r->modelName[0]):
                    (r->model>0&&e->model&&!strcmp(e->model,r->modelName)))&&
  e->spawnflags==r->spawnflags&&(unsigned)e->spawnflags<=31u&&
  e->wait==r->multipleWait&&e->random==r->multipleRandom&&
  r->nativeContents==G_Cod1TriggerMultipleContents(e->spawnflags)&&
  (uint32_t)e->r.contents==r->nativeContents&&
  !memcmp(e->r.mins,r->shape.mins,sizeof(e->r.mins))&&!memcmp(e->r.maxs,r->shape.maxs,sizeof(e->r.maxs))&&
  !e->use&&((e->spawnflags&8)?!e->touch:
    (e->touch==G_Cod1TriggerMultipleTouch ||
     (r->kind==2&&!e->touch&&e->wait<=0&&
      e->think==G_FreeEntity&&e->nextthink>0)));
}
static const C1PathEntityRecord*Cod1MultipleRecord(const GscEntityRef*ref){
 const C1PathEntityRecord*r;
 if(!G_Cod1EntitySameAllocation(ref))return NULL;
 r=cod1PathEntities+ref->slot;
 if(!r->present||r->birth!=3||(r->kind!=2&&r->kind!=14)||r->flags||
    r->entity.epoch!=ref->epoch||r->entity.generation!=ref->generation||r->entity.slot!=ref->slot)return NULL;
 return r;
}
int G_Cod1PathTriggerMultipleCurrent(const GscEntityRef*ref){
 const C1PathEntityRecord*r=Cod1MultipleRecord(ref);
 return r&&Cod1MultipleBound(r,g_entities+ref->slot);
}
void G_Cod1PathTriggerMultipleBorn(gentity_t*ent,const GscEntityRef*ref){
 int kind=ent&&ent->classname&&!strcmp(ent->classname,"trigger_friendlychain")?14:2;
 C1PathEntityRecord*r=Cod1PathEntityPending(ent,ref,kind);
 if(!r||!r->zeroAngles||(!r->modelName[0]&&!r->implicitModel))return;
 r->nativeContents=G_Cod1TriggerMultipleContents(r->spawnflags);
 r->shape=ent->r;r->model=ent->s.modelindex;
 r->multipleWait=ent->wait;r->multipleRandom=ent->random;
 if(!Cod1MultipleBound(r,ent))return;
 /* 43A60 never alters the path bits of the original BSP allocation. */
 r->flags=0;r->present=1;r->birth=3;
}
/* Allow a physical pose update, never a descriptor replacement. Only
 * actual completed BSP constructors own this transition. A friendly
 * chain shares brush motion with multiple, but keeps its own role. */
extern int G_Cod1DamageTriggerThreadCurrent(const GscEntityRef *,uint64_t);
static int Cod1TriggerRole(const GscEntityRef *q,const entityShared_t *before){
 const C1PathEntityRecord *r;
 const gentity_t *e;
 if(!q||q->slot<MAX_CLIENTS||q->slot>=ENTITYNUM_MAX_NORMAL||!G_Cod1EntitySameAllocation(q))return 0;
 r=cod1PathEntities+q->slot;e=g_entities+q->slot;
 if(!r->present||r->birth!=3||!r->zeroAngles||r->flags||memcmp(q,&r->entity,sizeof(*q))||
    !e->classname||e->s.number!=(int)q->slot||e->client||e->item||!e->inuse||
    !e->r.bmodel||!e->r.linked||!(e->r.svFlags&SVF_NOCLIENT)||
    e->s.eType!=ET_INVISIBLE||r->model!=e->s.modelindex||e->spawnflags!=r->spawnflags)return 0;
 if(r->kind==16)return G_Cod1PathTriggerHurtCurrent(q)?16:0;
 if(r->kind==2||r->kind==14)return !r->projected&&Cod1MultipleBound(r,e)?r->kind:0;
 if(r->model<=0||!r->projected||r->shape.contents!=CONTENTS_TRIGGER||e->r.contents!=r->shape.contents||
    memcmp(before?before:&e->r,&r->shape,sizeof(r->shape))||e->s.eType!=r->type||
    e->takedamage!=r->takedamage||e->touch!=r->touch||e->use!=r->use)return 0;
 if(r->kind==3&&r->nativeContents==0x00200000u&&G_Cod1TriggerUseEligible(e))return 3;
 if(r->kind==5&&r->nativeContents==0x405c0008u&&G_Cod1DamageTriggerThreadCurrent(q,q->generation))return 5;
 return 0;
}
int G_Cod1PathTriggerRole(const GscEntityRef *q){return Cod1TriggerRole(q,NULL);}
/* A completed BSP trigger_use owns its own script threads. Targetname is
 * a lookup key, not ownership. The same role check sees the newly published
 * shape after a checked origin change. Activation still requires the USE ray. */
int G_Cod1UseThreadCurrent(const GscEntityRef *ref, uint64_t serial) {
    if (!ref || !serial || serial != ref->generation || !g_cod1MapEntities ||
        level.spawning || level.restarted || ref->slot >= ENTITYNUM_MAX_NORMAL ||
        cod1PathEntities[ref->slot].kind != 3) return 0;
    return G_Cod1PathTriggerRole(ref) == 3;
}
int G_Cod1PathTriggerRelink(const GscEntityRef*q,int kind,const entityShared_t*before,
 const float *origin,const float *angles){
 entityShared_t next;
 const gentity_t *e;
 int i,rotated;
 float radius;
 if(!before||!origin||!angles||!kind||Cod1TriggerRole(q,before)!=kind||
    !before->linked||before->linkcount<0||before->linkcount==INT_MAX)return 0;
 e=g_entities+q->slot;
 next=*before;
 ++next.linkcount;
 memcpy(next.currentOrigin,origin,12);memcpy(next.currentAngles,angles,12);
 /* SV_LinkEntity computes conservative radial bounds for a rotated
  * inline model and expands all six faces by one unit. */
 rotated=angles[0]||angles[1]||angles[2];
 radius=rotated?RadiusFromBounds(next.mins,next.maxs):0;
 for(i=0;i<3;i++){
    if(!isfinite(origin[i])||!isfinite(angles[i]))return 0;
    next.absmin[i]=origin[i]+(rotated?-radius:next.mins[i]);
    next.absmax[i]=origin[i]+(rotated?radius:next.maxs[i]);
    next.absmin[i]-=1;next.absmax[i]+=1;
    if(!isfinite(next.absmin[i])||!isfinite(next.absmax[i]))return 0;
 }
 if(memcmp(&e->r,&next,sizeof(next)))return 0;
 /* The shape for a projected trigger is compared byte-for-byte on the
  * next path and contact reads. Keep every non-pose field unchanged. */
 if(kind!=2&&kind!=14)cod1PathEntities[q->slot].shape=next;
 return 1;
}
/* The R204 fence passes the linked snapshot after server unlink.
 * Compare it to the constructor record, never to a replacement slot.
 * multi_wait leaves its callback installed when it clears nextthink. */
extern void multi_wait(gentity_t*);
int G_Cod1MultipleTriggerDeleteBody(const GscEntityRef*ref,const gentity_t*e){
 const C1PathEntityRecord*r=Cod1MultipleRecord(ref);
 if(!r||r->projected||!e||ref->slot<MAX_CLIENTS||ref->slot>=ENTITYNUM_MAX_NORMAL||
    e->s.number!=(int)ref->slot||e->item||e->takedamage||!Cod1MultipleBound(r,e))return 0;
 /* A friendly chain dispatches its own contact action. It shares the
  * multiple brush, but never arms multi_wait or a one-shot free. */
 if(r->kind==14)return !r->once&&!e->think&&!e->nextthink;
 if(!e->think)return !e->nextthink;
 if(e->think==multi_wait)return e->wait>0&&e->nextthink>=0;
 return e->think==G_FreeEntity&&e->nextthink>0&&e->wait<=0&&!e->touch;
}
/* Original23A20/233D0 initial BSP turret: native C4=00200004,
 * flags134|8000 preserves zero birth path bits. Only normal point filtering;
 * no graph geometry or mounted/commanded lifetime authority is issued. */
static void Cod1PathEntityTurretBorn(gentity_t*e){
 GscEntityRef ref;C1PathEntityRecord*r;
 if(!G_Cod1EntityCapture(e,&ref))return;r=Cod1PathEntityPending(e,&ref,10);
 if(!r)return;r->flags=0;r->nativeContents=0x00200004u;r->present=1;r->birth=3;
}
extern int G_Cod1BspTurretMaskCurrent(const GscEntityRef*);
static int Cod1PathEntityTurretCurrent(const GscEntityRef*ref){
 C1PathEntityRecord*r;
 if(!G_Cod1EntitySameAllocation(ref))return 0;r=cod1PathEntities+ref->slot;
 return r->kind==10&&r->present&&r->birth==3&&
  !memcmp(&r->entity,ref,sizeof(*ref))&&r->flags==0&&r->nativeContents==0x00200004u&&
  (G_Cod1TurretInitialMaskCurrent(ref)||G_Cod1BspTurretMaskCurrent(ref));
}
/* Unlike brush/trigger births this native point remains unlinked. Its
 * constructor AND delayed think preserve the allocation's flags134/C4.
 * The original position/ground transition is owned by g_client.c. */
int G_Cod1PathSpawnPointBorn(gentity_t*e,const GscEntityRef*ref){
 C1PathEntityRecord*r;
 if(!ref||!g_cod1MapEntities||!level.spawning||!G_Cod1EntitySameAllocation(ref)||
    e!=g_entities+ref->slot||!G_Cod1SpawnPointCurrent(ref))return 0;
 r=cod1PathEntities+ref->slot;
 if(r->birth!=2||r->kind!=6||r->entity.epoch!=ref->epoch||
    r->entity.generation!=ref->generation||r->present)return 0;
 r->flags=0;r->present=1;r->birth=3;return 1;
}
/* GAME 20180 leaves info_notnull allocated as a stationary target.
 * It gets no clip model or server link. G_SetOrigin supplies all three
 * copies of the position. Keep the actual entity for ordinary GSC lookup. */
static int Cod1InfoPointShape(const gentity_t*e){
 int i;
 if(!e->classname||strcmp(e->classname,"info_notnull")||e->client||e->item||
    e->r.linked||e->r.contents||e->r.bmodel||e->s.modelindex||e->s.eType!=ET_GENERAL||
    e->s.pos.trType!=TR_STATIONARY||e->s.pos.trTime||e->s.pos.trDuration||
    e->touch||e->use||e->think||e->nextthink||e->takedamage)return 0;
 for(i=0;i<3;i++)if(!isfinite(e->s.origin[i])||e->s.pos.trDelta[i]||
     e->s.origin[i]!=e->r.currentOrigin[i]||e->s.origin[i]!=e->s.pos.trBase[i])return 0;
 return 1;
}
static int Cod1InfoPointBorn(gentity_t*e,const GscEntityRef*ref){
 C1PathEntityRecord*r;
 if(!g_cod1MapEntities||!level.spawning||!G_Cod1EntitySameAllocation(ref)||
    e!=g_entities+ref->slot||!Cod1InfoPointShape(e))return 0;
 r=cod1PathEntities+ref->slot;
 if(r->birth!=2||r->kind!=15||r->present||memcmp(&r->entity,ref,sizeof(*ref)))return 0;
 r->shape=e->r;r->flags=0;r->present=1;r->birth=3;
 return 1;
}
static int Cod1InfoPointCurrent(const GscEntityRef*ref){
 const C1PathEntityRecord*r;const gentity_t*e;
 if(!G_Cod1EntitySameAllocation(ref))return 0;
 r=cod1PathEntities+ref->slot;e=g_entities+ref->slot;
 return r->birth==3&&r->kind==15&&r->present&&!r->flags&&
  !memcmp(&r->entity,ref,sizeof(*ref))&&Cod1InfoPointShape(e)&&
  !memcmp(e->r.currentOrigin,r->shape.currentOrigin,sizeof(e->r.currentOrigin));
}
/* Actual original397F0 ->448F0/39640: native C4=2080 and flags|28000.
 * This owner proves the native filter input, not XModel collision geometry.
 * 44DFF0 tests C4 before geometry. The authored scale belongs in the
 * exact state snapshot and cannot turn an excluded mask into a hull. */
static void Cod1PathEntityModelBorn(gentity_t*e,const GscEntityRef*ref){
 C1PathEntityRecord*r=Cod1PathEntityPending(e,ref,7);int i;
 /* Thread lifetime is fixed at completed typed BSP construction. It does
  * not depend on the stricter path projection or on a later model index. */
 if(r && !r->modelThread)
  r->modelThread=G_Cod1PlacedModelThreadRole(ref)==1?1:-1;
 if(!r||!e->classname||strcmp(e->classname,"script_model")||!e->model||
    strlen(e->model)>=MAX_QPATH||e->s.modelindex<=0||e->s.modelindex>=MAX_MODELS||
    g_cod1ScriptModelCacheRetired||strcmp(g_cod1ScriptModelPaths[e->s.modelindex],e->model)||
    e->s.eType!=ET_GENERAL||e->s.density!=COD1_SCRIPT_MODEL_NET_MARKER||
    e->r.bmodel||e->r.contents||e->r.svFlags!=SVF_USE_CURRENT_ORIGIN||e->spawnflags||
    e->flags||e->takedamage||e->touch||e->use||e->think||e->tagParent)return;
 for(i=0;i<3;i++)if(!isfinite(e->r.currentOrigin[i])||!isfinite(e->r.currentAngles[i])||
    !isfinite(e->s.angles2[i])||e->s.angles2[i]<=0)return;
 r->nativeContents=C1SM_MODEL_CONTENTS;r->flags=0;r->model=e->s.modelindex;r->shape=e->r;r->modelState=e->s;
 r->modelEpoch=g_cod1ScriptModelCacheEpoch;r->modelPortFlags=e->flags;
 strcpy(r->modelName,e->model);r->present=1;r->birth=3;
}
/* R243: keep a waiting receiver through hide/show and model changes.
 * A failed live role must not revive on the same allocation. Never revoke
 * a different generation merely because an old task tried to resume. */
int G_Cod1PlacedModelThreadCurrent(const GscEntityRef *ref,uint64_t serial){
 C1PathEntityRecord*r;
 if(!ref||!serial||serial!=ref->generation||!g_cod1MapEntities||
    level.spawning||level.restarted||!G_Cod1EntitySameAllocation(ref))return 0;
 r=cod1PathEntities+ref->slot;
 if(!((r->modelThread==1&&r->kind==7&&(r->birth==2||r->birth==3))||
      (r->modelThread==2&&r->kind==1&&r->birth==3))||
    r->entity.epoch!=ref->epoch||r->entity.slot!=ref->slot||
    r->entity.generation!=ref->generation)return 0;
 if(G_Cod1PlacedModelThreadRole(ref)!=r->modelThread){r->modelThread=-1;return 0;}
 return 1;
}
static int Cod1PathEntityModelCurrent(const GscEntityRef*ref){
 C1PathEntityRecord*r;gentity_t*e;
 if(!G_Cod1EntitySameAllocation(ref))return 0;r=cod1PathEntities+ref->slot;e=g_entities+ref->slot;
 if(r->kind!=7||!r->present||r->birth!=3||r->entity.epoch!=ref->epoch||
    r->entity.generation!=ref->generation||r->model<=0||r->model>=MAX_MODELS||
    g_cod1ScriptModelCacheRetired||r->modelEpoch!=g_cod1ScriptModelCacheEpoch||
    strcmp(g_cod1ScriptModelPaths[r->model],r->modelName)||!e->model||strcmp(e->model,r->modelName)||
    !e->classname||strcmp(e->classname,"script_model")||e->client||e->tagParent||
    e->flags!=r->modelPortFlags||e->spawnflags||e->takedamage||e->touch||e->use||e->think||
    memcmp(&e->s,&r->modelState,sizeof(e->s))||memcmp(&e->r,&r->shape,sizeof(e->r)))return 0;
 return r->nativeContents==C1SM_MODEL_CONTENTS;
}
#include "g_cod1_health_mask.inc"
static int Cod1PathEntityOverlap(const void*p,size_t n){
 uintptr_t a=(uintptr_t)p,b=(uintptr_t)cod1PathEntities;size_t z=sizeof(cod1PathEntities);
 return p&&n&&(a<=b?b-a<n:a-b<z);
}
static int Cod1DoorCurrent(const GscEntityRef*);
static int Cod1PlacementMasked(const GscEntityRef*);
static int Cod1PathRecordOwns(const C1PathEntityRecord*r,const GscEntityRef*ref){
 return r->present&&r->entity.epoch==ref->epoch&&r->entity.generation==ref->generation&&r->entity.slot==ref->slot;
}
static int Cod1PathVehicle(const GscEntityRef *ref){
 const gentity_t *e=g_entities+ref->slot;
 if (!e->classname || (strcmp(e->classname,"script_vehicle") &&
                       strcmp(e->classname,"script_vehicle_corpse") &&
                       strcmp(e->classname,"sound_blend"))) return 0;
 return G_Cod1VehiclePathState(ref,Cod1PlacementMasked(ref));
}
/* The caller captured ref and read its Actor once in this callback-free
 * visit. Null is a negative lookup, never permission to prefer a second
 * native owner over an existing Actor. */
static int Cod1PathFlagsCurrent(const GscEntityRef*input,uint32_t*out,int contact,
 const cod1ActorPathView_t*actor,uint64_t*checked){
 const GscEntityRef ref=*input;
 const C1PathEntityRecord*r=cod1PathEntities+ref.slot;
 if(!Cod1PathRecordOwns(r,&ref)){
  int vehicle=Cod1PathVehicle(&ref);
  if(vehicle){
   if(actor)return 0;
   *out=vehicle==1?0x1000u:0;return 1;
  }
  if(!actor)return 0;
  *out=actor->flags&(contact?0x4000u:0x3000u);return 1;
 }
 if(r->kind==10){
  /* 23A20 sets 0x8000, not the obstacle bit. Read only the
   * original, still-unmodified turret for a physical contact. */
  if(!contact||actor||!Cod1PathEntityTurretCurrent(&ref))return 0;
  *out=0;return 1;
 }
 if(r->kind==11)return 0;
 /* Two simultaneous native owners cannot be resolved by lookup priority. */
 if(actor)return 0;
 if((r->kind==12||r->kind==13)&&!Cod1DoorCurrent(&ref))return 0;
 if((r->kind==2||r->kind==14)&&!G_Cod1PathTriggerMultipleCurrent(&ref))return 0;
 if(r->kind==16&&!G_Cod1PathTriggerHurtCurrent(&ref))return 0;
 if(r->kind==6&&!G_Cod1SpawnPointCurrent(&ref))return 0;
 if(r->kind==15&&!Cod1InfoPointCurrent(&ref))return 0;
 if(r->kind==7&&!Cod1PathEntityModelCurrent(&ref))return 0;
#ifdef C1WM_NAVIGATION_READ
 if(checked){
  if(r->kind!=9||!Cod1HealthCurrentRun(&ref,checked))return 0;
 }else
#endif
 if((r->kind==8||r->kind==9)&&!Cod1HealthCurrent(&ref))return 0;
 if(r->projected&&(!Cod1PathProjectionRecord(&ref)||
    (g_entities[ref.slot].r.contents!=r->shape.contents&&
     !Cod1PathProjectionActive(&ref,(uint32_t)g_entities[ref.slot].r.contents))))return 0;
 *out=contact?(r->flags&0x5000u):r->flags;return 1;
}
static int Cod1PathEntityReadRun(const GscEntityRef*input,uint32_t*out,uint64_t*checked){
 GscEntityRef ref;cod1ActorPathView_t actor;
 if(!input||!out||Cod1PathEntityOverlap(out,sizeof(*out)))return 0;
 ref=*input;
 if(!G_Cod1EntitySameAllocation(&ref))return 0;
 return Cod1PathFlagsCurrent(&ref,out,0,G_Cod1ActorPathRead(&ref,&actor)?&actor:NULL,checked);
}
int G_Cod1PathEntityRead(const GscEntityRef*input,uint32_t*out){
 return Cod1PathEntityReadRun(input,out,NULL);
}
cod1PathContact_t G_Cod1PathPhysicalContact(const GscEntityRef*input){
 cod1PathContact_t out={0};
 GscEntityRef ref;
 cod1ActorPathView_t actor;
 uint32_t flags;
 if(!input)return out;
 ref=*input;
 if(!G_Cod1EntitySameAllocation(&ref)||
  !Cod1PathFlagsCurrent(&ref,&flags,1,G_Cod1ActorPathRead(&ref,&actor)?&actor:NULL,NULL))return out;
 if(flags&0x1000u)return G_Cod1NodeGraphContact(&ref);
 out.flags=flags&0x4000u;out.valid=1;
 return out;
}
int G_Cod1ContactFlags(const GscEntityRef*input,uint32_t*out){
 cod1PathContact_t state;
 if(!input||!out||Cod1PathEntityOverlap(out,sizeof(*out)))return 0;
 state=G_Cod1PathPhysicalContact(input);
 if(!state.valid)return 0;
 *out=state.flags;return 1;
}
/* Original6B180 is a non-linked type12 spawner, native C4=0. Its
 * genuine BSP dispatch and current intake identity are independent of actor
 * leases. No classname/physical contents alone can authorize this lane. */
static void Cod1PathEntitySpawnerBorn(gentity_t*ent){
 GscEntityRef ref;C1PathEntityRecord*r;uint64_t intake;
 if(!g_cod1MapEntities||!level.spawning||!G_Cod1EntityCapture(ent,&ref)||
    !(intake=G_Cod1SpawnerIntakeIdentity(&ref)))return;
 r=&cod1PathEntities[ref.slot];
 if(r->birth!=2||r->kind!=11||r->present||r->entity.epoch!=ref.epoch||
    r->entity.generation!=ref.generation||r->entity.slot!=ref.slot)return;
 r->spawnerIntake=intake;r->flags=0;r->nativeContents=0;r->present=1;r->birth=3;
}
static int Cod1PathEntitySpawnerCurrent(const GscEntityRef*ref){
 const C1PathEntityRecord*r;const gentity_t*e;uint64_t actor=0;
 if(!ref||!G_Cod1EntitySameAllocation(ref)||level.spawning||level.restarted)return 0;
 r=&cod1PathEntities[ref->slot];e=&g_entities[ref->slot];
 return r->kind==11&&r->present&&r->birth==3&&r->spawnerIntake&&
  r->entity.epoch==ref->epoch&&r->entity.generation==ref->generation&&r->entity.slot==ref->slot&&
  G_Cod1SpawnerIntakeIdentity(ref)==r->spawnerIntake&&
  G_Cod1ActorPresenceRead(ref,&actor,NULL,0)&&!actor&&
  !e->think&&!e->touch&&!e->use&&!e->die&&!e->nextthink&&!e->scriptEvents&&!e->numScriptEvents;
}
static int Cod1PathEntityBrushBorn(gentity_t*ent,const GscEntityRef*ref,int32_t flags){
 C1PathEntityRecord*r;
 if(!g_cod1MapEntities||!G_Cod1EntitySameAllocation(ref)||ent!=&g_entities[ref->slot]||
    !ent->r.bmodel||!ent->r.linked||ent->s.eType!=ET_MOVER||ent->r.contents!=CONTENTS_SOLID)return 0;
 r=&cod1PathEntities[ref->slot];
 /* A repeated spawn on one allocation cannot silently change native bits. */
 if(r->present&&r->entity.epoch==ref->epoch&&r->entity.generation==ref->generation)return 0;
 memset(r,0,sizeof(*r));r->entity=*ref;r->flags=(flags&1)?0x3000u:0;
 r->spawnflags=flags;r->model=ent->s.modelindex;
 if(ent->model&&strlen(ent->model)<sizeof(r->modelName))strcpy(r->modelName,ent->model);
 r->present=1;return 1;
}
#include "g_cod1_path_world.inc"
/* 0 regular, 1 static-only, 2 scoped placement, 3 unmodified V7 world.
 * Use a distinct world phase so unrelated queries cannot see temporary data. */
enum { C1_NODE_MASKED=2,C1_NODE_NORMAL=3,C1_NODE_PLACING=4 };
static int Cod1PlacementDynamic(const GscEntityRef*id,const C1PathEntityRecord*r,
 const gentity_t*e,uint32_t flags,int masked){
 if(flags==0x1000u&&e->classname&&(!strcmp(e->classname,"script_vehicle")||
                                    !strcmp(e->classname,"script_vehicle_corpse")))
  return Cod1PlacementMasked(id)==masked&&G_Cod1VehiclePathState(id,masked)==1;
 if(e->client||!e->r.bmodel||!e->r.linked||e->s.eType!=ET_MOVER||!e->classname||
    !r->present||r->entity.epoch!=id->epoch||r->entity.generation!=id->generation||
    r->entity.slot!=id->slot||r->flags!=flags||r->projected||
    (masked&&!Cod1PlacementMasked(id)))return 0;
 if(r->kind==12)return flags==0x1000u&&e->r.contents==(masked?0:-1);
 return r->kind==0&&flags==0x3000u&&e->r.contents==(masked?0:CONTENTS_SOLID)&&
    !strcmp(e->classname,"script_brushmodel")&&e->model&&r->modelName[0]&&
    !strcmp(e->model,r->modelName)&&e->s.modelindex==r->model&&
    (r->spawnflags&1)&&e->spawnflags==r->spawnflags;
}
/* GAME 29110 -> 28630 -> 285E0. The regular map dispatch establishes the
 * birth. Store no additional state in a saved or networked entity. */
#include <math.h>
void Reached_BinaryMover(gentity_t*);
void Blocked_DoorRotate(gentity_t*,gentity_t*);
void finishSpawningKeyedMover(gentity_t*);
void ReturnToPos1Rotate(gentity_t*);
void Think_MatchTeam(gentity_t*);
void Touch_DoorTrigger(gentity_t*,gentity_t*,trace_t*);

static int Cod1DoorLink(const GscEntityRef*ref,gentity_t*e,int op,int model){
 int i,now=level.time;gentity_t before=*e,after;
 if(op==0)trap_SetBrushModel(e,e->model);
 else if(op==1)trap_LinkEntity(e);
 else trap_AdjustAreaPortalState(e,qtrue);
 if(!G_Cod1EntitySameAllocation(ref)||level.time!=now)return 0;
 after=*e;if(op==2)return !memcmp(&before,&after,sizeof(before));
 if(!after.r.linked)return 0;
 if(!op){
  if(!after.r.bmodel||after.s.modelindex!=model||after.r.contents!=-1)return 0;
  after.s.modelindex=before.s.modelindex;after.r.bmodel=before.r.bmodel;
  after.r.contents=before.r.contents;
  VectorCopy(before.r.mins,after.r.mins);VectorCopy(before.r.maxs,after.r.maxs);
 }
 for(i=0;i<3;i++){
  if(!isfinite(e->r.mins[i])||!isfinite(e->r.maxs[i])||e->r.mins[i]>e->r.maxs[i]||
     !isfinite(e->r.absmin[i])||!isfinite(e->r.absmax[i])||e->r.absmin[i]>e->r.absmax[i])return 0;
 }
 after.r.linked=before.r.linked;after.r.linkcount=before.r.linkcount;after.s.solid=before.s.solid;
 VectorCopy(before.r.absmin,after.r.absmin);VectorCopy(before.r.absmax,after.r.absmax);
 return !memcmp(&before,&after,sizeof(before));
}
static int Cod1DoorTemporarilyMasked(const GscEntityRef*ref){
 const C1PathWorldRow*r;
 if(cod1PathWorldPhase==C1_NODE_PLACING)return Cod1PlacementMasked(ref);
 if(cod1PathWorldPhase!=2||!cod1PathWorldUsable||!cod1PathWorldReceipt||
    ref->slot>=(unsigned)cod1PathWorldCount||ref->epoch!=cod1PathWorldEpoch)return 0;
 r=cod1PathWorldRows+ref->slot;
 return r->active&&!r->isActor&&(r->flags&0x1000u)&&r->contents==0xffffffffu&&
  r->ref.slot==ref->slot&&r->ref.epoch==ref->epoch&&r->ref.generation==ref->generation;
}
static int Cod1DoorCurrentBody(const C1PathEntityRecord*r,const gentity_t*e,int dispatch){
 entityShared_t actual;
 int child=r->kind==13;
 if(!G_Cod1EntitySameAllocation(&r->entity)||e!=g_entities+r->entity.slot||
    !r->present||r->birth!=3||e->client||!e->r.linked||!e->classname||e->teamchain||
    memcmp(&e->s,&r->modelState,sizeof(e->s)))return 0;
 actual=e->r;
 if(!child&&!actual.contents&&Cod1DoorTemporarilyMasked(&r->entity))actual.contents=-1;
 if(memcmp(&actual,&r->shape,sizeof(actual)))return 0;
 if(child)return !strcmp(e->classname,"noclass")&&!e->r.bmodel&&e->r.contents==0x1c0000&&
  !r->flags&&e->parent==g_entities+r->doorPeer.slot&&e->touch==Touch_DoorTrigger&&!e->use&&!e->think;
 return r->kind==12&&r->flags==0x1000u&&e->r.bmodel&&e->s.eType==ET_MOVER&&
  !strcmp(e->classname,"func_door_rotating")&&e->model&&!strcmp(e->model,r->modelName)&&
  e->spawnflags==r->spawnflags&&!e->team&&!e->targetname&&e->key==KEY_NONE&&
  e->flags==((e->spawnflags&2)?FL_TOGGLE:0)&&e->speed==1000&&e->wait==2000&&e->angle==90&&
  e->rotate[0]==0&&e->rotate[1]==1&&e->rotate[2]==0&&
  e->moverState==((r->doorStage==3&&(r->spawnflags&1))?MOVER_POS2ROTATE:MOVER_POS1ROTATE)&&
  !!e->takedamage==(r->doorStage==3)&&e->blocked==Blocked_DoorRotate&&
  e->reached==Reached_BinaryMover&&e->use==Use_BinaryMover&&!e->touch&&
  e->think==(r->doorStage==1?finishSpawningKeyedMover:
   r->doorStage==3&&(r->spawnflags&1)?ReturnToPos1Rotate:Think_MatchTeam)&&
  e->nextthink==(dispatch?0:r->doorDue);
}
static int Cod1DoorCurrent(const GscEntityRef*ref){
 C1PathEntityRecord*r,*peer;
 if(!G_Cod1EntitySameAllocation(ref))return 0;
 r=cod1PathEntities+ref->slot;
 if(!Cod1DoorCurrentBody(r,g_entities+ref->slot,0))return 0;
 if(r->doorStage<3)return r->kind==12;
 if(!G_Cod1EntitySameAllocation(&r->doorPeer))return 0;
 peer=cod1PathEntities+r->doorPeer.slot;
 return peer->doorStage==3&&peer->kind==(r->kind==12?13:12)&&
  peer->doorPeer.slot==ref->slot&&peer->doorPeer.epoch==ref->epoch&&peer->doorPeer.generation==ref->generation&&
  Cod1DoorCurrentBody(peer,g_entities+r->doorPeer.slot,0);
}
static void Cod1DoorSave(C1PathEntityRecord*r,const gentity_t*e,int stage){
 r->shape=e->r;r->modelState=e->s;r->birth=3;r->present=1;
 r->doorDue=e->nextthink;r->doorStage=stage;
}
static int Cod1DoorSpawn(gentity_t*e){
 GscEntityRef ref;C1PathEntityRecord*r;int i,model=0;
 if(!level.spawning||!G_Cod1EntityCapture(e,&ref))return 0;
 r=cod1PathEntities+ref.slot;
 if(r->kind!=12||r->birth!=2||r->present||!r->zeroAngles||
    r->entity.epoch!=ref.epoch||r->entity.generation!=ref.generation||
    e->client||e->r.linked||e->r.bmodel||e->r.contents||e->flags||e->team||e->targetname||
    e->think||e->touch||e->use||e->takedamage||e->health||e->speed||e->wait||e->angle||
    (e->spawnflags!=0&&e->spawnflags!=3)||!e->model||*e->model!='*'||
    !r->modelName[0]||strcmp(e->model,r->modelName)||level.time>INT_MAX-200)return 0;
 /* Restrict this constructor to the actual authored parameter set. Other
  * configurations retain normal mover dispatch and no new path authority. */
 for(i=0;i<level.numSpawnVars;i++){
  const char*k=level.spawnVars[i][0];
  if(!k||(Q_stricmp(k,"classname")&&Q_stricmp(k,"model")&&Q_stricmp(k,"origin")&&Q_stricmp(k,"spawnflags")))return 0;
 }
 for(i=1;e->model[i];i++){
  int digit=e->model[i]-'0';
  if(digit<0||digit>9||model>(INT_MAX-digit)/10)return 0;
  model=model*10+digit;
 }
 if(!model||model>=MAX_INLINE_MODELS)return 0;
 for(i=0;i<3;i++)if(!isfinite(e->s.origin[i]))return 0;
 e->speed=1000;e->angle=90;e->wait=2000;e->key=KEY_NONE;
 if(e->spawnflags&2)e->flags|=FL_TOGGLE;
 VectorSet(e->rotate,0,1,0);
 G_SetOrigin(e,e->s.origin);G_SetAngle(e,e->s.angles);
 if(!Cod1DoorLink(&ref,e,0,model)||strcmp(e->model,r->modelName))return 1;
 e->use=Use_BinaryMover;e->reached=Reached_BinaryMover;e->moverState=MOVER_POS1ROTATE;
 e->r.svFlags=SVF_USE_CURRENT_ORIGIN;e->s.eType=ET_MOVER;
 if(!Cod1DoorLink(&ref,e,1,model)||strcmp(e->model,r->modelName))return 1;
 e->s.apos.trDuration=e->gDuration=e->gDurationBack=1000;
 e->nextthink=level.time+100;e->think=finishSpawningKeyedMover;e->blocked=Blocked_DoorRotate;
 r->flags=0x1000u;r->nativeContents=0xffffffffu;
 Cod1DoorSave(r,e,1);return 1;
}
int G_Cod1PathDoorScheduled(gentity_t*e){
 GscEntityRef ref;C1PathEntityRecord*r;
 if((e->think!=finishSpawningKeyedMover&&e->think!=Think_MatchTeam)||
    !g_cod1MapEntities||!G_Cod1EntityCapture(e,&ref))return 0;
 r=cod1PathEntities+ref.slot;
 return r->kind==12&&r->doorStage&&r->entity.epoch==ref.epoch&&r->entity.generation==ref.generation;
}
int G_Cod1PathDoorThink(gentity_t*e,int stage){
 GscEntityRef ref,child;C1PathEntityRecord*r,*c;gentity_t*h,owner,linked;
 vec3_t mins,maxs,angle;int i,axis=0,now=level.time;
 if(!g_cod1MapEntities||!G_Cod1EntityCapture(e,&ref))return 0;
 r=cod1PathEntities+ref.slot;
 if(r->kind!=12||!r->doorStage||r->entity.epoch!=ref.epoch||r->entity.generation!=ref.generation)return 0;
 if(stage!=r->doorStage||now<r->doorDue||level.spawning||level.restarted||
    cod1PathWorldPhase||!Cod1DoorCurrentBody(r,e,1)){r->present=0;return 1;}
 if(stage==1){
  if(now>INT_MAX-100){r->present=0;return 1;}
  e->nextthink=now+100;e->think=Think_MatchTeam;Cod1DoorSave(r,e,2);return 1;
 }
 r->present=0;
 if(level.num_entities>=ENTITYNUM_MAX_NORMAL&&!G_EntitiesFree())return 1;
 VectorCopy(e->r.absmin,mins);VectorCopy(e->r.absmax,maxs);
 for(i=1;i<3;i++)if(maxs[i]-mins[i]<maxs[axis]-mins[axis])axis=i;
 mins[axis]-=120;maxs[axis]+=120;
 e->takedamage=qtrue;owner=*e;
 h=G_Spawn();
 if(!G_Cod1EntityCapture(h,&child)||child.slot==ref.slot)return 1;
 if(!G_Cod1EntitySameAllocation(&ref)||level.time!=now||memcmp(&owner,e,sizeof(owner)))goto fail;
 c=cod1PathEntities+child.slot;
 if(c->entity.epoch==child.epoch&&c->entity.generation==child.generation&&c->present)goto fail;
 VectorCopy(mins,h->r.mins);VectorCopy(maxs,h->r.maxs);
 h->parent=e;h->r.contents=CONTENTS_TRIGGER;h->touch=Touch_DoorTrigger;
 if(!Cod1DoorLink(&child,h,1,0)||!G_Cod1EntitySameAllocation(&ref)||memcmp(&owner,e,sizeof(owner)))goto fail;
 linked=*h;e->s.pos.trTime=e->s.apos.trTime=now;
 if(!Cod1DoorLink(&ref,e,1,0)||!G_Cod1EntitySameAllocation(&child)||memcmp(h,&linked,sizeof(linked)))goto fail;
 h->r.contents=0x1c0000;linked=*h;
 if(e->spawnflags&1){
  e->think=ReturnToPos1Rotate;VectorCopy(e->r.currentAngles,angle);angle[1]+=e->angle;
  VectorCopy(angle,e->s.apos.trBase);VectorCopy(angle,e->r.currentAngles);e->moverState=MOVER_POS2ROTATE;
  if(!Cod1DoorLink(&ref,e,1,0)||!G_Cod1EntitySameAllocation(&child)||memcmp(h,&linked,sizeof(linked))||
     !Cod1DoorLink(&ref,e,2,0)||!G_Cod1EntitySameAllocation(&child)||memcmp(h,&linked,sizeof(linked)))goto fail;
 }
 if(!G_Cod1EntitySameAllocation(&ref)||r->entity.epoch!=ref.epoch||r->entity.generation!=ref.generation||
    r->kind!=12||r->doorStage!=2||r->present||!e->model||strcmp(r->modelName,e->model))goto fail;
 memset(c,0,sizeof(*c));c->entity=child;c->kind=13;c->nativeContents=0x1c0000;
 c->doorPeer=ref;r->doorPeer=child;Cod1DoorSave(c,h,3);Cod1DoorSave(r,e,3);
 return 1;
fail:
 if(G_Cod1EntitySameAllocation(&child))G_FreeEntity(h);
 return 1;
}
int G_Cod1PathDoorTouchCurrent(gentity_t*e){
 GscEntityRef ref;C1PathEntityRecord*r;
 if(!g_cod1MapEntities)return 1;
 if(!G_Cod1EntityCapture(e,&ref))return 0;
 r=cod1PathEntities+ref.slot;
 return r->kind!=13||r->entity.epoch!=ref.epoch||r->entity.generation!=ref.generation||
  Cod1DoorCurrent(&ref);
}
#include "g_cod1_path_sight.inc"
#endif

#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
static int Cod1ModelExcluded(const C1PathEntityRecord*r,const gentity_t*e,uint32_t mask){
 return r->kind==7&&r->nativeContents==C1SM_MODEL_CONTENTS&&!(r->nativeContents&mask)&&!e->r.contents;
}
/* A synchronous normal trace has no contents mutations to roll back, but
 * its result must not cross a new allocation, lease, pose or map. Keep exact
 * bytes/identities, not a hash or a second boolean readiness observation. */
typedef struct {
 GscEntityRef ref;entityShared_t shared;entityState_t state;
 cod1ActorPathView_t actor;uint32_t flags;int active,isActor,isReserve,isHelper,isTurret,isSpawner;
} C1SpawnTraceRow;
static int Cod1PlacementShared(const C1SpawnTraceRow*,const entityShared_t*);
enum { C1_PATH_READY, C1_PATH_CAPTURE, C1_PATH_VERIFY, C1_PATH_PLACEMENT };
/* Within one read the role, flags and actor lease all describe the same
 * allocation. Native readers have no callbacks on the accepted path. Keep
 * independent checks on both sides of each call out to the engine. */
static int Cod1PathWorldRow(int i,uint32_t mask,int noDynamic,int mode,C1SpawnTraceRow*row){
 const gentity_t*e=g_entities+i;
 C1PathEntityRecord*r=cod1PathEntities+i;
 GscEntityRef ref;cod1ActorPathView_t a;
 int reserve,helper,turret,spawner,ordinary,actor;
 uint32_t flags=0;
 if(mode==C1_PATH_CAPTURE)row->active=!!e->inuse;
 else if(row&&row->active!=!!e->inuse)return 0;
 if(!e->inuse)return 1;
 if(!G_Cod1EntityCapture(e,&ref))return 0;
 /* Only reject impossible roles early. Each positive candidate still
  * needs its full current allocation, birth and state checks. */
 reserve=e->neverFree&&G_Cod1BodyReserveCurrent(&ref);
 helper=e==g_camEnt&&G_Cod1ScriptHelperCurrent(&ref);
 turret=r->kind==10&&Cod1PathEntityTurretCurrent(&ref);
 spawner=r->kind==11&&Cod1PathEntitySpawnerCurrent(&ref);
 ordinary=!reserve&&!helper&&!turret&&!spawner;
 actor=(ordinary||row)?G_Cod1ActorPathRead(&ref,&a):0;
 if(ordinary&&!Cod1PathFlagsCurrent(&ref,&flags,0,actor?&a:NULL,NULL))return 0;
 if(mode==C1_PATH_CAPTURE){
  row->ref=ref;row->isReserve=reserve;row->isHelper=helper;row->isTurret=turret;row->isSpawner=spawner;
  row->flags=flags;row->shared=e->r;row->state=e->s;row->isActor=actor;
  if(actor)row->actor=a;
 }else if(row){
  if(memcmp(&row->ref,&ref,sizeof(ref))||row->isReserve!=reserve||row->isHelper!=helper||
     row->isTurret!=turret||row->isSpawner!=spawner||row->flags!=flags||
     row->isActor!=actor||(actor&&memcmp(&row->actor,&a,sizeof(a)))||
     memcmp(&row->state,&e->s,sizeof(e->s)))return 0;
  if(mode==C1_PATH_PLACEMENT){
   if(!Cod1PlacementShared(row,&e->r))return 0;
  }else if(memcmp(&row->shared,&e->r,sizeof(e->r)))return 0;
 }
 if(!ordinary)return 1;
 if(noDynamic==1&&(flags&0x1000u))return 0;
 if(actor)return !(noDynamic>=C1_NODE_MASKED&&(flags&0x1000u))&&!!a.linked==!!e->r.linked;
 if(noDynamic>=C1_NODE_MASKED&&(flags&0x1000u))
  return Cod1PlacementDynamic(&ref,r,e,flags,noDynamic==C1_NODE_MASKED);
 if(Cod1PathVehicle(&ref))return !((unsigned)e->r.contents&mask);
 if(r->kind==8||r->kind==9)return !((r->nativeContents|(uint32_t)e->r.contents)&mask);
 if(r->kind==6||r->kind==15)return 1; /* Current() proved the native unlinked point. */
 if(!e->r.linked)return 0;
 if(r->kind==7){
  /* Original global capsule callback44DFF0 tests C4&mask BEFORE geometry.
   * Native2080 and the accepted rendering-only physical0 both miss this
   * EXACT mask. Never use this as a general collision-body certificate. */
  return Cod1ModelExcluded(r,e,mask);
 }
 if(r->projected){
  if(!Cod1PathProjectionRecord(&ref))return 0;
  if((uint32_t)e->r.contents!=r->nativeContents&&
     (((uint32_t)e->r.contents|r->nativeContents)&mask))return 0;
 }
 else if(r->kind==1){if(e->r.contents)return 0;}
 else if(r->kind==2||r->kind==14||r->kind==16||r->kind==12||r->kind==13){if((uint32_t)e->r.contents!=r->nativeContents)return 0;}
 else if(e->r.contents!=CONTENTS_SOLID||!e->r.bmodel||e->s.eType!=ET_MOVER)return 0;
 return 1;
}

/* Conservative normal-world gate, not the path bracket: do not silently
 * use accepted gameplay trigger masks where original native masks differ.
 * The missing full cohort remains an explicit refusal, including during a
 * graph's temporary zero/projection. No diagnostic/ready capability. */
static int Cod1PathQueryWorldReady(uint32_t mask,int noDynamic,int mode,C1SpawnTraceRow*rows){
 int i;
 if(mode<C1_PATH_READY||mode>C1_PATH_PLACEMENT||!!rows!=(mode!=C1_PATH_READY))return 0;
 if(!G_Cod1EntityMapEpoch()||!g_cod1MapEntities||
    (noDynamic==C1_NODE_MASKED?cod1PathWorldPhase!=C1_NODE_PLACING:cod1PathWorldPhase!=0)||
    (noDynamic>=C1_NODE_MASKED&&(level.spawning||level.restarted||mask!=0x00820011u))||
    level.num_entities<0||level.num_entities>MAX_GENTITIES)return 0;
 for(i=0;i<level.num_entities;i++)if(!Cod1PathWorldRow(i,mask,noDynamic,mode,rows?rows+i:NULL)){
  C1PathEntityRecord*r=cod1PathEntities+i;gentity_t*e=g_entities+i;
  /* No host call inside the temporary masked placement world. */
  if(noDynamic==C1_NODE_NORMAL)
   G_Printf("[Campaign] navigation map refused slot=%d kind=%d birth=%d flags=%x contents=%x native=%x linked=%d time=%d\n",
            i,r->kind,r->birth,r->flags,(unsigned)e->r.contents,r->nativeContents,(int)e->r.linked,level.time);
  return 0;
 }
 return 1;
}
int G_Cod1PathSpawnWorldReady(void){return Cod1PathQueryWorldReady(0x0281c011u,0,C1_PATH_READY,NULL);}

static C1SpawnTraceRow cod1SpawnTraceRows[MAX_GENTITIES];
/* A single snapshot owns the full synchronous preparation. Only the V7
 * loop may project its dynamic rows. A stale receipt cannot be revived. */
static C1SpawnTraceRow cod1NodeWorldRows[MAX_GENTITIES];
static int cod1SpawnTraceBusy;
/* Only active during synchronous graph staging. Timings are inclusive. */
static struct {
 int active;
 unsigned worldCalls,readyCalls,traceCalls,acquireCalls,placeCalls,preparedCalls;
 uint64_t worldMs,readyMs,traceMs,acquireMs,placeMs,preparedMs,backendMs;
 unsigned backendCalls;
} cod1OptNav;
static unsigned Cod1OptNavNow(void){return (unsigned)trap_Milliseconds();}
static void Cod1OptNavAdd(uint64_t *total,unsigned start){*total+=(unsigned)(Cod1OptNavNow()-start);}

static int Cod1OptReady(uint32_t mask,int noDynamic,int mode,C1SpawnTraceRow*rows){
 unsigned start;int result;
 if(!cod1OptNav.active)return Cod1PathQueryWorldReady(mask,noDynamic,mode,rows);
 start=Cod1OptNavNow();cod1OptNav.readyCalls++;
 result=Cod1PathQueryWorldReady(mask,noDynamic,mode,rows);Cod1OptNavAdd(&cod1OptNav.readyMs,start);return result;
}
static int Cod1PathQueryTraceImpl(const cod1SpatialTraceQuery_t*input,trace_t*out,uint32_t mask,int noDynamic){
 cod1SpatialTraceQuery_t q,before;trace_t result;uint64_t epoch;
 int count,ok=0,status;unsigned backendStart=0;
 /* During V7 placement the graph already owns every row. Validate
  * against that immutable image on both sides of the collision call.
  * C1_PATH_PLACEMENT requires the exact masked contents and compares
  * all remaining shared bytes. A new copy could accept drift before
  * the backend. Ordinary queries still capture their own before image. */
 const int placed=noDynamic==C1_NODE_MASKED;
 C1SpawnTraceRow*rows=placed?cod1NodeWorldRows:cod1SpawnTraceRows;
 if(!input||!out||input->contentsMask!=mask||cod1SpawnTraceBusy||
    level.num_entities<0||level.num_entities>MAX_GENTITIES)return 0;
 cod1SpawnTraceBusy=1;epoch=G_Cod1EntityMapEpoch();count=level.num_entities;
 if(!Cod1OptReady(mask,noDynamic,placed?C1_PATH_PLACEMENT:C1_PATH_CAPTURE,rows)||
    epoch!=G_Cod1EntityMapEpoch()||count!=level.num_entities)goto done;
 q=*input;before=q;memset(&result,0,sizeof(result));if(cod1OptNav.active){backendStart=Cod1OptNavNow();cod1OptNav.backendCalls++;}
 status=trap_Cod1SpatialCapsuleTrace(&q,&result);
 if(cod1OptNav.active)Cod1OptNavAdd(&cod1OptNav.backendMs,backendStart);
 if(status!=COD1_SPATIAL_OK||memcmp(&q,&before,sizeof(q))||epoch!=G_Cod1EntityMapEpoch()||
    count!=level.num_entities||!Cod1OptReady(mask,noDynamic,placed?C1_PATH_PLACEMENT:C1_PATH_VERIFY,rows)||
    epoch!=G_Cod1EntityMapEpoch()||count!=level.num_entities)goto done;
 *out=result;ok=1;
done:
 if(!placed)memset(rows,0,(size_t)count*sizeof(*rows));
 cod1SpawnTraceBusy=0;return ok;
}
static int Cod1PathQueryTrace(const cod1SpatialTraceQuery_t*input,trace_t*out,uint32_t mask,int noDynamic){
 unsigned start;int result;
 if(!cod1OptNav.active)return Cod1PathQueryTraceImpl(input,out,mask,noDynamic);
 start=Cod1OptNavNow();cod1OptNav.traceCalls++;
 result=Cod1PathQueryTraceImpl(input,out,mask,noDynamic);Cod1OptNavAdd(&cod1OptNav.traceMs,start);return result;
}
int G_Cod1PathSpawnTrace(const cod1SpatialTraceQuery_t*input,trace_t*out){
 return Cod1PathQueryTrace(input,out,0x0281c011u,0);
}
/* Original6D9F0 uses trace33/00820011 with these two capsule hulls.
 * Only the no-DYNAMICPATH cohort is admitted: original6DBB0 changes no
 * contents there. Native mask exclusions are proven independently for this
 * mask. This synchronous query neither opens a world bracket nor publishes
 * a graph. A future graph owner must fence the entire construction too. */
static int Cod1NodeHull(const cod1SpatialTraceQuery_t*input){
 if(!input||input->passEntity[0]!=ENTITYNUM_NONE||input->passEntity[1]!=ENTITYNUM_NONE||
    input->mins[0]!=-15.0f||input->mins[1]!=-15.0f||input->mins[2]!=0.0f||
    input->maxs[0]!=15.0f||input->maxs[1]!=15.0f||
    (input->maxs[2]!=30.0f&&input->maxs[2]!=72.0f))return 0;
 return 1;
}
int G_Cod1PathNodePlaceTrace(const cod1SpatialTraceQuery_t*input,trace_t*out){
 if(!Cod1NodeHull(input))return 0;
 return Cod1PathQueryTrace(input,out,0x00820011u,1);
}
static uint64_t cod1NodeWorldSerial,cod1NodeWorldReceipt,cod1NodeWorldEpoch;
static int cod1NodeWorldCount,cod1NodeWorldTime;
/* GAME 6DBB0. This scope belongs only to the initial V7 placement
 * loop. It has no authorization for general traces, sight or 6FAD0.
 * Snapshot physical contents independently from every filter-only view.
 * The native Actor provider owns its own contents. No Actor mutation or
 * transfer to a different allocation is supported by this scope. */
static int cod1NodeStaging;
static uint64_t cod1PlacementReceipt;
static int Cod1PlacementMasked(const GscEntityRef*id){
 const C1SpawnTraceRow*r;
 if(!id||!cod1PlacementReceipt||cod1PlacementReceipt!=cod1NodeWorldReceipt||
    cod1PathWorldPhase!=C1_NODE_PLACING||!cod1NodeStaging||
    id->slot>=(unsigned)cod1NodeWorldCount||id->epoch!=cod1NodeWorldEpoch)return 0;
 r=cod1NodeWorldRows+id->slot;
 return r->active&&!r->isActor&&(r->flags&0x1000u)&&r->ref.slot==id->slot&&
    r->ref.generation==id->generation&&r->ref.epoch==id->epoch;
}
static int Cod1PlacementShared(const C1SpawnTraceRow*r,const entityShared_t*actual){
 entityShared_t expected;
 if(!cod1PlacementReceipt||!(r->flags&0x1000u))return !memcmp(&r->shared,actual,sizeof(*actual));
 if(!Cod1PlacementMasked(&r->ref))return 0;
 expected=r->shared;expected.contents=0;
 return !memcmp(&expected,actual,sizeof(expected));
}
static int Cod1PlacementRestore(void){
 int i,valid=1;
 if(!cod1PlacementReceipt)return 1;
 /* No calls to the engine during rollback. Retirement of the world never
  * grants the old snapshot access to a fresh map or reused generation. */
 for(i=0;i<cod1NodeWorldCount;i++){
  const C1SpawnTraceRow*r=cod1NodeWorldRows+i;cod1ActorPathView_t actor;
  if(!r->active||r->isActor||r->isReserve||r->isHelper)continue;
  if(!G_Cod1EntitySameAllocation(&r->ref)||G_Cod1ActorPathRead(&r->ref,&actor)){
   valid=0;continue;
  }
  g_entities[i].r.contents=r->shared.contents;
 }
 if(cod1PathWorldPhase==C1_NODE_PLACING)cod1PathWorldPhase=0;
 else valid=0;
 cod1PlacementReceipt=0;return valid;
}
static int Cod1NodeOutputPrivate(const void*out,size_t bytes){
 return Cod1PathEntityOverlap(out,bytes)||
  Cod1PathWorldOverlap(out,bytes,g_entities,sizeof(g_entities))||
  Cod1PathWorldOverlap(out,bytes,cod1NodeWorldRows,sizeof(cod1NodeWorldRows))||
  Cod1PathWorldOverlap(out,bytes,&cod1NodeWorldReceipt,sizeof(cod1NodeWorldReceipt))||
  Cod1PathWorldOverlap(out,bytes,&cod1NodeWorldSerial,sizeof(cod1NodeWorldSerial))||
  Cod1PathWorldOverlap(out,bytes,&cod1NodeWorldEpoch,sizeof(cod1NodeWorldEpoch))||
  Cod1PathWorldOverlap(out,bytes,&cod1NodeWorldCount,sizeof(cod1NodeWorldCount))||
  Cod1PathWorldOverlap(out,bytes,&cod1NodeWorldTime,sizeof(cod1NodeWorldTime))||
  Cod1PathWorldOverlap(out,bytes,&cod1NodeStaging,sizeof(cod1NodeStaging))||
  Cod1PathWorldOverlap(out,bytes,&cod1PlacementReceipt,sizeof(cod1PlacementReceipt))||
  Cod1PathWorldOverlap(out,bytes,&cod1PathWorldPhase,sizeof(cod1PathWorldPhase));
}
static void Cod1PathNodeWorldReset(void){
 (void)Cod1PlacementRestore();cod1NodeStaging=0;
 cod1NodeWorldReceipt=0;cod1NodeWorldEpoch=0;cod1NodeWorldCount=0;
 memset(cod1NodeWorldRows,0,sizeof(cod1NodeWorldRows));
}
void G_Cod1PathNodeWorldEnd(uint64_t receipt){
 if(receipt&&receipt==cod1NodeWorldReceipt)Cod1PathNodeWorldReset();
}
static int Cod1PathNodeWorldCurrentImpl(uint64_t receipt){
 if(!receipt||receipt!=cod1NodeWorldReceipt)return 0;
 if(cod1NodeWorldEpoch!=G_Cod1EntityMapEpoch()||cod1NodeWorldCount!=level.num_entities||
    cod1NodeWorldTime!=level.time||!Cod1OptReady(0x00820011u,
    cod1PlacementReceipt?C1_NODE_MASKED:cod1NodeStaging?C1_NODE_NORMAL:1,C1_PATH_PLACEMENT,cod1NodeWorldRows)||
    receipt!=cod1NodeWorldReceipt||cod1NodeWorldEpoch!=G_Cod1EntityMapEpoch()||
    cod1NodeWorldCount!=level.num_entities||cod1NodeWorldTime!=level.time)goto stale;
 return 1;
stale:Cod1PathNodeWorldReset();return 0;
}
int G_Cod1PathNodeWorldCurrent(uint64_t receipt){
 unsigned start;int result;
 if(!cod1OptNav.active)return Cod1PathNodeWorldCurrentImpl(receipt);
 start=Cod1OptNavNow();cod1OptNav.worldCalls++;
 result=Cod1PathNodeWorldCurrentImpl(receipt);Cod1OptNavAdd(&cod1OptNav.worldMs,start);return result;
}
static int Cod1NodeWorldCapture(uint64_t*out,int stage){
 int i;
 if(!out||Cod1NodeOutputPrivate(out,sizeof(*out))||cod1NodeWorldReceipt||cod1PlacementReceipt||
    cod1SpawnTraceBusy||cod1NodeWorldSerial==UINT64_MAX||
    !Cod1OptReady(0x00820011u,stage?C1_NODE_NORMAL:1,C1_PATH_READY,NULL)||cod1NodeWorldReceipt||cod1PlacementReceipt)return 0;
 cod1NodeStaging=stage;
 cod1NodeWorldEpoch=G_Cod1EntityMapEpoch();cod1NodeWorldCount=level.num_entities;cod1NodeWorldTime=level.time;
 memset(cod1NodeWorldRows,0,sizeof(cod1NodeWorldRows));
 for(i=0;i<cod1NodeWorldCount;i++)
  if(!Cod1PathWorldRow(i,0x00820011u,stage?C1_NODE_NORMAL:1,C1_PATH_CAPTURE,cod1NodeWorldRows+i))goto fail;
 cod1NodeWorldReceipt=++cod1NodeWorldSerial;
 if(!G_Cod1PathNodeWorldCurrent(cod1NodeWorldReceipt))return 0;
 *out=cod1NodeWorldReceipt;return 1;
fail:Cod1PathNodeWorldReset();return 0;
}
int G_Cod1PathNodeWorldBegin(uint64_t*out){
 return Cod1NodeWorldCapture(out,0);
}
static int Cod1PlacementFence(uint64_t receipt,int enter){
 int i;
 if(!receipt||receipt!=cod1NodeWorldReceipt||!cod1NodeStaging||cod1SpawnTraceBusy)return 0;
 if(enter){
  if(cod1PathWorldPhase||cod1PlacementReceipt||!Cod1PathNodeWorldCurrentImpl(receipt))return 0;
  cod1PathWorldPhase=C1_NODE_PLACING;cod1PlacementReceipt=receipt;
  for(i=0;i<cod1NodeWorldCount;i++){
   const C1SpawnTraceRow*r=cod1NodeWorldRows+i;
   if(r->active&&(r->flags&0x1000u))g_entities[i].r.contents=0;
  }
 }else{
  if(cod1PlacementReceipt!=receipt||cod1PathWorldPhase!=C1_NODE_PLACING)return 0;
  if(!Cod1PathNodeWorldCurrentImpl(receipt))return 0;
  if(!Cod1PlacementRestore()){Cod1PathNodeWorldReset();return 0;}
 }
 return Cod1PathNodeWorldCurrentImpl(receipt);
}
static int Cod1PlacementIdentity(uint64_t receipt){
 return receipt&&receipt==cod1PlacementReceipt&&receipt==cod1NodeWorldReceipt&&
    cod1NodeStaging&&cod1PathWorldPhase==C1_NODE_PLACING&&!level.spawning&&!level.restarted&&
    cod1NodeWorldTime==level.time&&cod1NodeWorldCount==level.num_entities&&
    cod1NodeWorldEpoch==G_Cod1EntityMapEpoch();
}
static int Cod1PlacementTrace(uint64_t receipt,const cod1SpatialTraceQuery_t*input,trace_t*out){
 trace_t result;
 if(!receipt||receipt!=cod1PlacementReceipt||receipt!=cod1NodeWorldReceipt||
    cod1SpawnTraceBusy||!out||Cod1NodeOutputPrivate(out,sizeof(*out))||!Cod1NodeHull(input))return 0;
 if(!Cod1PlacementIdentity(receipt)||!Cod1PathQueryTrace(input,&result,0x00820011u,C1_NODE_MASKED)||
    !Cod1PlacementIdentity(receipt)){
  if(receipt==cod1NodeWorldReceipt)Cod1PathNodeWorldReset();
  return 0;
 }
 *out=result;return 1;
}
/* Separate typed path-flag proof, intentionally not G_Cod1PathEntityRead:
 * widening that general API would also widen geometry/bracket callers.
 * Original23A20/233D0 OR8000, deferred22630 and unmounted22960 preserve
 * path bits from proved map birth. Original6B180 preserves flags134 entirely.
 * Retained exact initial-current owners fence every admitted lifecycle. */
static int Cod1PathNodeOwnerFlags(const C1SpawnTraceRow*r,uint32_t*out){
 if(r->isTurret||r->isSpawner){
  const C1PathEntityRecord*p=cod1PathEntities+r->ref.slot;
  if(r->isTurret?r->isSpawner||!Cod1PathEntityTurretCurrent(&r->ref):!Cod1PathEntitySpawnerCurrent(&r->ref))return 0;
  if(p->flags||p->nativeContents!=(r->isTurret?0x00200004u:0u))return 0;
  *out=p->flags;return 1;
 }
 return G_Cod1PathEntityRead(&r->ref,out);
}
int G_Cod1PathNodeOwners(uint64_t receipt,cod1PathNodeOwners_t*out){
 cod1PathNodeOwners_t value;unsigned i;
 if(!out||cod1PlacementReceipt||Cod1NodeOutputPrivate(out,sizeof(*out)))return 0;
 if(!G_Cod1PathNodeWorldCurrent(receipt))return 0;
 memset(&value,0,sizeof(value));value.count=(unsigned)cod1NodeWorldCount;value.time=cod1NodeWorldTime;
 for(i=0;i<value.count;i++){
  const C1SpawnTraceRow*r=cod1NodeWorldRows+i;cod1PathNodeOwner_t*p=value.rows+i;
  if(!r->active)continue;p->ref=r->ref;
  if(r->isReserve||r->isHelper){
   if(r->isReserve+r->isHelper!=1||r->isActor||r->isTurret||r->isSpawner)goto fail;
   p->adapter=1;continue;
  }
  if(!Cod1PathNodeOwnerFlags(r,&p->flags)||(p->flags&0x1000u))goto fail;
  p->active=1;
 }
 if(!G_Cod1PathNodeWorldCurrent(receipt))return 0;
 *out=value;return 1;
fail:Cod1PathNodeWorldReset();return 0;
}
#include "g_cod1_late_disconnect_world.inc"
#endif

#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
/* Only this GAME composition has the audited entity/owner readers and
 * the non-reentrant model import. Standalone providers cannot lend bytes. */
#if defined(C1WM_NAVIGATION_READ) && defined(COD1_MODEL_READ_API)
#define C1NW_PRIVATE_SPAN 1
#endif
#include "g_cod1_navigation_world.inc"
#undef C1NW_PRIVATE_SPAN
#endif
