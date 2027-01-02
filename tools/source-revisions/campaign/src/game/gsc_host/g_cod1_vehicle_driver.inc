/* Driver command and the trace-33 adapter. Both operate on the staged
 * frame. No player state is published from a collision callback. */
#include "../bg_cod1_vehicle_move14.h"
#include "../bg_cod1_lean.h"
#include "../g_cod1_mesh_contact.h"

typedef struct {
    cod1PlayerLifetime_t life;
    usercmd_t command;
    float angles[3],origin[3],height,lean;
    int health;
} GscVehicleDriverSample;
typedef struct {
    GscVehicleMethodLease *frame;
    GscVehicleDriverSample sample;
} GscVehicleDriveLease;

static uint64_t GscVehicleSeatEdge(const GscVehicleRow *r,const GscEntityRef *driver){
    GscTreeModel model={0};
    model.key=GscVehicleKey(r);
    model.revision=r->treeRevision;
    model.topology=r->topology.topologySerial;
    return G_Cod1VehicleSeatBinding(driver,&r->owner,&model,r->record.tags[C1VT14_PLAYER]);
}
static int GscVehicleDriverLife(const GscVehicleRow *r,cod1PlayerLifetime_t *life){
    const GscEntityRef *q=&r->driver;
    if(r->mode!=2||!r->driverBinding||!r->driverLife||!q->epoch||q->slot>=MAX_CLIENTS||
       !GscVehicleDriverCurrent(r,g_entities+r->owner.slot)||
       !G_Cod1PlayerLifetimeRead(q,life)||life->completion!=r->driverLife||
       !GscVehicleRef(&life->entity,q)||GscVehicleSeatEdge(r,q)!=r->driverBinding)return 0;
    return 1;
}
/* The actor of a useBy can respawn or relink without changing its entity
 * number. Check both identities on public reads and at volley boundaries.
 * Bind and detach deliberately pass through a partial edge in between. */
static int GscVehicleSeatProof(const GscVehicleRow *r,uint64_t *life,uint64_t *binding){
    cod1PlayerLifetime_t current;
    if(r->driver.epoch){
        if(!GscVehicleDriverLife(r,&current))return 0;
    }else if(r->driverBinding||r->driverLife)return 0;
    if(life)*life=r->driverLife;
    if(binding)*binding=r->driverBinding;
    return 1;
}
/* This receipt validates the reload reader only. The seat stays empty
 * for getVehicleOwner, movement, firing and protection from damage. */
static int GscVehicleReloadDriver(const GscVehicleRow*r,int health,GscEntityRef*out,uint64_t*life){
    cod1PlayerLifetime_t current;
    const GscEntityRef*d=&r->ejectedDriver;
    if(health>0||r->mode!=2||r->driver.epoch||r->driverLife||r->driverBinding||
       !r->ejectedLife||d->epoch!=r->owner.epoch||d->slot>=MAX_CLIENTS||!d->generation||
       g_entities[d->slot].r.ownerNum!=ENTITYNUM_NONE||
       !G_Cod1PlayerLifetimeRead(d,&current)||current.completion!=r->ejectedLife)return 0;
    *out=*d;*life=current.completion;
    return 1;
}
static int GscVehicleDriverSampleRead(const GscVehicleRow *r,GscVehicleDriverSample *sample){
    const gentity_t *p;
    const GscEntityRef *q=&r->driver;
    if(!GscVehicleDriverLife(r,&sample->life))return 0;
    p=g_entities+q->slot;
    sample->health=p->health;
    sample->command=p->client->pers.cmd;
    memcpy(sample->angles,p->client->ps.viewangles,12);
    memcpy(sample->origin,p->r.currentOrigin,12);
    sample->height=BG_Cod1LeanEyeHeight(&p->client->ps);
    sample->lean=p->client->ps.leanf;
    return C1APVec(sample->angles)&&C1APVec(sample->origin)&&isfinite(sample->height)&&
        isfinite(sample->lean)&&(BG_Cod1LeanActive(&p->client->ps)?fabs(sample->lean)<=1:sample->lean==0);
}
static int GscVehicleDriveCurrent(GscVehicleDriveLease *l){
    GscVehicleDriverSample sample={0};
    if(!GscVehicleMethodCurrent(l->frame))return 0;
    return !l->frame->expected.driver.epoch||
        (GscVehicleDriverSampleRead(&l->frame->expected,&sample)&&
         !memcmp(&l->sample,&sample,sizeof(sample)));
}
static int GscVehicleCapsule(void *user,const float *start,const float *end,
                             const float *mins,const float *maxs,int pass,uint32_t mask,C1APTrace *out){
    GscVehicleDriveLease *l=user;
    cod1SpatialTraceQuery_t q={0},sent;
    trace_t t={0};
    if(!GscVehicleDriveCurrent(l)||pass!=(int)l->frame->expected.owner.slot||
       (unsigned)g_entities[pass].clipmask!=mask)return 0;
    q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
    q.contentsMask=mask;q.passEntity[0]=pass;q.passEntity[1]=ENTITYNUM_NONE;
    memcpy(q.start,start,12);memcpy(q.end,end,12);
    memcpy(q.mins,mins,12);memcpy(q.maxs,maxs,12);
    sent=q;
    if(trap_Cod1SpatialCapsuleTrace(&sent,&t)!=COD1_SPATIAL_OK||memcmp(&q,&sent,sizeof(q))||
       !GscVehicleDriveCurrent(l)||(unsigned)t.entityNum>=MAX_GENTITIES||
       (unsigned)t.allsolid>1||(unsigned)t.startsolid>1)return 0;
    /* A V59 edge may return an inset just behind the start of the
     * sweep. Keep its endpoint and plane, as in Actor movement. No
     * time elapses on this contact. A solid overlap is not an inset. */
    if(t.fraction<0){
        if((t.entityNum!=ENTITYNUM_WORLD&&!G_Cod1InlineMeshContact(&t,mask))||
           t.allsolid||!(t.contents&mask)||!isfinite(t.plane.dist)||
           !C1WorldMeshInset(t.fraction,t.plane.normal)||!C1APVec(t.endpos)||
           !C1APVec(t.plane.normal))return 0;
        t.fraction=0;
    }
    out->fraction=t.fraction;
    memcpy(out->end,t.endpos,12);memcpy(out->normal,t.plane.normal,12);
    out->startsolid=(uint8_t)t.startsolid;out->allsolid=(uint8_t)t.allsolid;
    out->entity=(uint16_t)(t.entityNum==ENTITYNUM_NONE?2047:t.entityNum==ENTITYNUM_WORLD?2046:t.entityNum);
    out->surface=t.surfaceFlags;out->contents=t.contents;
    return 1;
}
/* 3F700 selects 3D630 before 3BF50. An empty vehicle left in mode two
 * continues to decelerate with a neutral command. Artillery skips movement. */
static int GscVehicleDriveFrame(GscVehicleMethodLease *l,C1V14Record *v,C1VC14Result *result){
    const GscVehicleRow *r=&l->expected;
    GscVehicleDriveLease drive={0};
    C1VD14Input input={0};
    C1VD14Motion motion;
    const C1V14Definition *d;
    if(!GscVehicleMethodCurrent(l)||r->mode!=2||r->firstThink||
       (unsigned)v->definition>=gscVehicleBank.count||v->definition!=r->record.definition||
       (unsigned)v->definition>=C1V14_DEFINITIONS||v->entity!=(int)r->owner.slot)return 0;
    drive.frame=l;
    if(r->driver.epoch){
        if(!GscVehicleDriverSampleRead(r,&drive.sample)||drive.sample.health<=0)return 0;
        if(!r->driverBlocked){
            input.forward=drive.sample.command.forwardmove;
            input.right=drive.sample.command.rightmove;
            input.up=drive.sample.command.upmove;
            input.viewYaw=drive.sample.angles[1];
        }
    }else if(r->driverLife||r->driverBinding||r->driverBlocked)return 0;
    d=gscVehicleBank.definitions+v->definition;
    if(d->type==4)return GscVehicleDriveCurrent(&drive);
    if(!C1VD14_Begin(d,v,&input,&motion)||
       (motion.moving&&!C1VD14_Move(v,GscVehicleCapsule,&drive,g_entities[v->entity].clipmask))||
       !C1VD14_Finish(&motion,v,&result->speed)||!GscVehicleDriveCurrent(&drive))return 0;
    l->row->driverFollow=motion.follow;
    l->expected.driverFollow=motion.follow;
    return 1;
}
