extern int sightTrial;
/* Actual ENGINE world owner. Only the test geometry and initial model
 * resource are supplied by the fixture. The GAME caller has no server pointers. */
#undef GAMEDLL
#include <assert.h>
#include <stdio.h>
#include "world-body.inc"
#include "world-map.inc"
static int mounted;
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
    assert(s->topologySerial==81&&s->key.epoch==77&&s->key.lease==45&&s->key.generation==3);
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
    int slots[4];assert(!SV_AreaEntities(probe,probe,slots,4)&&lookup(probe)==1);
    ++marginHits;
    probe[0]+=32;assert(lookup(probe)==0);
    for(unsigned j=0;j<3;j++){
        VectorCopy(s->origin,probe);probe[j]=s->areaMins[j];assert(lookup(probe)==1);
        probe[j]=s->areaMaxs[j];assert(lookup(probe)==1);
    }
    ++checked;
}
static int scene;
void WorldStage(void*entities,int stride,int count){
    assert(!mounted&&!scene&&entities&&count==145&&stride>=sizeof(sharedEntity_t));scene=1;
    sv.gentities=entities;sv.gentitySize=stride;sv.num_entities=count;
    memset(sv.svEntities+139,0,6*sizeof(sv.svEntities[0]));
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
    assert(CD_Associated(&actor)&&CD_QueryResourcesValid(&actor)&&CS_ModelLaneCurrent(144));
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
    cod1DObjInstances[144]=NULL;memset(cod1DObjResources,0,sizeof(cod1DObjResources));
    mounted=scene=0;
}
