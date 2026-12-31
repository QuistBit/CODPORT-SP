#include "../bg_cod1_vehicle_launch14.h"
#include "../bg_cod1_vehicle_flash.h"
#include "g_cod1_bullet_brush.h"
/* 32090 and 40750 share the 48BD0 ray. World takes an explicit
 * start and destination. Vehicles fire along each resolved flash
 * and emit a single weapon event in the caller after the volley. */
typedef struct {
    cod1WorldShot_t caller;
    uint32_t revision,seed;
    const cwDef_t *weapon;
    int index,inventory,vehicle;
    uint64_t epoch;
} C1WorldRay;

static int WorldRayCurrent(void *opaque){
    C1WorldRay *r=opaque;
    const cod1ActorRegisteredWeaponRow_t *row;
    if(r->caller.current(r->caller.user)!=1||!r->revision||r->revision!=CW_RegistryRevision()||
       r->epoch!=cod1EntityEpoch||cod1TurretShotBusyEpoch||
       !(r->vehicle?G_Cod1EntitySameAllocation(&r->caller.request->vehicle):DamageSourceWorldCurrent(r->epoch))||
       r->seed!=cod1TurretShotRandom.crt||r->index<0||r->index>=CW_MAX_DEFS||
       !r->weapon||CW_Get(r->index)!=r->weapon||cod1ActorWeaponFieldsBusy||
       cod1ActorWeaponFieldsEpoch!=r->epoch||cod1ActorWeaponFields.receipt!=r->revision||
       !cod1ActorWeaponFields.current||cod1ActorWeaponFields.table.rowCount>COD1_ACTOR_REGISTERED_WEAPONS_MAX||
       (unsigned)r->index+1>=cod1ActorWeaponFields.table.rowCount)return 0;
    row=cod1ActorWeaponFields.table.rows+r->index+1;
    return row->definitionPresent&&row->namePresent&&memchr(row->name,0,sizeof(row->name))&&
        row->resourceReceipt==r->weapon->hash&&ActorWeaponTextEqual(row->name,r->vehicle?r->weapon->name:r->caller.request->weapon);
}
static int WorldRayDraw(void *opaque,uint32_t *draw){
#if defined(_MSC_VER) && defined(_M_IX86)
    C1WorldRay *r=opaque;
    if(!draw||!WorldRayCurrent(r))return 0;
    *draw=C1TB_Draw(&cod1TurretShotRandom.crt);
    r->seed=cod1TurretShotRandom.crt;
    return 1;
#else
    (void)opaque;(void)draw;return 0;
#endif
}
/* 43F4A is the same CRT stream as the muzzle. Outside the VM ray
 * transaction no local seed is borrowed by the segment. */
int G_Cod1MapTriggerRandom(uint32_t *draw){
#if defined(_MSC_VER) && defined(_M_IX86)
    if(!draw||!cod1EntityEpoch||level.spawning||level.restarted||cod1TurretShotBusyEpoch)return 0;
    *draw=C1TB_Draw(&cod1TurretShotRandom.crt);
    return 1;
#else
    (void)draw;return 0;
#endif
}
/* The native caller emits the weapon event only after the backend.
 * Index+1 is the exact registered CW row and can name a non-inventory
 * weapon. Never replace one script weapon by a similar player rifle. */
static int WorldRayEvent(const cod1WorldShot_t *shot,const C1WorldRay *r,const trace_t *trace,
                         const cod1LocationTraceRequest_t *ray,int rifle,const C1BulletBrush *brush){
    GscEntityRef ref={0};
    gentity_t *e;
    if(!C1WSPost(shot,SH_CHECK,NULL,0))return 0;
    e=TurretShotAllocate(trace?trace->endpos:shot->request->start,&ref);
    if(!e||!C1WSPost(shot,SH_CHECK,NULL,0)||ref.slot>=ENTITYNUM_WORLD||
       !G_Cod1EntitySameAllocation(&ref)||e!=g_entities+ref.slot||
       (brush&&!BulletBrushCurrent(brush)))goto fail;
    if(trace){
        e->s.eType=ET_EVENTS+EV_BULLET_HIT_WALL;
        CI_WriteEvent(&e->s,trace,trace->endpos,ray->start,ray->end,r->inventory,rifle);
        if(brush)BulletBrushEvent(&e->s,brush);
    }else{
        e->s.eType=ET_EVENTS+EV_FIRE_WEAPON;
        e->s.clientNum=ENTITYNUM_WORLD;
        e->s.weapon=r->inventory;e->s.eventParm=r->index+1;
    }
    e->s.otherEntityNum=r->vehicle?(int)shot->request->vehicle.slot:ENTITYNUM_WORLD;
    e->r.svFlags&=~SVF_NOCLIENT;
    trap_LinkEntity(e);
    return C1WSPost(shot,SH_CHECK,NULL,0)&&G_Cod1EntitySameAllocation(&ref);
fail:
    TurretShotDrop(&ref);return 0;
}
/* One event follows the complete volley, even for the paired barrels.
 * The shot record is still borrowed. Do not spend another CRT draw. */
int G_Cod1VehicleFireEvent(const cod1WorldShot_t *input,int item,int event,
                           const C1VFire14Muzzle *m,int count){
    const GscShotRequest *q;
    C1WorldRay r={0};
    cod1WorldShot_t shot;
    C1VFire14Muzzle flash[2]={0},reply[2];
    GscEntityRef ref={0};
    gentity_t *e;
    if(!m||!event||!C1VO14_Word(item,event)||count!=(event==0x9f?1:2)||item>CW_MAX_DEFS)return 0;
    memcpy(flash,m,count*sizeof(*m));
    if(!C1VO14_FlashValid(flash)||(count==2&&!C1VO14_FlashValid(flash+1))||
       !C1WSPost(input,SH_CHECK,NULL,0))return 0;
    q=input->request;
    if(!q->program||q->valid_vectors||q->weapon[0]||!q->epoch||q->now_ms!=level.time||
       q->vehicle.epoch!=q->epoch||!q->vehicle.slot||q->vehicle.slot>=ENTITYNUM_WORLD||
       !q->vehicle.generation)return 0;
    r.vehicle=1;r.caller=*input;r.epoch=q->epoch;r.revision=CW_RegistryRevision();
    r.seed=cod1TurretShotRandom.crt;r.index=item-1;r.weapon=CW_Get(r.index);
    shot=*input;shot.current=WorldRayCurrent;shot.user=&r;shot.draw=NULL;
    if(!WorldRayCurrent(&r)||cod1ActorWeaponFields.current(r.revision)!=1||
       !C1WSPost(&shot,SH_CHECK,NULL,0)||
       (strcmp(CW_String(r.weapon,"weaponType"),"bullet")&&
        strcmp(CW_String(r.weapon,"weaponType"),"projectile")))return 0;
    e=TurretShotAllocate(flash[0].origin,&ref);
    if(!e||!C1WSPost(&shot,SH_CHECK,NULL,0)||ref.slot>=ENTITYNUM_WORLD||
       !G_Cod1EntitySameAllocation(&ref)||e!=g_entities+ref.slot||
       !C1VO14_WriteFlash(&e->s,q->vehicle.slot,item,event,flash,count))goto fail;
    e->r.svFlags&=~SVF_NOCLIENT;
    trap_LinkEntity(e);
    if(C1WSPost(&shot,SH_CHECK,NULL,0)&&G_Cod1EntitySameAllocation(&ref)&&
       e->s.number==(int)ref.slot&&e->s.otherEntityNum==(int)q->vehicle.slot&&
       e->s.time2==C1VO14_Word(item,event)&&C1VO14_ReadFlash(&e->s,reply)==count&&
       !memcmp(reply,flash,count*sizeof(*m))&&!memcmp(m,flash,count*sizeof(*m)))return 1;
fail:
    TurretShotDrop(&ref);return 0;
}

static int WorldRayVehicle(const cod1WorldShot_t *shot,const GscEntityRef *ref,int damage){
    cod1VehicleBullet_t hull,after;
    if(!G_Cod1VehicleBulletRead(ref,damage,&hull)||!C1WSPost(shot,SH_CHECK,NULL,0)||
       !G_Cod1VehicleBulletCurrent(&hull))return 0;
    if(!hull.damage)return 1;
    g_entities[ref->slot].health=hull.after;
    if(!G_Cod1VehicleBulletRead(ref,damage,&after)||after.serial!=hull.serial||
       after.topology!=hull.topology||after.before!=hull.after||
       !C1WSPost(shot,SH_DAMAGE,ref,hull.damage)||!G_Cod1VehicleBulletCurrent(&after))return 0;
    return hull.after>0||(C1WSPost(shot,SH_DEATH,ref,0)&&G_Cod1VehicleBulletCurrent(&after)&&
        G_Cod1VehicleAfterDeath(ref)&&G_Cod1VehicleBulletCurrent(&after));
}
static int WorldRayPlayer(const cod1WorldShot_t *shot,const float *point,
                          const float *dir,int damage,int *inside){
    C1ActorBulletContact v={0};float offset[3],width;
    if(!ActorPlayerContactCapture(shot->request->epoch,&v,0))return 0;
    for(int k=0;k<3;k++)offset[k]=(float)((double)point[k]-v.before.origin[k]);
    *inside=C1AB14_PlayerWidth(dir,offset,&width);
    if(*inside<0)return 0;
    if(!*inside)return ActorBulletContactCurrent(&v);
    return ActorPlayerContactDamage(&v,dir,damage)&&ActorWorldPlayerCommit(shot,&v);
}
static int WorldRayTrace(const cod1WorldShot_t *shot,C1WorldRay *r,
                         const float *start,const float *dir,const float *end,int rifle,int damage){
    cod1LocationTraceRequest_t ray;
    /* The paired SV pass list holds allocated owners only. WORLD has no
     * allocated body to exclude. Each continuation excludes its actual hit. */
    int owner=r->vehicle?(int)shot->request->vehicle.slot:ENTITYNUM_NONE;
    C1BulletWindows windows={0};
    C1B14TraceRequest(&ray,owner,rifle,start,end);
    for(int depth=0;depth<=12;depth++){
        cod1LocationTraceRequest_t input=ray;
        cod1LocationTraceResult_t hit={0};
        const trace_t *t=&hit.trace;
        GscEntityRef ref;
        C1BulletBrush brush={0};
        int struck=1;
        if(trap_Cod1LocationTrace(&input,&hit)!=COD1_SPATIAL_OK||
           memcmp(&input,&ray,sizeof(input))||!C1WSPost(shot,SH_CHECK,NULL,0)||
           !BulletWindowsCurrent(&windows)||!ActorBulletLocation(&ray,&hit))return 0;
        if(hit.part.kind&&(t->fraction==1||t->entityNum>=level.num_entities||
           t->entityNum==ray.owner||hit.part.actor.slot!=(unsigned)t->entityNum||
           (hit.part.kind!=COD1_LOCATION_BOX&&hit.part.kind!=COD1_LOCATION_SURFACE)))return 0;
        if(t->fraction<1&&t->entityNum!=ENTITYNUM_WORLD&&
           (t->entityNum>=level.num_entities||t->entityNum==ray.owner||
            !G_Cod1EntityCapture(g_entities+t->entityNum,&ref)))return 0;
        if(t->contents&0x10){
            if(!BulletWindowEnter(&windows,&ref,&ray,&hit))return 0;
        }else if(!hit.part.kind&&t->fraction<1&&t->entityNum>0&&t->entityNum<ENTITYNUM_WORLD&&
           (R200BrushShape(g_entities+t->entityNum)||C1SM_DroneShape(g_entities+t->entityNum))&&
           !BulletBrushRead(&brush,&ref,&hit,ray.mask))return 0;
        /* 44170 is per segment, including a miss. Damage notification
         * precedes threshold checks and the impact on the blocking body. */
        if(!G_Cod1WorldShotTriggers(shot,ray.start,t->endpos,damage,rifle)||
           !C1WSPost(shot,SH_CHECK,NULL,0)||!BulletWindowsCurrent(&windows))return 0;
        if(t->fraction==1)return 1;
        if(t->entityNum==ENTITYNUM_WORLD)return WorldRayEvent(shot,r,t,&ray,rifle,NULL);
        if(!G_Cod1EntitySameAllocation(&ref))return 0;
        if(t->contents&0x10){
            struck=0;
        }else if(hit.part.kind){
            if(!ActorDirectHit(NULL,shot,&hit,dir,damage))return 0;
        }else if(!t->entityNum){
            if(!WorldRayPlayer(shot,t->endpos,dir,damage,&struck))return 0;
        }else{
            if(brush.owner.epoch)return BulletBrushCurrent(&brush)&&WorldRayEvent(shot,r,t,&ray,rifle,&brush);
            return WorldRayVehicle(shot,&ref,damage)&&WorldRayEvent(shot,r,t,&ray,rifle,NULL);
        }
        if(struck&&(!rifle||(damage/=2)<=0))return 1;
        if(!G_Cod1EntitySameAllocation(&ref)||!C1WSPost(shot,SH_CHECK,NULL,0))return 0;
        ray.owner=t->entityNum;
        memcpy(ray.start,t->endpos,sizeof(ray.start));
    }
    /* 48BD0 ignores the recursive entry above depth 12. */
    return 1;
}
static int WorldRayError(char *error,size_t cap,const char *reason){
    if(error&&cap)snprintf(error,cap,"%s",reason);
    return 0;
}
static int WorldRayFire(const cod1WorldShot_t *input,int item,const float axis[3][3],
                        const float *start,char *error,size_t cap){
    const GscShotRequest *q;
    C1WorldRay r={0};cod1WorldShot_t shot;
    float dir[3],end[3];
    /* Finite zero lateral axes make the zero-spread endpoint independent
     * of unspecified scratch data. The normal endpoint still takes its
     * two CRT draws. Never undo either draw after entering the backend. */
    const float zero[3]={0};
    const char *type;
    double amount;
    int rifle;
    if(!C1WSPost(input,SH_CHECK,NULL,0))return WorldRayError(error,cap,"shot activation expired");
    q=input->request;
    r.vehicle=axis!=NULL;
    if(r.vehicle){
        if(!start||item<=0||item>CW_MAX_DEFS||!q->program||q->valid_vectors||q->weapon[0]||
           !q->epoch||q->vehicle.epoch!=q->epoch||!q->vehicle.slot||q->vehicle.slot>=ENTITYNUM_WORLD||
           !q->vehicle.generation||!G_Cod1EntitySameAllocation(&q->vehicle))return 0;
        r.index=item-1;
        memcpy(dir,axis[0],sizeof(dir));
    }else{
        if(item||start||q->program||q->vehicle.epoch||q->vehicle.slot||q->vehicle.generation)return 0;
        if(!memchr(q->weapon,0,sizeof(q->weapon))||(r.index=CW_Find(q->weapon))<0)
            return WorldRayError(error,cap,"no current registered weapon");
        start=q->start;
    }
    r.caller=*input;r.epoch=q->epoch;r.revision=CW_RegistryRevision();r.seed=cod1TurretShotRandom.crt;
    shot=*input;shot.current=WorldRayCurrent;shot.user=&r;shot.draw=WorldRayDraw;
    if(!(r.weapon=CW_Get(r.index))||!WorldRayCurrent(&r)||
       cod1ActorWeaponFields.current(r.revision)!=1||!C1WSPost(&shot,SH_CHECK,NULL,0))
        return WorldRayError(error,cap,"no current registered weapon");
    if(!r.vehicle){
        if(q->valid_vectors!=1)return WorldRayError(error,cap,"expected start and destination vectors");
        for(int k=0;k<3;k++)dir[k]=(float)((double)q->destination[k]-q->start[k]);
        if(SDNormalize(dir)<0)return WorldRayError(error,cap,"non-finite shot direction");
    }
    type=CW_String(r.weapon,"weaponType");
    if(!strcmp(type,"grenade"))return WorldRayError(error,cap,"cannot fire a grenade");
    if(!strcmp(type,"projectile")){
        C1VFire14Muzzle flash;
        C1VFire14Rocket launch;
        double speed;
        if(!r.vehicle)return C1WSPost(&shot,SH_NO_SHOT,NULL,0);
        speed=CW_Number(r.weapon,"projectileSpeed");
        if(!(speed>=1&&speed<=INT_MAX)||(int)speed!=speed||!WorldRayCurrent(&r))return 0;
        memcpy(flash.origin,start,sizeof(flash.origin));
        memcpy(flash.axis,axis,sizeof(flash.axis));
        if(!C1VFire14_Launch(&flash,q->now_ms,(int)speed,&r.seed,&launch))return 0;
        cod1TurretShotRandom.crt=r.seed;
        return C1WSPost(&shot,SH_CHECK,NULL,0)&&G_Cod1VehicleProjectile(&shot,item,&launch)&&
               C1WSPost(&shot,SH_CHECK,NULL,0);
    }
    if(strcmp(type,"bullet"))return WorldRayError(error,cap,"unknown weapon type");
    amount=CW_Number(r.weapon,"damage");
    if(!CW_String(r.weapon,"damage")[0]||!(amount>=1&&amount<=INT_MAX)||(int)amount!=amount)
        return WorldRayError(error,cap,"invalid bullet damage");
    rifle=CW_Number(r.weapon,"rifleBullet")!=0;
    for(int wp=1;wp<WP_NUM_WEAPONS;wp++){
        if(CW_WeaponRoot(wp)==CW_FamilyRoot(r.index)){r.inventory=wp;break;}
    }
    if(!WorldRayCurrent(&r)||!C1TB_EndPoint(dir,axis?axis[1]:zero,axis?axis[2]:zero,start,0,&r.seed,end))
        return WorldRayError(error,cap,"bullet endpoint unavailable");
    cod1TurretShotRandom.crt=r.seed;
    if(!WorldRayTrace(&shot,&r,start,dir,end,rifle,(int)amount))
        return WorldRayError(error,cap,"physical shot or trigger delivery failed");
    if(r.vehicle)return C1WSPost(&shot,SH_CHECK,NULL,0);
    if(!WorldRayEvent(&shot,&r,NULL,NULL,rifle,NULL))
        return WorldRayError(error,cap,"source event could not be published");
    return C1WSPost(&shot,SH_DISCHARGE,NULL,0);
}
int G_Cod1WorldShotFire(const cod1WorldShot_t *input,char *error,size_t cap){
    return WorldRayFire(input,0,NULL,NULL,error,cap);
}
int G_Cod1VehicleBarrel(const cod1WorldShot_t *input,int item,const float axis[3][3],const float start[3]){
    return axis&&WorldRayFire(input,item,axis,start,NULL,0);
}
