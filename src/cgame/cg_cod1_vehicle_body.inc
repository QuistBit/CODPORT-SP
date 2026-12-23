/* CGAME 15B27..15C24. The vehicle's local pitch and roll are independent
 * of its interpolated hull. Cars with no body tag keep the normal model.
 * Only immutable skeletons and renderer handles are shared by vehicles. */
#include "../qcommon/cod1_vehicle_bone14.h"
typedef struct {
    char model[64];
    c1aw14Skeleton_t *skeleton;
    int body,changesBind,reported;
    qhandle_t handle;
} cgVehicleBody_t;
static cgVehicleBody_t cgVehicleBodies[MAX_MODELS];

static void CG_VehicleBodiesReset(void){
    int i;
    for(i=0;i<MAX_MODELS;i++) C1AW14_Free(cgVehicleBodies[i].skeleton);
    memset(cgVehicleBodies,0,sizeof(cgVehicleBodies));
}
static int CG_VehicleBodyLoad(cgVehicleBody_t *v,const char *path){
    char parts[128];
    xm14Model *m=malloc(sizeof(*m));
    unsigned i;
    int n,loaded=0;
    void *data=NULL;
    v->body=-1;
    if(!m)return 0;
    data=CGTA_Read(path,&n);
    if(!data||!XM14_Model(data,n,m)||!C1TAW_Name(m->lod[0]))goto done;
    free(data);
    snprintf(parts,sizeof(parts),"xmodelparts/%s",m->lod[0]);
    data=CGTA_Read(parts,&n);
    if(!data||!C1AW14_Decode(data,n,&v->skeleton))goto done;
    for(i=0;i<v->skeleton->source.boneCount;i++){
        if(!Q_stricmp(v->skeleton->source.boneName[i],"tag_body"))v->body=(int)i;
    }
    if(v->body>=0){
        const float *q=v->skeleton->bindQ[v->body];
        v->changesBind=q[0]!=0||q[1]!=0||q[2]!=0;
    }
    loaded=1;
done:
    free(data);free(m);
    return loaded;
}
static int CG_VehicleBodyAngles(const centity_t *cent,float *angles){
    const entityState_t *a=&cent->currentState,*b=&cent->nextState;
    int k,blend=cent->interpolate&&cg.nextSnap&&cg.nextSnap->serverTime>cg.snap->serverTime&&
        b->number==a->number&&b->modelindex==a->modelindex&&b->eType==a->eType&&
        b->density==a->density&&b->effect1Time==a->effect1Time&&
        b->effect2Time==a->effect2Time&&b->effect3Time==a->effect3Time;
    if(a->origin2[1]!=0||(blend&&b->origin2[1]!=0))return 0;
    angles[1]=0;
    for(k=0;k<3;k+=2){
        float from=a->origin2[k],to;
        if(!(from>=-3600&&from<=3600))return 0;
        if(!blend){angles[k]=from;continue;}
        to=b->origin2[k];
        if(!(to>=-3600&&to<=3600))return 0;
        /* 2FF40 stores each wrapped endpoint before interpolation. */
        if((double)to-from>180)to=(float)((double)to-360);
        if((double)to-from< -180)to=(float)((double)to+360);
        angles[k]=(float)((double)from+((double)to-from)*cg.frameInterpolation);
    }
    return 1;
}
static int CG_VehicleBodySubmit(const centity_t *cent,cgVehicleBody_t *v,const float *angles){
    const entityState_t *s=&cent->currentState;
    cod1TurretActorRenderState_t state={0};
    c1ab14Accumulator_t local[128]={0};
    c1aw14Pose_t pose;
    unsigned i,k;
    if(!C1VB14_Body(angles,local+v->body)||
       !C1AW14_Build(v->skeleton,local,v->skeleton->source.boneCount,&pose))return 0;
    state.version=COD1_TURRET_ACTOR_RENDER_GENERIC_VERSION;
    state.size=sizeof(state);state.hModel=v->handle;
    state.ownerNum=s->number;state.generation=s->effect2Time;
    state.epochHi=s->effect1Time;state.epochLo=s->effect3Time;
    state.sampleTick=cg.snap->serverTime;state.boneCount=pose.bones;
    VectorCopy(cent->lerpOrigin,state.origin);VectorCopy(cent->lerpAngles,state.baseAngles);
    for(i=0;i<pose.bones;i++){
        double norm=0;
        for(k=0;k<4;k++)norm+=(double)pose.q[i][k]*pose.q[i][k];
        if(!(norm>1.e-12&&norm<1.e15))return 0;
        norm=sqrt(norm);
        for(k=0;k<4;k++)state.q[i][k]=(float)(pose.q[i][k]/norm);
        memcpy(state.p[i],pose.matrix[i]+12,12);
    }
    return trap_R_AddCod1TurretActorToScene(&state)==1;
}
static int CG_VehicleBody(const centity_t *cent){
    const entityState_t *s=&cent->currentState;
    const char *path;
    cgVehicleBody_t *v;
    float angles[3];
    if(!cg.snap||!cgs.cod1MapEntities||s->density!=COD1_VEHICLE_NET_MARKER||s->eType!=ET_GENERAL||
       s->modelindex<=0||s->modelindex>=MAX_MODELS||!s->effect2Time||
       !(s->effect1Time|s->effect3Time)||s->angles2[0]!=1||s->angles2[1]!=1||s->angles2[2]!=1||
       !CG_VehicleBodyAngles(cent,angles))return 0;
    path=CG_ConfigString(CS_MODELS+s->modelindex);
    if(strncmp(path,"xmodel/",7)||!C1TAW_Name(path+7))return 0;
    v=cgVehicleBodies+s->modelindex;
    if(strcmp(v->model,path+7)){
        C1AW14_Free(v->skeleton);
        memset(v,0,sizeof(*v));
        strcpy(v->model,path+7);
        if(!CG_VehicleBodyLoad(v,path))goto missing;
    }
    if(v->body<0||(!angles[0]&&!angles[2]&&!v->changesBind))return 0;
    if(!v->handle){
        cod1TurretActorResourceState_t def={0};
        if(v->reported)return 0;
        def.version=COD1_TURRET_ACTOR_RESOURCE_VERSION;def.size=sizeof(def);
        def.partCount=1;strcpy(def.model[0],v->model);
        v->handle=trap_R_RegisterCod1TurretActor(&def);
        if(!v->handle)goto missing;
    }
    if(CG_VehicleBodySubmit(cent,v,angles))return 1;
missing:
    if(!v->reported){
        CG_Printf("[vehicle] body pose unavailable model=%s owner=%d\n",path,s->number);
        v->reported=1;
    }
    return 0;
}
