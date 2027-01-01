/* GAME 3D2A0. The muzzle test is a short point trace from tag_barrel
 * to tag_flash. Only a clear muzzle permits a second, locational ray
 * starting at the player's eye. Neither trace applies bullet damage. */
#include "../bg_cod1_bullet_priority14.h"

/* The vehicle pass precedes the map Actor clock. Lend its live driver
 * only to the synchronous eye trace, never to the muzzle or a notify. */
static GscVehicleDriveLease *gscVehicleAimTrace;

static int GscVehicleGunTrace(const trace_t *tr,int pass){
    return isfinite(tr->fraction)&&tr->fraction>=0&&tr->fraction<=1&&
        (unsigned)tr->entityNum<MAX_GENTITIES&&(unsigned)tr->allsolid<2&&
        (unsigned)tr->startsolid<2&&C1APVec(tr->endpos)&&C1APVec(tr->plane.normal)&&
        (tr->fraction==1||tr->entityNum!=pass);
}
static int GscVehicleGunRay(const GscVehicleDriverSample *p,float eye[3],float end[3]){
    unsigned char env[108];uint32_t mx,nearest=0x1f80;unsigned short cw=0x027f;
    float basis[3][3];
    unsigned i;
    if(!C1APVec(p->origin)||!isfinite(p->height)||!isfinite(p->lean)||fabs(p->lean)>1||
       !C1APVec(p->angles)||fabs(p->angles[0])>360000||
       fabs(p->angles[1])>360000||fabs(p->angles[2])>360000)return 0;
    __asm fnsave env
    __asm stmxcsr mx
    __asm fldcw cw
    __asm ldmxcsr nearest
    C1VF14_Basis(p->angles,basis[0],basis[1],basis[2]);
    memcpy(eye,p->origin,12);
    eye[2]=(float)((double)eye[2]+p->height);
    COD1_LeanOffset(eye,p->angles[1],p->lean,16,20);
    for(i=0;i<3;i++)end[i]=(float)((double)basis[0][i]*10240+eye[i]);
    __asm ldmxcsr mx
    __asm frstor env
    return C1APVec(eye)&&C1APVec(end);
}
static int GscVehicleDriverWeapon(GscVehicleDriveLease *drive,GscVehicleNotify notify,void *context){
    GscVehicleMethodLease *l=drive->frame;
    GscVehicleRow *r=l->row;
    C1V14Record *v=&r->record;
    float eye[3],end[3];
    cod1SpatialTraceQuery_t muzzle={0},input;
    trace_t tr={0};
    cod1LocationTraceRequest_t ray,sent;
    cod1LocationTraceResult_t hit={0};
    if(r->mode!=2||r->firstThink||!GscVehicleMethodCurrent(l))return 0;
    if(r->driver.epoch&&(!GscVehicleDriverSampleRead(&l->expected,&drive->sample)||
       drive->sample.health<=0))return 0;
    memset(&r->target,0,sizeof(r->target));
    v->targetActive=0;v->targetEntity=2047;
    memset(v->values190+3,0,3*sizeof(float));
    l->expected=*r;
    if(!r->driver.epoch||!r->weaponItem||r->driverBlocked)return GscVehicleDriveCurrent(drive);
    if(v->fireTime>0)v->fireTime-=50;
    else if((drive->sample.command.buttons&BUTTON_ATTACK)&&
            (!GscVehicleFrameNote(l,notify,context,"turret_fire")||!GscVehicleDriveCurrent(drive)))return 0;
    v->targetActive=1;
    l->expected=*r;
    muzzle.version=COD1_SPATIAL_VERSION;muzzle.bytes=sizeof(muzzle);
    muzzle.passEntity[0]=(int)r->owner.slot;muzzle.passEntity[1]=ENTITYNUM_NONE;
    muzzle.contentsMask=g_entities[r->owner.slot].clipmask;
    if(!GscVehicleTagPoint(l,C1VT14_FLASH,muzzle.end)||!GscVehicleDriveCurrent(drive)||
       !GscVehicleTagPoint(l,C1VT14_BARREL,muzzle.start)||!GscVehicleDriveCurrent(drive)||
       !GscVehicleGunRay(&drive->sample,eye,end))return 0;
    memcpy(v->values190,end,12);l->expected=*r;
    input=muzzle;
    if(trap_Cod1SpatialPointTrace(&input,&tr)!=COD1_SPATIAL_OK||memcmp(&muzzle,&input,sizeof(input))||
       !GscVehicleDriveCurrent(drive)||!GscVehicleGunTrace(&tr,muzzle.passEntity[0]))return 0;
    if(tr.fraction!=1)v->aimCorrection=1;
    else{
        int status;
        if(gscVehicleAimTrace)return 0;
        C1B14TraceRequest(&ray,(int)r->driver.slot,0,eye,end);
        ray.mask=UINT32_C(0x0280e091);sent=ray;
        gscVehicleAimTrace=drive;
        status=trap_Cod1LocationTrace(&sent,&hit);
        gscVehicleAimTrace=NULL;
        if(status!=COD1_SPATIAL_OK||memcmp(&ray,&sent,sizeof(sent))||
           !GscVehicleDriveCurrent(drive)||hit.version!=COD1_LOCATION_TRACE_VERSION||
           hit.bytes!=sizeof(hit)||!GscVehicleGunTrace(&hit.trace,ray.owner))return 0;
        if(hit.trace.fraction<1)memcpy(v->values190,hit.trace.endpos,12);
    }
    l->expected=*r;
    return GscVehicleDriveCurrent(drive);
}
