#include "cg_cod1_shared_pose_rows.h"
#include "../qcommon/cod1_shared_dobj_clock.h"
#include "../qcommon/cod1_shared_dobj_transfer.h"
#include "../qcommon/cod1_actor_notetrack_metadata14.h"

/* Poses and clocks in this module never belong to a renderer endpoint cache. */
typedef struct {
    c1spRead_t read;
    c1spObject_t object;
    c1spRow_t *rows;
    int loaded, boundHandle, sampled;
    cod1TurretActorRenderState_t serverPose;
} cgspEndpoint_t;
typedef struct {
    c1spObject_t object;
    c1spRow_t *rows;
    c1spRead_t current;
    unsigned capacity;
    uint64_t lastStep;
    uint64_t checkedTopology;
    int checkedHandle, checkedBaseOnly, modelMatches;
    unsigned checkedBones;
    int valid;
    cod1TurretActorRenderState_t visual;
    uint64_t visualStep;
} cgspClockOwner_t;
typedef struct {
    cgspEndpoint_t endpoint[2];
    cgspClockOwner_t clock;

} cgspActor_t;
typedef struct {
    unsigned wire[32],otherWire,unavailable,refused,modelMismatch;
    unsigned endpoints,endpointMismatch,blends,blendMismatch,frames,clockRefused,skippedDraws,waitingModels,newerThanA;
    unsigned clientEvents,changedPoses,clientInputs,steps,zeroSteps,legacySubmissions;
    unsigned negativeZeroOrigins,negativeZeroAngles;
    unsigned submittedShared,renderFallback,renderRefused;
    float maxPos,maxQuat,clientMaxPos,clientMaxQuat;
} cgspStats_t;
static cgspActor_t *cgspActors[MAX_GENTITIES];
static c1anm14Metadata_t *cgspNotes[C1ASP14_CATALOG];
static cgspStats_t cgspStats;
/* One pre-render .93 for each snapshot member with a current handle. */
static uint64_t cgspStep, cgspProcessedStep;
static int cgspFrameMsec = -1;
static c1spRow_t *cgspSeed, *cgspNext;
static unsigned cgspSeedCapacity, cgspNextCapacity;
static c1spClientMatch_t cgspMatches[C1ASP14_CATALOG];

static cgspActor_t *CGSP_Actor(unsigned slot) {
    if (slot >= MAX_GENTITIES) return NULL;
    if (!cgspActors[slot]) cgspActors[slot] = calloc(1,sizeof(*cgspActors[slot]));
    return cgspActors[slot];
}

static int CGSP_Enabled(void){return cg.sharedDObjHost && cg_sharedDObj.integer;}
static int CGSP_SameTransfer(const c1spObject_t *a,const c1spObject_t *b){
    return a->version==b->version && a->mg.identity==b->mg.identity && a->mg.revision==b->mg.revision &&
        a->mg.seedTransfer==b->mg.seedTransfer && a->mg.bankReceipt==b->mg.bankReceipt && a->mg.kind==b->mg.kind && a->mg.gunSlot==b->mg.gunSlot && a->mg.gunGeneration==b->mg.gunGeneration &&
        a->mg.genericTick==b->mg.genericTick && a->mg.sampleTick==b->mg.sampleTick &&
        a->treeRevision==b->treeRevision && a->clockTransfer==b->clockTransfer &&
        !memcmp(a->resources,b->resources,sizeof(a->resources)) && a->key.epoch==b->key.epoch &&
        a->key.slot==b->key.slot && a->key.generation==b->key.generation &&
        a->key.topology==b->key.topology && a->key.tree==b->key.tree;
}
#include "cg_cod1_shared_model.inc"
#include "cg_cod1_shared_binding.inc"

static int CGSP_CompareBones(const cod1TurretActorRenderState_t *,const cod1TurretActorRenderState_t *,float *,float *);
#include "cg_cod1_shared_presentation.inc"

static void CGSP_LogMounted(const char *);
static void CGSP_ResetMounted(void);
static void CGSP_Log(const char *reason){
    const cgspStats_t *s=&cgspStats;
    CGSP_LogPresentation(reason);
    CGSP_LogModels(reason);
    CGSP_LogMounted(reason);
    CG_Printf("[shared pose] map=%s reason=%s message=%d compare=%d source=%u scripted=%u face=%u mounted=%u generic=%u unmounted=%u other=%u missing=%u refused=%u models=%u endpoints=%u endpointBad=%u blends=%u blendBad=%u pos=%.8g quat=%.8g clockCopies=%u clientFrames=%u steps=%u zero=%u events=%u clockRefused=%u skippedDraws=%u waitingModel=%u newerThanA=%u independentPoseDifferences=%u clientPos=%.8g clientQuat=%.8g submittedShared=%u submittedLegacyShadowed=%u negZeroOrigin=%u negZeroAngles=%u\n",
        cgs.mapname,reason,cgs.processedSnapshotNum,cg_sharedDObjCompare.integer,s->wire[29],s->wire[25],s->wire[4],s->wire[1],s->wire[2],s->wire[3],s->otherWire,
        s->unavailable,s->refused,s->modelMismatch,s->endpoints,s->endpointMismatch,
        s->blends,s->blendMismatch,s->maxPos,s->maxQuat,s->clientInputs,s->frames,s->steps,
        s->zeroSteps,s->clientEvents,s->clockRefused,s->skippedDraws,s->waitingModels,s->newerThanA,s->changedPoses,
        s->clientMaxPos,s->clientMaxQuat,s->submittedShared,s->legacySubmissions,s->negativeZeroOrigins,s->negativeZeroAngles);
}
void CGSP_ShutdownReport(void){
    if(cgspStep){CGSP_Log("shutdown");cgspStep=0;}
}
void CGSP_Report(void){
    char *end;
    const char *arg;
    long index;
    cgspClockOwner_t *owner;
    const cod1TurretActorRenderState_t *v;
    if(!CGSP_Enabled() || !cgspStep)return;
    CGSP_Log("command");
    if(trap_Argc()!=2)return;
    arg=CG_Argv(1);index=strtol(arg,&end,10);
    if(!arg[0] || *end || index<0 || index>=MAX_GENTITIES || !cgspActors[index])return;
    owner=&cgspActors[index]->clock;
    if(owner->valid!=1 || owner->visualStep!=cgspStep)return;
    v=&owner->visual;
    CG_Printf("[shared rendered actor] slot=%d generation=%u tick=%d bones=%d origin=%.6f,%.6f,%.6f angles=%.6f,%.6f,%.6f root=%.6f,%.6f,%.6f\n",
              v->ownerNum,v->generation,v->sampleTick,v->boneCount,v->origin[0],v->origin[1],v->origin[2],
              v->baseAngles[0],v->baseAngles[1],v->baseAngles[2],v->p[0][0],v->p[0][1],v->p[0][2]);
}
static void CGSP_Reset(void){
    unsigned i;
    if(cgspStep)CGSP_Log("reset");
    memset(&cgspPresentation,0,sizeof(cgspPresentation));
    CGSP_ResetModels();
    CGSP_ResetMounted();
    for(i=0;i<MAX_GENTITIES;i++)if(cgspActors[i]){
        cgspActor_t *a=cgspActors[i];
        free(a->endpoint[0].rows);free(a->endpoint[1].rows);free(a->clock.rows);
        free(a);cgspActors[i]=NULL;
    }
    for(i=0;i<C1ASP14_CATALOG;i++){free(cgspNotes[i]);cgspNotes[i]=NULL;}
    free(cgspSeed);free(cgspNext);cgspSeed=cgspNext=NULL;
    cgspSeedCapacity=cgspNextCapacity=0;
    memset(&cgspStats,0,sizeof(cgspStats));
    cgspStep=cgspProcessedStep=0;cgspFrameMsec=-1;
}
void CGSP_HostStep(int enabled,int dt){
    if(!enabled){if(cgspStep)CGSP_Reset();return;}
    cgspFrameMsec=dt;
    if(dt<0)return;
    ++cgspStep;
    if(cg_sharedDObjCompare.integer && cgspStep%256==0)CGSP_Log("interval");
}
void CGSP_Receive(snapshot_t *snap,int side){
    int i;
    if(!CGSP_Enabled() || !cg_sharedDObjCompare.integer)return;
    for(i=0;i<snap->numEntities;i++){
        const entityState_t *s=snap->entities+i;
        c1spRead_t read={0};c1spObject_t object;
        cgspActor_t *actor;cgspEndpoint_t *ep;
        if(!s->cod1TurretActorVersion)continue;
        if((unsigned)s->cod1TurretActorVersion<32)cgspStats.wire[s->cod1TurretActorVersion]++;
        if(s->cod1TurretActorVersion!=COD1_TURRET_ACTOR_WIRE_VERSION && s->cod1TurretActorVersion!=COD1_UNMOUNTED_ACTOR_WIRE_VERSION && s->cod1TurretActorVersion!=COD1_TURRET_ACTOR_WIRE_GENERIC_VERSION &&
           s->cod1TurretActorVersion!=COD1_SCRIPTED_ACTOR_WIRE_VERSION &&
           s->cod1TurretActorVersion!=COD1_SOURCE_POSE_WIRE_VERSION &&
           s->cod1TurretActorVersion!=COD1_FACE_UNMOUNTED_ACTOR_WIRE_VERSION){cgspStats.otherWire++;continue;}
        if((unsigned)s->number>=MAX_GENTITIES){cgspStats.refused++;continue;}
        read.abi=C1SP_ABI;read.session=cg.sharedDObjSnapshot[side].session;
        read.message=cg.sharedDObjSnapshot[side].message;read.time=snap->serverTime;
        read.epoch=((uint64_t)(uint32_t)s->cod1TurretEpochHi<<32)|(uint32_t)s->cod1TurretEpochLo;
        read.slot=(uint32_t)s->number;read.generation=s->cod1TurretActorGeneration;
        read.actorTick=s->cod1TurretActorTick;
        if(!read.session||!trap_C1SP_Read(&read,&object,NULL,0)){cgspStats.unavailable++;continue;}
        if(object.abi!=C1SP_ABI||object.key.epoch!=read.epoch||object.key.slot!=read.slot||
           object.key.generation!=read.generation||object.actorTick!=read.actorTick||
           object.version!=s->cod1TurretActorVersion||!object.count||object.count>C1ASP14_CATALOG){
            cgspStats.refused++;continue;
        }
        actor=CGSP_Actor((unsigned)s->number);
        if(!actor){cgspStats.refused++;continue;}
        ep=&actor->endpoint[side];ep->loaded=ep->sampled=0;ep->read=read;
        ep->object=object;
    }
}
/* MSG_WriteDeltaEntity emits the same zero bit for either sign, and the
 * receiver stores positive zero. Leave the retained GAME transforms intact. */
static unsigned CGSP_WirePlacement(float out[3],const float in[3]){
    unsigned i,negative=0;
    for(i=0;i<3;i++){
        if(C1ASP14_Bits(in[i])==0x80000000u){out[i]=0.0f;++negative;}
        else out[i]=in[i];
    }
    return negative;
}
static int CGSP_Sample(const cgfa4Lease_t *lease,cgfa4Resource_t *resource,const c1spObject_t *o,
                       const c1spRow_t *rows,int client,cod1TurretActorRenderState_t *pose){
    entityState_t header={0};cgfa4Lease_t local=*lease;
    c1asp14Decoded_t source;c1ast14Node_t fixed[C1ASB14_NODES];
    header.number=(int)o->key.slot;header.cod1TurretEpochLo=(int)o->key.epoch;
    header.cod1TurretEpochHi=(int)(o->key.epoch>>32);header.cod1TurretActorGeneration=o->key.generation;
    header.cod1TurretActorVersion=o->version;header.cod1TurretActorTick=o->actorTick;
    header.frame=o->frame;header.cod1TurretActorFlags=o->flags;
    header.effect1Time=o->effect[0];header.effect2Time=o->effect[1];header.effect3Time=o->effect[2];
    unsigned origins=CGSP_WirePlacement(header.pos.trBase,o->origin);
    unsigned angles=CGSP_WirePlacement(header.apos.trBase,o->angles);
    if(!client){cgspStats.negativeZeroOrigins+=origins;cgspStats.negativeZeroAngles+=angles;}
    memcpy(&header.cod1TurretActorPhases[1][10],o->overlayPhase,sizeof(o->overlayPhase));
    local.presentation=&header;
    if(o->version==COD1_SOURCE_POSE_WIRE_VERSION){
        return CGSP_SourceNodes(rows,o->count,client,&source)&&
            CGFA4_SamplePose(&local,resource,NULL,&source,o->controller,pose);
    }else{
        int flags=o->flags & ~COD1_COURSE_EXTRA_FLAGS;
        int walking=flags==3||flags==COD1_COURSE_STOP_FLAGS;
        return CGSP_FixedNodes(rows,o->count,client,walking && (o->frame||flags!=3),
            o->version==COD1_FACE_UNMOUNTED_ACTOR_WIRE_VERSION?56:C1ASB14_NODES,fixed)&&
            CGFA4_SamplePose(&local,resource,fixed,NULL,NULL,pose);
    }
}
static unsigned CGSP_HeaderDifference(const cod1TurretActorRenderState_t *a,const cod1TurretActorRenderState_t *b){
    return (a->boneCount!=b->boneCount)|((a->hModel!=b->hModel)<<1)|((a->ownerNum!=b->ownerNum)<<2)|
        ((a->generation!=b->generation)<<3)|((a->sampleTick!=b->sampleTick)<<4)|
        ((a->epochLo!=b->epochLo||a->epochHi!=b->epochHi)<<5)|((memcmp(a->origin,b->origin,12)!=0)<<6)|
        ((memcmp(a->baseAngles,b->baseAngles,12)!=0)<<7);
}
static void CGSP_Difference(const char *stage,const cod1TurretActorRenderState_t *a,
                           const cod1TurretActorRenderState_t *b){
    CG_Printf("[shared pose mismatch] stage=%s mask=%u actor=%d/%d gen=%d/%d tick=%d/%d epoch=%08x.%08x/%08x.%08x model=%d/%d bones=%d/%d origin=%08x,%08x,%08x/%08x,%08x,%08x angles=%08x,%08x,%08x/%08x,%08x,%08x\n",
        stage,CGSP_HeaderDifference(a,b),a->ownerNum,b->ownerNum,a->generation,b->generation,
        a->sampleTick,b->sampleTick,a->epochHi,a->epochLo,b->epochHi,b->epochLo,a->hModel,b->hModel,a->boneCount,b->boneCount,
        C1ASP14_Bits(a->origin[0]),C1ASP14_Bits(a->origin[1]),C1ASP14_Bits(a->origin[2]),
        C1ASP14_Bits(b->origin[0]),C1ASP14_Bits(b->origin[1]),C1ASP14_Bits(b->origin[2]),
        C1ASP14_Bits(a->baseAngles[0]),C1ASP14_Bits(a->baseAngles[1]),C1ASP14_Bits(a->baseAngles[2]),
        C1ASP14_Bits(b->baseAngles[0]),C1ASP14_Bits(b->baseAngles[1]),C1ASP14_Bits(b->baseAngles[2]));
}
static int CGSP_Compare(const cod1TurretActorRenderState_t *a,const cod1TurretActorRenderState_t *b,
                        float *maxPos,float *maxQuat){
    int same = 1;
    if(a->boneCount!=b->boneCount||a->hModel!=b->hModel||a->ownerNum!=b->ownerNum||
       a->generation!=b->generation||a->sampleTick!=b->sampleTick||a->epochLo!=b->epochLo||
       a->epochHi!=b->epochHi||memcmp(a->origin,b->origin,12)||memcmp(a->baseAngles,b->baseAngles,12))same=0;
    return CGSP_CompareBones(a,b,maxPos,maxQuat) && same;
}
static int CGSP_CompareBones(const cod1TurretActorRenderState_t *a,const cod1TurretActorRenderState_t *b,
                             float *maxPos,float *maxQuat){
    unsigned i,k;int same=1;
    if(a->boneCount!=b->boneCount)return 0;
    for(i=0;i<(unsigned)a->boneCount;i++){
        for(k=0;k<3;k++){
            float e=fabsf(a->p[i][k]-b->p[i][k]);
            if(!C1ATL14_Finite(e))return 0;
            if(e>*maxPos)*maxPos=e;
            if(e) same=0;
        }
        for(k=0;k<4;k++){
            float e=fabsf(a->q[i][k]-b->q[i][k]);
            if(!C1ATL14_Finite(e))return 0;
            if(e>*maxQuat)*maxQuat=e;
            if(e)same=0;
        }
    }
    return same;
}
static cgspEndpoint_t *CGSP_Endpoint(const cgfa4Lease_t *l,cgfa4Resource_t *r,
                                     const cod1TurretActorRenderState_t *legacy){
    cgspEndpoint_t *ep=CGSP_BorrowEndpoint(l->snapshot,&l->actor,&r->definition,r->handle,
                                             r->resource->assembly->topology.boneCount,0);
    if(!ep)return NULL;
    if(!ep->sampled){
        ep->sampled=-1;
        if(!CGSP_Sample(l,r,&ep->object,ep->rows,0,&ep->serverPose)){
            ++cgspStats.refused;return NULL;
        }
        ep->sampled=1;cgspStats.endpoints++;
        if(!CGSP_Compare(&ep->serverPose,legacy,&cgspStats.maxPos,&cgspStats.maxQuat)){
            if(cgspStats.endpointMismatch++<8)CGSP_Difference("endpoint",&ep->serverPose,legacy);
        }
    }
    return ep->sampled==1?ep:NULL;
}
static int CGSP_NoteLookup(void *context,unsigned ordinal,const c1anc14Note_t **notes,unsigned *count){
    uint64_t revision=cgfa4Revision;
    (void)context;
    c1anm14Metadata_t *meta;const char *name=NULL;
    if(ordinal>=C1ASP14_CATALOG)return 0;
    meta=cgspNotes[ordinal];
    if(!meta){
        unsigned i;
        int id=c1asp14Definition[ordinal].leaf;
        int size=0;char path[256];void *raw;c1ar14Root_t *root=NULL;
        if(id>=0)name=c1asp14Name[id];
        for(i=0;!name && i<C1ASB14_NODES;i++){
            const c1afu14Definition_t *d=C1ASB14_Definition(i);
            if(d->ordinal==ordinal&&d->leaf>=0)name=C1ASB14_Name((unsigned)d->leaf);
        }
        if(!name)return 0;
        snprintf(path,sizeof(path),"xanim/%s",name);raw=CGTA_Read(path,&size);
        if(raw)C1AR14_Decode(raw,size,&root);
        free(raw);
        if(!root || revision!=cgfa4Revision){C1AR14_Free(root);return 0;}
        meta=(c1anm14Metadata_t*)malloc(sizeof(*meta));
        if(!meta||!C1ANM14_Build(root,meta)){C1AR14_Free(root);free(meta);return 0;}
        C1AR14_Free(root);cgspNotes[ordinal]=meta;
    }
    *notes=meta->notes;*count=meta->count;return 1;
}
#include "cg_cod1_shared_client_frame.inc"
static void CGSP_Render(const cgfa4Lease_t *l,cgfa4Resource_t *r,cgspEndpoint_t *a,cgspEndpoint_t *b,
                        int blended,const cod1TurretActorRenderState_t *submitted){
    if(!a)return;
    if(blended&&b){
        cod1TurretActorRenderState_t interp=a->serverPose;
        CG_BlendActorPose(&interp,&b->serverPose,cg.frameInterpolation);
        cgspStats.blends++;
        if(!CGSP_Compare(&interp,submitted,&cgspStats.maxPos,&cgspStats.maxQuat)){
            if(cgspStats.blendMismatch++<4)CGSP_Difference("interpolated",&interp,submitted);
        }
        cgspStats.legacySubmissions++;
    }else if(!blended){
        if(!CGSP_Compare(&a->serverPose,submitted,&cgspStats.maxPos,&cgspStats.maxQuat)){
            if(cgspStats.endpointMismatch++<8)CGSP_Difference("submitted",&a->serverPose,submitted);
        }
        cgspStats.legacySubmissions++;
    }
    CGSP_CompareCurrentPose(l,r,a,b,submitted);
}

#include "cg_cod1_shared_mounted.inc"

#include "cg_cod1_shared_unmounted.inc"
