extern int touchTrial,sightTrial,modelTrial,pointCase;
/* Actual ENGINE world owner. Only the test geometry and initial model
 * resource are supplied by the fixture. The GAME caller has no server pointers. */
#undef GAMEDLL
#include <assert.h>
#include <stdio.h>
#include "world-body.inc"
#include "world-map.inc"
static int mounted,scene;
qboolean CM_HasV59(void){return mounted?qtrue:qfalse;}
int CM_BoxLeafnums(const float*lo,const float*hi,int*list,int maximum,int*last){
    assert(lo&&hi&&list&&maximum>=1&&last);
    for(unsigned i=0;i<3;i++)assert(lo[i]<hi[i]);
    *last=list[0]=1;return 1;
}
int CM_LeafArea(int i){assert(i==1);return 0;}
int CM_LeafCluster(int i){assert(i==1);return 1;}
void QDECL Com_DPrintf(const char*fmt,...){(void)fmt;}
server_t sv;
static cod1DObjInstance_t actor;
static c1mrResource_t model;
static unsigned allocations,bufferCount,applies;
void *Z_Malloc(int size){
    assert(size>0);void*p=calloc(1,size);assert(p);++allocations;return p;
}
void Z_Free(void*p){assert(allocations&&p);--allocations;free(p);}
int FS_ReadFile(const char*path,void**out){
    unsigned size;
    assert(modelTrial&&path&&out);
    printf("??%s\n",path);fflush(stdout);
    assert(fread(&size,4,1,stdin)==1&&size>0&&size<0x100000);
    *out=malloc(size);assert(*out&&fread(*out,1,size,stdin)==size);++bufferCount;
    return (int)size;
}
void FS_FreeFile(void*p){assert(bufferCount&&p);--bufferCount;free(p);}
static const char*names[]={ "xmodel/character_german_WehrmactA","xmodel/weapon_MP40",
    "xmodel/gear_german_helmet","xmodel/gear_german_mp40_w","xmodel/gear_german_load1_w","xmodel/gear_german_load2_w" };
void SV_GetConfigstring(int index,char*out,int size){
    assert(modelTrial&&index>CS_MODELS&&index<=CS_MODELS+10&&out&&size>=MAX_QPATH);
    int i=index-CS_MODELS;
    strcpy(out,i<5?"xmodel/other":names[i-5]);
}
#include "world-method.inc"
#include "vm_local.h"
#include "sv_cod1_path_world_sight.inc"
vm_t *gvm,*currentVM;
static vm_t primaryVM,otherVM;
static int QDECL nativeMain(int command, ...){return 0;}
int QDECL VM_DllSyscall(int arg,...);
void dllEntry(int (QDECL *syscallptr)(int,...));
int trap_Cod1SpatialPointSight(const cod1SpatialTraceQuery_t*,int,int*);
int CM_NumInlineModels(void){return 1;}
#include "point-dispatch.inc"
void PointBlocker(int);
void PointScene(int);
void PointDestroy(void);
static int object;
static void pointOpen(void){
    assert(!object);
    PointScene(pointCase);
    if(pointCase==4||pointCase==5||pointCase==7||pointCase==8||pointCase==10){
        sharedEntity_t*e=SV_GentityNum(138);
        assert(!e->r.linked&&!sv.svEntities[138].worldSector);
        PointBlocker(1);assert(e->s.number==138);
        e->r.contents=1;
        e->r.ownerNum=pointCase==7?144:pointCase==8?0:ENTITYNUM_NONE;
        VectorSet(e->r.currentOrigin,256,0,50);
        VectorSet(e->r.mins,-2,-120,-130);
        VectorSet(e->r.maxs,2,120,130);
        SV_LinkEntity(e);
        assert(e->r.linked&&sv.svEntities[138].worldSector==sv_worldSectors+1);
        object=1;
    }
}
static void pointClose(void){
    if(object){
        sharedEntity_t*e=SV_GentityNum(138);
        SV_UnlinkEntity(e);assert(!e->r.linked&&!sv.svEntities[138].worldSector);
        PointBlocker(0);object=0;
    }
    PointDestroy();
}
int WorldPoint(const cod1SpatialTraceQuery_t*q,int old,int*out,int fault){
    int status;
    assert(mounted&&scene&&!gvm&&!currentVM&&CS_ModelLaneCurrent(144));
    primaryVM.dllHandle=&primaryVM;
    primaryVM.entryPoint=nativeMain;
    primaryVM.systemCall=pairedDispatch;
    otherVM=primaryVM;gvm=currentVM=&primaryVM;
    if(fault==1)gvm=NULL;
    if(fault==2)primaryVM.dllHandle=NULL;
    if(fault==3)primaryVM.entryPoint=NULL;
    if(fault==4)currentVM=&otherVM;
    dllEntry(VM_DllSyscall);
    status=trap_Cod1SpatialPointSight(q,old,out);
    currentVM=gvm=NULL;
    return status;
}
static void bank(void){
    assert(!allocations&&!bufferCount);
    applies=0;
    sv.serverId=145;sv.state=SS_GAME;
    for(int i=0;i<6;++i){
        cod1ModelPrecache_t q={0};
        q.version=COD1_PRECACHE_VERSION;q.bytes=sizeof(q);
        strcpy(q.name,names[i]);
        int rc=SV_Cod1ModelPrecache(&q);
        assert(rc==i+1&&!bufferCount);
    }
    const c1mrResource_t*base=cod1PrecacheBank[0].resource;
    assert(base->skeleton.boneCount==73);
    cod1DObjInstance_t*p=CD_NewInstance();assert(p);
    *p=actor;
    cod1DObjResourceEntry_t*r=cod1DObjResources;
    cod1ModelResourceReference_t q={0};
    q.version=COD1_MODEL_RESOURCE_REFERENCE_VERSION;q.bytes=sizeof(q);
    q.operation=COD1_MODEL_RESOURCE_QUERY;strcpy(q.name,names[0]);
    assert(SV_Cod1ModelResourceReference(&q,&r->registeredBase)==1);
    r->resource=Z_Malloc(sizeof(*r->resource));
    assert(CP_CopyRegisteredModel(&r->registeredBase,r->resource,&r->collision)==1);
    c1dtModelInput_t in={0};in.resource=r->resource;in.tagName="";
    assert(C1DT_Build(&in,1,&p->topology)==C1DT_OK);
    assert(C1DT_FindBone(&p->topology,"tag_weapon_right")>=0&&C1DT_FindBone(&p->topology,"tag_weapon_left")>=0);
    p->authoredCount=1;strcpy(p->authored[0].model,names[0]);
    cod1DObjInstances[144]=p;cod1DObjEpoch=77;
    cod1DObjTopologySerial=81;cod1DObjResourceIdentity=782;
}
void WorldBase(cod1ModelResourceReference_t*out,cod1DObjSummary_t*summary){
    cod1DObjInstance_t*p=cod1DObjInstances[144];
    assert(modelTrial&&p&&p->topology.modelCount==1&&summary->topologySerial==p->serial);
    *out=cod1DObjResources[0].registeredBase;
    assert(C1DT_FirstModelBounds(&p->topology,&summary->firstModelBounds));
    summary->classificationModelsMask=p->topology.classificationModelMask;
    summary->duplicateCount=p->topology.duplicateCount;
}
static void unbank(void){
    cod1DObjInstance_t*p=cod1DObjInstances[144];
    assert(p&&p->serial==81+applies&&p->references==1);
    printf("models=%u final=%u bones=%u base=%u child=%u serial=%u\n",applies,p->topology.modelCount,p->topology.boneCount,
        cod1PrecacheBank[0].resource->skeleton.boneCount,cod1PrecacheBank[1].resource->skeleton.boneCount,(unsigned)p->serial);
    CD_DisposeInstance(p);
    for(int i=0;i<CD_RESOURCE_MAX;i++)assert(!cod1DObjResources[i].references);
    SV_Cod1PrecacheClearScene();
    assert(!allocations&&!bufferCount);
    cod1DObjEpoch=0;
}
int WorldApply(const cod1ActorRegisteredModelsApply_t*q,cod1ActorModelApplyResult_t*out){
    cod1SpatialActorState_t old=cod1SpatialActors[144];
    sharedEntity_t before=*SV_GentityNum(144);
    assert(q&&out&&!q->relink&&modelTrial&&q->model.build.key.slot==144);
    int rc=SV_Cod1ActorRegisteredModelsApply(q,out);
    assert(!memcmp(&before,SV_GentityNum(144),sizeof(before)));
    if(rc==COD1_DOBJ_OK){
        cod1DObjInstance_t*p=cod1DObjInstances[144];
        old.topologySerial++;
        assert(p->serial==old.topologySerial&&out->topology.topologySerial==p->serial);
        assert(p->topology.modelCount==q->attachmentCount+1&&CD_Associated(p)&&CD_QueryResourcesValid(p));
        assert(out->linked&&out->topology.boneCount==p->topology.boneCount&&!out->topology.skippedCount);
        ++applies;
        printf("apply=%u in=%u out=%u bones=%u serial=%u links=%d\n",applies,(unsigned)q->attachmentCount+1,
            p->topology.modelCount,p->topology.boneCount,(unsigned)p->serial,before.r.linkcount);
    }
    assert(!memcmp(&old,&cod1SpatialActors[144],sizeof(old))&&CS_ModelLaneCurrent(144));
    return rc;
}
static unsigned lostEdges,sectors,relinks,drifted,entered,checked,originMoves,angleMoves,staleOrigins,oldOut,marginHits;
static int lookup(const vec3_t point){
    cod1SpatialAreaQuery_t q={0};
    int slots[4],count=-1;
    q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
    VectorCopy(point,q.mins);VectorCopy(point,q.maxs);
    q.contentsMask=COD1_SPATIAL_ACTOR_CONTENTS;
    int status=SV_Cod1SpatialArea(&q,slots,4,&count);
    if(status!=COD1_SPATIAL_OK)return -status-100;
    assert(count==0||(count==1&&slots[0]==144));
    return count;
}
static void validate_mapping(void){
    sharedEntity_t*e=SV_GentityNum(144);
    cod1SpatialActorState_t*s=cod1SpatialActors+144;
    assert(s->active&&s->hasDObj&&CS_StateValid(144,e)&&CS_ModelLaneCurrent(144));
    assert(s->topologySerial==(modelTrial?cod1DObjInstances[144]->serial:81)&&s->key.epoch==77&&s->key.lease==45&&s->key.generation==3);
    assert(e->r.linked&&e->r.linkcount==(int)relinks+1&&!e->r.bmodel&&!e->r.contents&&!e->s.solid);
    assert(e->s.number==144&&s->contents==COD1_SPATIAL_ACTOR_CONTENTS&&s->flags&COD1_SPATIAL_NATIVE_DOBJ_FLAG);
    assert(sv.svEntities[144].worldSector&&cod1SpatialActive==1);
    vec3_t probe;
    for(unsigned i=0;i<3;i++){
        float lo=e->r.currentOrigin[i]+e->r.mins[i],hi=e->r.currentOrigin[i]+e->r.maxs[i];
        assert(e->r.absmin[i]==lo-1&&e->r.absmax[i]==hi+1);
        assert(s->areaMins[i]==(i<2?e->r.currentOrigin[i]-64:lo-1));
        assert(s->areaMaxs[i]==(i<2?e->r.currentOrigin[i]+64:hi+1));
    }
    assert(lookup(e->r.currentOrigin)==1);
    VectorCopy(e->r.currentOrigin,probe);probe[0]+=48;
    int slots[4];
    int count=SV_AreaEntities(probe,probe,slots,4);
    if(touchTrial){
        const sharedEntity_t*b=SV_GentityNum(141);
        int hit=1;
        for(int i=0;i<3;i++)if(probe[i]<b->r.absmin[i]||probe[i]>b->r.absmax[i])hit=0;
        assert(count==hit&&(!hit||slots[0]==141));
    }else assert(!count);
    assert(lookup(probe)==1);
    ++marginHits;
    probe[0]+=32;assert(lookup(probe)==0);
    for(unsigned j=0;j<3;j++){
        VectorCopy(s->origin,probe);probe[j]=s->areaMins[j];assert(lookup(probe)==1);
        probe[j]=s->areaMaxs[j];assert(lookup(probe)==1);
    }
    ++checked;
}
void WorldStage(void*entities,int stride,int count){
    assert(!mounted&&!scene&&entities&&count==145&&stride>=sizeof(sharedEntity_t));scene=1;
    sv.gentities=entities;sv.gentitySize=stride;sv.num_entities=count;
    memset(sv.svEntities+138,0,7*sizeof(sv.svEntities[0]));
    memset(sv_worldSectors,0,sizeof(sv_worldSectors));
    sv_numworldSectors=3;
    sv_worldSectors[0].axis=0;sv_worldSectors[0].dist=32;
    sv_worldSectors[0].children[0]=sv_worldSectors+1;
    sv_worldSectors[0].children[1]=sv_worldSectors+2;
    sv_worldSectors[1].axis=sv_worldSectors[2].axis=-1;
    SV_Cod1SpatialClearScene();
}
void WorldBrush(int slot,int bind){
    assert(scene&&slot>=141&&slot<=143);
    if(bind)SV_LinkEntity(SV_GentityNum(slot));
    else SV_UnlinkEntity(SV_GentityNum(slot));
    assert(!!SV_GentityNum(slot)->r.linked==!!bind&&!!sv.svEntities[slot].worldSector==!!bind);
}
void WorldInstall(void*entities,int stride,int count,const cod1SpatialActorLink_t*initial){
    assert(!mounted&&entities&&count==145&&stride>=sizeof(sharedEntity_t));
    assert(initial&&initial->key.slot==144&&initial->hasDObj);
    memset(&actor,0,sizeof(actor));memset(&model,0,sizeof(model));
    if(!scene)WorldStage(entities,stride,count);
    assert(sv.gentities==entities&&sv.gentitySize==stride&&sv.num_entities==count);
    sharedEntity_t*e=SV_GentityNum(144);
    actor.entity=e;actor.serial=81;actor.references=1;actor.key=initial->key;
    actor.resources[0].identity=782;actor.resources[0].slot=0;
    actor.topology.modelCount=1;actor.topology.boneCount=sightTrial?73:9;
    actor.topology.models[0].resource=&model;
    actor.topology.models[0].boneCount=model.skeleton.boneCount=sightTrial?73:9;
    model.model.serializedBounds.mins[0]=model.model.serializedBounds.mins[1]=-16;
    model.model.serializedBounds.maxs[0]=model.model.serializedBounds.maxs[1]=16;
    model.model.serializedBounds.maxs[2]=72;
    cod1DObjInstances[144]=&actor;
    cod1DObjResources[0].identity=782;cod1DObjResources[0].references=1;
    cod1DObjResources[0].resource=&model;strcpy(cod1DObjResources[0].path,sightTrial?"xmodel/character_german_WehrmactA":"xmodel/test_head");
    cod1SpatialActorState_t*state=cod1SpatialActors+144;
    state->key=actor.key;state->active=1;state->hasDObj=1;state->topologySerial=81;
    state->entity=e;cod1SpatialEpoch=actor.key.epoch;cod1SpatialActive=1;
    e->r.linked=qfalse;e->r.linkcount=0;
    mounted=1;lostEdges=sectors=relinks=checked=originMoves=angleMoves=staleOrigins=oldOut=marginHits=drifted=entered=0;
    if(modelTrial)bank();
    if(pointCase)pointOpen();
    assert(CD_Associated(cod1DObjInstances[144])&&CD_QueryResourcesValid(cod1DObjInstances[144])&&CS_ModelLaneCurrent(144));
    assert(SV_Cod1SpatialActorLink(initial)==COD1_SPATIAL_OK);
    validate_mapping();
}
static int driftResult;
extern int worldFault;
static int world_fault_call(const cod1SpatialActorLink_t*q){
    sharedEntity_t*e=SV_GentityNum(144);
    cod1SpatialActorState_t before=cod1SpatialActors[144];
    int count=e->r.linkcount;
    assert(mounted&&worldFault>=1&&worldFault<=5&&!drifted++);
    switch(worldFault){
    case 1:++actor.serial;break;
    case 2:++cod1DObjResources[0].identity;break;
    case 3:++actor.key.generation;break;
    case 4:sv.num_entities=144;break;
    case 5:mounted=0;break;
    }
    int rc=SV_Cod1SpatialActorLink(q);
    if(worldFault==1)--actor.serial;
    if(worldFault==2)--cod1DObjResources[0].identity;
    if(worldFault==3)--actor.key.generation;
    if(worldFault==4)sv.num_entities=145;
    if(worldFault==5)mounted=1;
    assert(rc==(worldFault==4?COD1_SPATIAL_INVALID:COD1_SPATIAL_UNAVAILABLE));
    assert(!memcmp(&before,cod1SpatialActors+144,sizeof(before))&&e->r.linkcount==count);
    driftResult=rc;return rc;
}
int WorldMove(const cod1SpatialActorLink_t*q){
    sharedEntity_t*e=SV_GentityNum(144);
    cod1SpatialActorState_t previous=cod1SpatialActors[144];
    assert(mounted&&q&&q->key.slot==144&&q->hasDObj&&!entered++);
    int org=!VectorCompare(previous.origin,e->r.currentOrigin);
    int ang=!VectorCompare(previous.angles,e->r.currentAngles);
    assert(org||ang);
    assert(lookup(previous.origin)==-COD1_SPATIAL_STALE-100);
    ++staleOrigins;
    worldSector_t*sector=sv.svEntities[144].worldSector;
    int rc=worldFault&&worldFault<=5?world_fault_call(q):SV_Cod1SpatialActorLink(q);
    --entered;
    if(rc==COD1_SPATIAL_OK){
        sectors+=sector!=sv.svEntities[144].worldSector;
        ++relinks;originMoves+=org;angleMoves+=ang;
        validate_mapping();
        oldOut+=lookup(previous.origin)==0;
        const cod1SpatialActorState_t*active=cod1SpatialActors+144;
        for(unsigned j=0;j<3;j++){
            float point[3];
            VectorCopy(previous.origin,point);
            if(previous.areaMins[j]<active->areaMins[j])point[j]=previous.areaMins[j];
            else if(previous.areaMaxs[j]>active->areaMaxs[j])point[j]=previous.areaMaxs[j];
            else continue;
            assert(!lookup(point));
            ++lostEdges;break;
        }
    }
    return rc;
}
int WorldBox(const float*mins,const float*maxs,int*slots,int cap){
    assert(mounted&&CS_StateValid(144,SV_GentityNum(144)));
    return SV_AreaEntities(mins,maxs,slots,cap);
}
int WorldArea(const cod1SpatialAreaQuery_t*query,int*slots,int cap,int*count){
    assert(mounted);return SV_Cod1SpatialArea(query,slots,cap,count);
}
void WorldStop(void){
    if(worldFault&&worldFault<=5)assert(drifted==1&&driftResult!=COD1_SPATIAL_OK&&!relinks);
    assert(mounted&&!entered&&checked==relinks+1&&marginHits==checked);
    printf("world links=%u position=%u angles=%u stale=%u outside=%u bounds=%u sectors=%u lost=%u\n",relinks,originMoves,angleMoves,staleOrigins,oldOut,marginHits,sectors,lostEdges);
    SV_UnlinkEntity(SV_GentityNum(144));
    assert(!sv.svEntities[144].worldSector&&!cod1SpatialActive&&!cod1SpatialEpoch);
    if(modelTrial)unbank();
    if(pointCase)pointClose();
    cod1DObjInstances[144]=NULL;memset(cod1DObjResources,0,sizeof(cod1DObjResources));
    mounted=scene=0;
}
#include "contact.inc"
void ContactModelBegin(const vec3_t,const vec3_t);
void ContactModelEnd(void);
int TriggerQuery(const vec3_t lo,const vec3_t hi,const vec3_t mins,
                 const vec3_t maxs,const vec3_t translation){
 sharedEntity_t*t=SV_GentityNum(141);
 assert(t->s.number==141&&t->r.bmodel&&t->r.linked&&t->s.modelindex==17&&
        t->r.mins==mins&&t->r.maxs==maxs&&t->r.currentOrigin==translation);
 ContactModelBegin(mins,maxs);
 int result=SV_EntityContact(lo,hi,t,qtrue);
 ContactModelEnd();
 return result;
}
