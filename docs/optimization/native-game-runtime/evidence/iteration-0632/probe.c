/* Include the unchanged map-clock driver in this TU, on the same
 * test-owned frame cursor as the rest of the map controller. */
#define G_Cod1GscMapClockCurrent ProbeClockCurrent
#define G_Cod1GscMapClockDeliver ProbeClockDeliver
#define trap_Cod1SpatialPointSight ObservedPoint
#define G_Cod1MapAttachment GuardAttachment
#define trap_GetConfigstring ModelConfig
#define trap_Cod1ModelResourceReference ModelResource
#define trap_Cod1ActorRegisteredModelsApply RegisteredApply
#define G_Cod1DirectFogVisibility ProbeFog
/* Production entity host and callbacks, controlled early map and selection. */
#define MapSessionControllerTouch GuardTouch
#define G_Cod1MapControllerUpdate GuardUpdate
#define G_Cod1MapStepView GuardStep
#define G_Cod1MapStartView GuardStart
#define G_Cod1MapControllerSelection GuardSelection
#define G_Cod1MapPrefixView LocalPrefixView
#define gsc_session_spawn_issued_owner_program ProbeIssued
#define G_Cod1SpawnerIntakeIdentity ProbeIntake
#define G_Cod1MapReceiverView ObserveView
#define G_Cod1GscPreparedActorLeaves ProbeLeaves
#define G_Cod1GscPreparedBankLive ProbeBankLive
#define G_Cod1GscPreparedBankCurrent ProbeBankCurrent
#define G_Cod1GscPreparedBankCopy ProbeBankCopy
#define G_Cod1GscFeature47 ProbeFeature
#define G_Cod1MapEntities ProbeMapEntities
#include "gsc_host/g_cod1_entity_host.c"
#undef MapSessionControllerTouch
#include <assert.h>
extern int modelTrial;
extern void WorldBase(cod1ModelResourceReference_t*,cod1DObjSummary_t*);
extern int WorldApply(const cod1ActorRegisteredModelsApply_t*,cod1ActorModelApplyResult_t*);
extern int SV_Cod1ModelResourceReference(const cod1ModelResourceReference_t*,cod1ModelResourceReference_t*);
extern void SV_GetConfigstring(int,char*,int);
void ModelConfig(int n,char*b,int size){
    assert(modelTrial);SV_GetConfigstring(n,b,size);
}
int ModelResource(const cod1ModelResourceReference_t*q,cod1ModelResourceReference_t*out){
    assert(modelTrial);return SV_Cod1ModelResourceReference(q,out);
}
int RegisteredApply(const cod1ActorRegisteredModelsApply_t*q,cod1ActorModelApplyResult_t*out){
    extern int modelFault;
    assert(modelTrial);
    if(modelFault==13&&cod1ControllerAnimation.vm_running){
        cod1ActorRegisteredModelsApply_t changed=*q;
        ++changed.model.previousTopologySerial;
        int rc=WorldApply(&changed,out);assert(rc==COD1_DOBJ_STALE);
        return rc;
    }
    return WorldApply(q,out);
}
static void onSightRead(void);
extern int pointCase,pointFault,enemyTrial;
extern int sightTrial;
#include "filesystem.inc"
qboolean ProbeMapEntities(void){return qtrue;}
static struct {uint64_t id,epoch,receipt;int prepared,cancelled,attempted,consumed;} gscTestEarlyProgram;
static int gscVehicleFramesSelected,gscTestPreparingEarly,gscTestStopRequested;
static GscSession *gscTestSession;
static uint64_t gscTestId;
int MapCurrent(uint64_t);
#define GscCampaignProgramCurrent MapCurrent
#undef G_Cod1MapReceiverView
#define G_Cod1MapReceiverView ObserveView
#undef G_Cod1MapControllerSelection
#define G_Cod1MapControllerSelection LocalControllerSelection
#undef G_Cod1MapStartView
#define G_Cod1MapStartView LocalStartView
#undef G_Cod1MapStepView
#define G_Cod1MapStepView LocalStepView
#undef G_Cod1MapControllerUpdate
#define G_Cod1MapControllerUpdate LocalUpdateView
#undef G_Cod1MapAttachment
#define G_Cod1MapAttachment LocalAttachment
#include "bridge.inc"
#include "g_cod1_native_thread_frame_policy.h"
static int gscTestCompleted,retiredPlan;
static uint64_t gscVehicleBankEpoch;
static struct {int nativeThreads;}gscTestTurret;
enum{NATIVE_CURRENT=10,NATIVE_EXCLUSIVE,GSC53_CURRENT,GSC53_EXCLUSIVE};
typedef struct {int consumed;}GscPlaybackCursor;
static int framesOutside,factories,phases[2],playbacks,pauses;
static int GscTestFrameSelectionRetired(void){return retiredPlan;}
static int GscTestEarlyCurrent(void){abort();}
static int GscTestNativeFrameError(char*e,size_t c,const char*reason){
    if(c&&e)snprintf(e,c,"%s",reason);
    return 0;
}
static int GscVehicleFrames(int now,int(*cur)(void*),void*p,
                             int(*note)(void*,const GscEntityRef*,const char*),void*ctx){
    assert(p==ctx&&cur(p)&&now==level.time);++framesOutside;return 1;
}
static int GscTurretFactoryFrames(int now,int(*cur)(void*),void*p){
    assert(cur(p)&&now==level.time);++factories;return 1;
}
static int GscProfilePhase53(GscSession*s,uint64_t id,uint64_t gen,int exclusive,
                             int(*expired)(void),char*e,size_t n,int label){
    assert(label==(exclusive?GSC53_EXCLUSIVE:GSC53_CURRENT));
    ++phases[exclusive];
    int ok=gsc_session_r237_frame_phase_slice(s,id,gen,exclusive,expired,e,n);
    if(!ok){
        extern void record_cause(const char*);
        record_cause(e);
    }
    return ok;
}
static int GscPlaybackFrame(GscPlaybackCursor*p,uint64_t generation,int(*expired)(void),char*e,size_t n){
    assert(!p->consumed&&generation&&!expired);++playbacks;p->consumed=1;return 1;
}
static unsigned notes,wakes;
static char lastPayload[128];
static unsigned endNotes,endWakes;
static int endTrace;
extern int again,pairClock;
static unsigned otherEnd,releasedMain,nextNoteCount;
static int primary,entered,resumed,phaseErrors;
static char cause[GSC_SESSION_ERROR_CAP];
void record_cause(const char*e){
    assert(again&&e&&*e&&strlen(e)<sizeof(cause)&&!phaseErrors++);
    strcpy(cause,e);
}
static int endSignal(GscSession*s,uint64_t id,const GscEntityRef*owner,const char*event,
                    const GscEventValue*values,size_t count,int*awakened,char*e,size_t size){
    assert(endTrace&&owner->slot==144+!!(pairClock&&endNotes)&&owner->generation==3&&count==1&&values->kind==GSC_EVENT_STRING);
    assert(!strcmp(event,"sample")&&values->string[0]&&strlen(values->string)<sizeof(lastPayload));
    C1MCReply alien={0};
    assert(!G_Cod1ActorMapClock(&gscFrameCursor.mapClock.q,&alien));
    int ok=gsc_session_notify_entity_with_payload(s,id,owner,event,values,count,awakened,e,size);
    printf("end branch=%d at=%d payload=%s woken=%d ok=%d\n",again,level.time,values->string,*awakened,ok);
    assert(ok==1&&*awakened>=0&&*awakened<=(again>1?2:1));
    strcpy(lastPayload,values->string);++endNotes;endWakes+=*awakened;
    return ok;
}
static int notified(GscSession*s,uint64_t id,const GscEntityRef*owner,const char*event,
                    const GscEventValue*values,size_t count,int*awakened,char*e,size_t size){
    if(endTrace&&cod1Actors->scriptedController.selectionSerial==2){
        const unsigned n=cod1NormalRecords[0]->value.clip;
        const c1anm14Metadata_t*m=cod1LocoResources.metadata[n];
        assert(!nextNoteCount++&&owner->slot==144&&owner->generation==3&&count==1);
        assert(!strcmp(event,"sample")&&values->kind==GSC_EVENT_STRING&&m&&m->authoredCount==1);
        assert(!strcmp(values->string,m->payload[0]));
        int ok=gsc_session_notify_entity_with_payload(s,id,owner,event,values,count,awakened,e,size);
        assert(ok==1&&!*awakened);
        printf("second-note clip=%u at=%d listeners=%d\n",n,level.time,*awakened);
        return ok;
    }
    if(endTrace)return endSignal(s,id,owner,event,values,count,awakened,e,size);
    assert(owner->slot==144&&owner->generation==3&&count==1&&values->kind==GSC_EVENT_STRING);
    assert(!strcmp(event,"phase_probe")&&values->string[0]&&strlen(values->string)<sizeof(lastPayload));
    C1MCReply alien={0};
    assert(!G_Cod1ActorMapClock(&gscFrameCursor.mapClock.q,&alien));
    int ok=gsc_session_notify_entity_with_payload(s,id,owner,event,values,count,awakened,e,size);
    assert(ok==1&&*awakened>=0&&*awakened<=1);
    strcpy(lastPayload,values->string);++notes;wakes+=*awakened;
    return ok;
}
#define gsc_session_notify_entity_with_payload notified
extern int worldFault;
static int postDrift,requested,unchanged;
static unsigned worldOrigin,worldAngle;
static void link_observe(int result){
    if(!worldFault||worldFault<6)return;
    assert(result==COD1_SPATIAL_OK&&!postDrift++);
    switch(worldFault){
    case 6:++cod1Actors->dobj.summary.topologySerial;break;
    case 7:g_entities[144].r.absmin[0]+=1;break;
    case 8:++g_entities[144].r.linkcount;break;
    case 9:++gscFrameCursor.mapClock.q.binding.resources.scripted;break;
    case 10:++cod1Actors->defaults.cell0774;break;
    default:abort();
    }
}
static GscActorControllerPrefixRun observedRun;
static int attemptUpdate;
#include "touch.inc"
static int watch_controller(GscSession*s,uint64_t id,const GscEntityRef*owner,uint64_t serial,uint64_t generation,
        GscActorControllerPrefixRun*out,char*e,size_t size){
    int ok;
    ++attemptUpdate;memset(&observedRun,0,sizeof(observedRun));
    vec3_t origin,angles;
    gentity_t*entity=g_entities+owner->slot;
    int calls=linkCalls,count=entity->r.linkcount;
    VectorCopy(entity->r.currentOrigin,origin);VectorCopy(entity->r.currentAngles,angles);
    ok=gsc_session_r243_controller_prefix(s,id,owner,serial,generation,out,e,size);
    if(ok){
        const int position=!VectorCompare(origin,entity->r.currentOrigin);
        const int rotation=!VectorCompare(angles,entity->r.currentAngles);
        const int moved=position||rotation;
        assert(linkCalls==calls+moved&&entity->r.linkcount==count+moved);
        if(moved){++requested;worldOrigin+=position;worldAngle+=rotation;}
        else ++unchanged;
        observedRun=*out;
    }
    return ok;
}
#define gsc_session_r243_controller_prefix watch_controller
#include "driver.inc"
#undef gsc_session_r243_controller_prefix
#undef gsc_session_notify_entity_with_payload
static int pauseFrame(void){++pauses;return 1;}
#undef G_Cod1MapReceiverView
#define G_Cod1MapReceiverView ProbeMapReceiverView
static cod1ActorLease_t lease;
static cod1ActorBankOwner_t bank;
static GscActorCatalogView ready;
int validations,accepted,invokes,injected,mode;
extern int wide,fault,variant,placedFlow;
int startNow(void);
void beginRow(cod1ActorLease_t);
void endRow(void);
static int installed,observed,expired,rejected,withModel,lookCount,visited;
static int(*oldCurrent)(void*);
static void*oldCtx;
static const GscActorLookRequest*borrow;
static const uint16_t*slots;
static uint64_t identity;
static const void*storage;
static void checkCallback(int(*cur)(void*),void*p){
    assert(cur&&cur(p)==1&&p);
    if(oldCurrent){assert(oldCtx!=p&&!oldCurrent(oldCtx));++expired;}
    oldCurrent=cur;oldCtx=p;
}
extern void WorldBrush(int,int);
extern int checkContacts;
void contactClose(void);
void contactIdle(void);
static int audition,ctCase,checks,nearby,normalBoxes,normalAreas;
static void box_test(int*n,int*items){
    int seen=0,i;
    assert(*n>=1&&*n<=3);
    for(i=0;i<*n;i++){
        assert(items[i]>=141&&items[i]<=144);
        seen|=1<<(items[i]-141);
    }
    assert(seen&8);
    if(touchTrial){assert((seen&9)==9);++normalBoxes;return;}
    if(checkContacts>=2){
        assert(seen==(checkContacts==2?13:checkContacts==3?14:12));
        if(checkContacts==8)items[1]=items[0];
        if(checkContacts==9)--*n;
        return;
    }
    if(!audition){
        assert(*n==1||(checkContacts&&*n==2&&seen==12));
        ++normalBoxes;nearby+=*n==2;return;
    }
    assert(seen==(ctCase==0?13:ctCase<=3?14:12));
    if(ctCase==7)--*n;
    if(ctCase==8)items[1]=items[0];
    if(ctCase==17)++g_entities[143].r.absmax[1];
}
static int contactCurrent(void*p);
static void area_test(int*status,int*items,int*n){
    assert(*status==COD1_SPATIAL_OK);
    if(touchTrial){
        assert(!*n);++normalAreas;
        if(touchFault==13&&areas==1){++tip;*n=1;items[0]=141;}
        if(touchFault==14&&areas==1){++tip;g_entities[141].r.currentAngles[0]=4;}
        if(touchFault==15&&areas==2){++tip;touchReplace();}
        if(touchFault==16&&areas==2){++tip;*n=1;items[0]=141;}
        return;
    }
    if(checkContacts>=2){
        if(checkContacts==3){assert(*n==1&&items[0]==142);return;}
        assert(!*n);
        if(checkContacts==4&&areas==1)++cod1EntityGeneration[143];
        if(checkContacts==5&&areas==2)++gscFrameCursor.mapClock.q.binding.resources.scripted;
        if(checkContacts==6&&areas==2){*n=1;items[0]=143;}
        if(checkContacts==7&&areas==1)assert(!G_Cod1MapEmptyContacts(&lease,1,contactCurrent,&lease));
        return;
    }
    if(!audition){assert(!*n);++normalAreas;return;}
    if(ctCase>=1&&ctCase<=3){assert(areas==1&&*n==1&&items[0]==142);return;}
    assert(!*n);
    if(ctCase==9&&areas==1)++cod1EntityGeneration[143];
    if(ctCase==10&&areas==2)++g_entities[143].s.density;
    if(ctCase==11&&areas==1){items[0]=143;*n=1;}
    if(ctCase==12&&areas==2)*status=COD1_SPATIAL_STALE;
    if(ctCase==18&&areas==1)g_entities[143].r.contents=CONTENTS_TRIGGER;
    if(ctCase==19&&areas==2){items[0]=144;*n=1;}
}
static int contactCurrent(void*p){
    assert(p==&lease&&checks<3);++checks;
    if(ctCase==13&&checks==2)return 0;
    if(ctCase==14&&checks==2)assert(!G_Cod1MapEmptyContacts(&lease,1,contactCurrent,&lease));
    return 1;
}
static void controlAreas(void){
    if(!checkContacts||touchTrial)return;
    const gentity_t*e=g_entities+144;
    gentity_t*hit=g_entities+142,*zero=g_entities+143;
    assert(zero->r.linked&&!zero->r.contents&&hit->r.contents==0x1c0000);
    if(checkContacts>=2){
        if(checkContacts!=2){
            WorldBrush(141,0);g_entities[141].inuse=qfalse;++cod1EntityGeneration[141];
        }
        if(checkContacts==3){
            VectorCopy(e->r.currentOrigin,hit->r.currentOrigin);WorldBrush(142,1);
        }
        return;
    }
    const int expected[20]={1,1,1,1,2,2,2,0,0,1,2,1,2,1,1,0,0,0,1,2};
    int successes=0,calls=0,allBoxes=0,allAreas=0;
    audition=1;
    for(ctCase=0;ctCase<20;ctCase++){
        cod1ActorLease_t given=lease;
        if(ctCase==1||ctCase==4){
            VectorCopy(e->r.currentOrigin,hit->r.currentOrigin);
            hit->r.currentOrigin[1]+=ctCase==1?45.f:46.f;
            WorldBrush(142,1);
            assert(hit->r.absmin[1]==e->r.currentOrigin[1]+(ctCase==1?40.f:41.f));
        }
        boxes=areas=checks=checksumReads=0;
        if(ctCase==15)++given.serial;
        if(ctCase==16)++zero->spawnflags;
        int ok=G_Cod1MapEmptyContacts(&given,ctCase?1+(ctCase-1)%3:2,contactCurrent,&lease);
        assert(ok==(ctCase>=4&&ctCase<=6));
        assert(areas==expected[ctCase]&&boxes==(ctCase!=15&&ctCase!=16)&&!checksumReads);
        assert(checks==boxes+areas);contactIdle();
        successes+=ok;calls+=checks;allBoxes+=boxes;allAreas+=areas;
        if(!ctCase){
            WorldBrush(141,0);g_entities[141].inuse=qfalse;++cod1EntityGeneration[141];
        }
        if(ctCase==9)--cod1EntityGeneration[143];
        if(ctCase==10)--zero->s.density;
        if(ctCase==16)--zero->spawnflags;
        if(ctCase==17)--zero->r.absmax[1];
        if(ctCase==18)zero->r.contents=0;
    }
    VectorCopy(e->r.currentOrigin,hit->r.currentOrigin);hit->r.currentOrigin[1]-=8192;
    WorldBrush(142,1);
    boxes=areas=checks=checksumReads=audition=0;
    printf("contacts records=5 rejected=7 cases=20 accepted=%d boxes=%d areas=%d current=%d projected=1 edge=3 beyond=3\n",successes,allBoxes,allAreas,calls);
}
static float nearInput,farInput;
static int resourceRead(const char*path,char*data,int cap){
    assert(!strncmp(path,"weapons/sp/probe_",17));
    return snprintf(data,cap,"WEAPONFILE\\aiEffectiveRange\\%.3f\\aiMissRange\\%.3f",nearInput,farInput);
}
static void metadata(cod1ActorRecord_t*a,unsigned i,float low,float high){
    nearInput=low;farInput=high;
    a->scriptStrings.weaponPresent=1;
    sprintf(a->scriptStrings.weapon,"probe_%u",i);
    assert(CW_AddFamily(resourceRead,a->scriptStrings.weapon)>=0);
    a->scriptStrings.weapon[0]='P';
    assert(CW_Find(a->scriptStrings.weapon)>=0);
}
static cod1ActorLease_t playerPair;
static gclient_t client;
extern int sightTrial;
static int sightReads,fogReads;
static void damageSight(C1ActorSight*o,int code){
 switch(code){
 case 1:++cod1Sentients[1].observation54;break;
 case 2:++cod1Actors->defaults.cell0774;break;
 case 3:++client.ps.viewheight;break;
 case 4:++g_entities[0].r.currentOrigin[1];break;
 case 5:++cod1EntityGeneration[0];break;
 case 6:++cod1MapTrees.projection[0].record;break;
 case 7:++cod1MapTrees.generation;break;
 case 8:++cod1LocoResources.revision;break;
 case 9:++cod1FaceFrames->gameFrame;break;
 case 10:cod1SpawnControllerScope.active=1;break;
 case 11:++cod1ActorRegisteredModels[5].epoch;break;
 case 12:++cod1ActorXAnim->identity;break;
 case 13:++cod1GenericMapPeer;break;
 case 14:++cod1ActorEyes->tick;break;
 case 15:++cod1Actors->scriptedController.initTask;break;
 case 16:++cod1Actors->nativeVisibilityQueriesF0;break;
 case 17:assert(!ActorSpawnNative6AA70(&lease,NULL,0)&&o->cancelled);break;
 case 18:++cod1GenericMapOwner.early;break;
 case 19:++level.time;break;
 case 20:++cod1Actors->assignedModel.registration.lease.serial;break;
 case 24:++gscFrameCursor.mapClock.q.binding.resources.scripted;break;
 case 25:++cod1ControllerOperation.stage->defaults.cell0774;break;
 case 26:{
  GscEntityRef ref=playerPair.entity;
  uint64_t serial=playerPair.serial;
  assert(G_Cod1ActorRelease(&playerPair,NULL,0));
  cod1EntityGeneration[0]=++ref.generation;
  assert(G_Cod1PlayerSentientReserve(&ref,&playerPair,NULL,0)&&playerPair.sentientIndex==2&&serial!=playerPair.serial);
  break;
 }
 case 28:++cod1NormalRecords[0]->revision;break;
 }
}
static void onSightRead(void){
 C1ActorSight*o=cod1Sight;
 assert(ActorSightPrivate(o,sizeof(*o))&&G_Cod1EntityStorageProtected(o,sizeof(*o)));
 assert(o->update&&ActorSightPrivate(o->update,sizeof(*o->update))&&G_Cod1EntityStorageProtected(o->update,sizeof(*o->update)));
 assert(!cod1SpawnControllerScope.active&&!cod1PlacedControllerScope.active&&o->update->owner==&cod1ControllerOperation);
 assert(!ActorThreatMapOwner(&lease)&&!ActorMapThreatSelect(o->update,&lease,1,2));
 assert(!ActorMapThreatSelect(o->update,&cod1ControllerOperation.lease,1,2));
 assert(o->ref&&ActorSightCurrent(o)&&cod1FaceTagOperation&&ActorSightTagOwned(cod1FaceTagOperation,NULL)&&cod1FaceTagOperation->sourceRevision==o->loco);
 C1FActorTagCall copy=*cod1FaceTagOperation;
 copy.borrowed=&copy.actor;
 assert(!ActorSightTagOwned(&copy,NULL));
 copy=*cod1FaceTagOperation;copy.context=&copy;
 assert(!ActorSightTagOwned(&copy,NULL));
 if(++sightReads!=1)return;
 damageSight(o,sightTrial);
}
static unsigned pointCalls;
static int pointOld,pointOutput,pointStart;
static float pointFrom[3],pointTo[3];
static c1per14Row_t pointBefore;
static int expectedPoint(void){
 return pointCase==3||pointCase==5||pointCase==9?2:
        pointCase==4||pointCase==10?-1:pointCase==6?1:0;
}
static int pointMutation(void){
 static const int ids[]={1,2,3,4,5,6,7,9,12,14,15,17,19,25,26};
 return pointFault>=8&&pointFault<=22?ids[pointFault-8]:0;
}
extern int WorldPoint(const cod1SpatialTraceQuery_t*,int,int*,int);
int ObservedPoint(const cod1SpatialTraceQuery_t*q,int old,int*out){
 C1ActorSight*o=cod1Sight;
 C1ControllerOperation*owner=&cod1ControllerOperation;
 cod1ActorRecord_t*a=cod1Actors;
 int rc,prior,guard=pointCase?pointFault:4;
 uint32_t attempt=pointCalls++;
 assert((pointCase||sightTrial==23)&&q&&out&&*out==INT_MIN);
 assert(o&&o->update&&o->update->owner==owner&&o->queryIssued&&ActorSightCurrent(o));
 assert(a->nativeVisibilityQueriesF0==attempt&&o->actor.nativeVisibilityQueriesF0==attempt&&
        owner->before->nativeVisibilityQueriesF0==attempt&&owner->stage->nativeVisibilityQueriesF0==attempt);
 assert(!memcmp(&a->observations.row[1],&pointBefore,sizeof(pointBefore)));
 memcpy(&prior,&pointBefore.word[4],sizeof(prior));assert(old==prior);
 assert(!attempt||old==expectedPoint());
 assert(!attempt||cod1ActorEyes->tick==level.time-50);
 assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q));
 assert(q->passEntity[0]==144&&q->passEntity[1]==0&&q->contentsMask==0x0280d003u);
 for(unsigned k=0;k<3;k++)assert(!q->mins[k]&&!q->maxs[k]&&isfinite(q->start[k])&&isfinite(q->end[k]));
 assert(q->start[0]<170&&q->end[0]>512&&q->end[0]<530&&q->end[1]<0&&q->end[1]>-17);
 assert(q->end[2]>45&&q->end[2]<61);
 memcpy(pointFrom,q->start,12);memcpy(pointTo,q->end,12);pointOld=old;
 rc=WorldPoint(q,old,out,guard);dllEntry(filesystem);
 pointOutput=*out;
 assert(ActorSightCurrent(o)&&!memcmp(&a->observations.row[1],&pointBefore,sizeof(pointBefore)));
 if(guard>=1&&guard<=4){
  assert(rc==COD1_SPATIAL_UNAVAILABLE&&*out==INT_MIN);return rc;
 }
 assert(rc==COD1_SPATIAL_OK&&*out==expectedPoint());
 if(pointFault==5)return COD1_SPATIAL_STALE;
 if(pointFault==6)((cod1SpatialTraceQuery_t*)q)->passEntity[0]=143;
 if(pointFault==7)*out=-2;
 if(pointMutation())damageSight(o,pointMutation());
 return rc;
}
static void recover(void){
 switch(pointMutation()?pointMutation():sightTrial){
 case 1:--cod1Sentients[1].observation54;break;
 case 2:--cod1Actors->defaults.cell0774;break;
 case 3:--client.ps.viewheight;break;
 case 4:--g_entities[0].r.currentOrigin[1];break;
 case 5:--cod1EntityGeneration[0];break;
 case 6:--cod1MapTrees.projection[0].record;break;
 case 7:--cod1MapTrees.generation;break;
 case 8:--cod1LocoResources.revision;break;
 case 9:--cod1FaceFrames->gameFrame;break;
 case 10:cod1SpawnControllerScope.active=0;break;
 case 11:--cod1ActorRegisteredModels[5].epoch;break;
 case 12:--cod1ActorXAnim->identity;break;
 case 13:--cod1GenericMapPeer;break;
 case 14:--cod1ActorEyes->tick;break;
 case 15:--cod1Actors->scriptedController.initTask;break;
 case 16:--cod1Actors->nativeVisibilityQueriesF0;break;
 case 18:--cod1GenericMapOwner.early;break;
 case 19:--level.time;break;
 case 20:--cod1Actors->assignedModel.registration.lease.serial;break;
 case 24:--gscFrameCursor.mapClock.q.binding.resources.scripted;break;
 case 23:if(pointFault==24)--cod1EntityGeneration[0];break;
 case 27:--cod1EntityGeneration[0];break;
 case 28:--cod1NormalRecords[0]->revision;break;
 }
}
qboolean ProbeFog(cod1DirectFogVisibility_t*out){
 assert(cod1Sight&&ActorSightCurrent(cod1Sight));++fogReads;
 memset(out,0,sizeof(*out));out->distance=15000;out->squared=225000000.0f;
 if((sightTrial==27||pointFault==24)&&fogReads==2)++cod1EntityGeneration[0];
 if(sightTrial==21)return qfalse;
 if((sightTrial==22||pointFault==23)&&fogReads==2)out->retained[0]='x';
 return qtrue;
}
/* A second collection path walks live sparse slots in slot order.
 * Follow actual parent chains back to the root and resolve the clips from
 * their catalog entries. There is deliberately no source-pose packet. */
static void confirmHead(const C1ActorEyeCache*eye,unsigned ordinal){
 const c1XAnimTree_t*t=&cod1ActorXAnim[0].tree;
 const C1FActorTagResource*m=cod1FaceTagResources;
 c1ast14Bank_t bank={0};
 c1ast14Node_t node[C1AST14_NODES];
 c1ab14Accumulator_t accum[128];
 c1aw14Pose_t pose;
 c1asp14Packet_t packet;
 float controller[6],matrix[16],origin[3],heading[3];
 int bone=-1,matched=0;
 unsigned count=0;
 assert(m&&m->full&&t->live<=C1AST14_NODES&&!ActorSourcePoseCollect(cod1GenericActors,&packet,NULL));
 assert(c1asp14Definition[ordinal].leaf==-2);
 bank.bones=m->full->assembly->topology.boneCount;
 assert(bank.bones==(modelTrial?cod1Actors->dobj.summary.boneCount:73)&&(bone=C1AT14_Find(m->full->assembly,"BIP01 HEAD"))>=0);
 for(unsigned slot=0;slot<=t->high;slot++){
  const c1XAnimRow_t*row=slot?t->rows+slot:C1XAnimGet(t,0);
  if(!row||!row->generation||(slot&&!row->ordinal))continue;
  const unsigned n=row->ordinal;
  const c1XAnimRow_t*ancestor=row;
  for(unsigned depth=0;ancestor&&ancestor->server.currentWeight>0&&ancestor->ordinal;depth++){
   assert(depth<32);
   ancestor=C1XAnimGet(t,cod1GenericDefinitions[ancestor->ordinal].parent);
  }
  if(!ancestor||!ancestor->server.currentWeight)continue;
  c1ast14Node_t*v=node+count++;
  v->ordinal=n;v->currentWeight=row->server.currentWeight;v->parent=v->leaf=-1;v->phase=0;
  if(!cod1GenericDefinitions[n].children){
   assert(bank.count<C1AST14_LEAVES);
   if(n==ordinal)++matched;
   bank.clip[bank.count]=cod1LocoResources.leaf[n].body;
   assert(C1AD14_Map(m->full,bank.clip[bank.count],bank.map[bank.count]));
   v->leaf=(int)bank.count++;v->phase=row->server.phase;
  }
 }
 assert(matched==1&&count>1&&!node[0].ordinal);
 for(unsigned i=1;i<count;i++){
  unsigned parent=cod1GenericDefinitions[node[i].ordinal].parent;
  for(unsigned j=0;j<count;j++)if(node[j].ordinal==parent)node[i].parent=j;
  assert(node[i].parent>=0);
 }
 assert(C1AST14_Sample(&bank,node,count,accum,128)&&ActorPronePosePacket(cod1Actors,level.time,controller));
 assert(C1APP14_Apply(m->full,controller,accum,bank.bones)&&C1AD14_Build(m->full,accum,bank.bones,&pose));
 const gentity_t*e=g_entities+lease.entity.slot;
 assert(C1AW584_TagMatrix(&pose,e->r.currentOrigin,e->r.currentAngles,bone,matrix));
 assert(ActorEyeMatrixOrigin(matrix,origin)&&ActorEyeHeading(matrix,heading));
 assert(!memcmp(origin,eye->origin,sizeof(origin))&&!memcmp(heading,eye->forward,sizeof(heading)));
 printf("compare tree=%u retained=%u leaves=%u missing=%u bones=%u slot=%u\n",t->live,count,bank.count,ordinal,bank.bones,(unsigned)bone);
}
static int chosen(void){return sightTrial<=-7&&sightTrial>=-10;}
static void givePlayer(void){
 cod1ActorRecord_t*a=cod1Actors;
 cod1SentientRecord_t*s=cod1Sentients;
 GscEntityRef ref={77,0,9};
 assert(!cod1ActorEyes->valid&&!cod1Sight&&!cod1FaceTagResources&&!cod1ControllerOperation.busy);
 sightReads=fogReads=0;
 memset(&client,0,sizeof(client));memset(g_entities,0,sizeof(*g_entities));
 level.clients=&client;level.maxclients=1;client.pers.connected=CON_CONNECTED;
 client.ps.viewheight=60;client.ps.viewangles[YAW]=45;client.ps.leanf=.37f;
 client.ps.stats[STAT_COD1_EDGES]|=COD1_LEAN_ACTIVE;
 g_entities->inuse=qtrue;g_entities->client=&client;cod1EntityGeneration[0]=ref.generation;
 assert(G_Cod1PlayerSentientReserve(&ref,&playerPair,NULL,0)&&playerPair.sentientIndex==1);
 s[0].defaults.team=sightTrial<0&&!(sightTrial&1)?2:1;
 s[1].defaults.team=3-s[0].defaults.team;
 s[1].observation54=13;s[1].observation58=0x71;
 g_entities->r.currentOrigin[0]=512.0f;
 a->defaults.allocation.maxsightdistsqrd=64.0f;
 a->defaults.allocation.visibilitythreshold=.5f;
 a->nativeVisibilityQueriesF0=0xffffffff;
 a->nativeThreatCount7c8=5;
 if(sightTrial<=-7){
  assert(ActorObservationWriteBody(&lease,s+1,&playerPair));
  a->observations.row[1].word[4]=0x1234;
  a->observations.row[1].word[7]=7;
  a->defaults.allocation.visibilitythreshold=0;
  s[0].rawGoal.entityGoal=ref;
  a->rawGoalCell07e4=0xadcd1100;
  CW_ResetRegistry();metadata(a,0,500,1300);
  s[0].defaults.scariness=1.0f;
  g_cod1PlayerNearAccuracy.value=.5f;g_cod1PlayerNearRange.value=800;
  g_cod1PlayerFarAccuracy.value=.1f;g_cod1PlayerFarRange.value=2000;
  if(sightTrial==-10)a->scriptedController.timer34=level.time-1;
  if(sightTrial==-11)g_entities->flags|=FL_NOTARGET;
  if(sightTrial==-12)s[1].ignoreMe30=1;
 }
 if(sightTrial==23)a->defaults.allocation.maxsightdistsqrd=a->defaults.allocation.fovcosine=0;
 if(pointCase){
  a->defaults.allocation.maxsightdistsqrd=pointCase==12?0.f:4194304.f;
  a->defaults.allocation.fovcosine=0;
  a->defaults.allocation.visibilitythreshold=(pointCase==9||pointCase==10)?0:pointCase==11?1.25f:.5f;
  if(!pointFault){
   a->observations.row[1].word[4]=pointCase==6?1:0x1234;
   if(pointCase==2)a->observations.row[1].word[0]=0x12340000;
  }
 }
 pointCalls=0;pointOld=0;pointOutput=INT_MIN;
 pointBefore=a->observations.row[1];
 pointStart=level.time;
 assert(s[0].enemyKnown&&!s[0].enemy.epoch&&!s[0].nativeEnemyDeadline38&&!s[1].nativeAttackers3c);
}
static unsigned bword(float f){unsigned v;memcpy(&v,&f,4);return v;}
static void inspectPoint(unsigned ordinal,int second){
 const cod1ActorRecord_t*a=cod1Actors;
 const cod1SentientRecord_t*s=cod1Sentients;
 const C1ActorEyeCache*eye=cod1ActorEyes;
 const uint32_t*w=a->observations.row[1].word;
 const int raw=expectedPoint();
 const uint32_t passed=(!raw&&pointCase!=11)||pointCase==9||pointCase==10;
 const uint32_t value=bword(raw?0.f:1.f);
 assert(pointCalls==second+1&&a->nativeVisibilityQueriesF0==(unsigned)second);
 if(pointFault){
  assert(!second&&!pointOld&&!memcmp(w,pointBefore.word,sizeof(pointBefore)));
  assert(!eye->valid&&pointOutput==(pointFault<=4?INT_MIN:0));
 }else{
  c1per14Row_t r=pointBefore;
  const uint32_t stamp=(uint32_t)level.time;
  assert(eye->valid&&eye->direction&&eye->tick==level.time&&!memcmp(&eye->lease,&lease,sizeof(lease)));
  assert(!memcmp(pointFrom,eye->origin,sizeof(pointFrom))&&sightReads==2);
  assert(fogReads==(pointCase==12?0:2*(1+second)));
  confirmHead(eye,ordinal);
  assert(pointOutput==raw&&pointOld==(second?raw:pointCase==6?1:0x1234));
  assert(ActorVisibilityBinding(a,&playerPair)&&a->observationTargets[1].serial==playerPair.serial);
  r.word[0]=(r.word[0]&0xffffff00u)|passed;
  r.word[1]=value;r.word[2]=stamp;memcpy(r.word+4,&raw,sizeof(raw));
  if(passed){
   c1per14Observation_t o={0};o.time=stamp;o.sentient54=13;o.sentient58=0x71;
   memcpy(o.observerOrigin,g_entities[144].r.currentOrigin,12);memcpy(o.targetOrigin,g_entities[0].r.currentOrigin,12);
   r.word[3]=stamp;r.word[7]=0;C1PER14_Observe(&r,&o);
  }
  assert(!memcmp(w,r.word,sizeof(r))&&w[6]==(passed?stamp:(unsigned)pointStart)&&w[7]==(passed?0:7));
  assert(a->rawGoalCell07e4==(0xadcd1100u|passed)&&a->goalObservationTail[0]==value&&
    a->goalObservationTail[1]==stamp&&a->goalObservationTail[2]==(passed?stamp:0));
  if(enemyTrial){
   const int drop=enemyTrial>4?2:22,linked=second!=drop;
   int until=second>drop?level.time+1000:second<20&&linked?pointStart+1000:0;
   assert(level.time==pointStart+50*second&&s[0].nativeEnemyDeadline38==until);
   assert(a->nativeThreatCount7c8==0&&s[1].nativeAttackers3c==(unsigned)linked);
   if(linked)assert(ActorRefEqual(&s[0].enemy,&playerPair.entity));else assert(!s[0].enemy.epoch);
  }else if(chosen()){
   assert(ActorRefEqual(&s[0].enemy,&playerPair.entity)&&s[0].nativeEnemyDeadline38==level.time+1000);
   assert(s[1].nativeAttackers3c==1&&!a->nativeThreatCount7c8);
  }else assert(!s[0].enemy.epoch&&!s[0].nativeEnemyDeadline38&&!s[1].nativeAttackers3c&&a->nativeThreatCount7c8==5);
  pointBefore=r;
 }
 printf("point-proof case=%d fault=%d frame=%d t=%d leaf=%u old=%d raw=%d tried=%u pass=%u value=%08x row=%u last=%u body=%u forget=%u chosen=%d fog=%d from=%08x,%08x,%08x to=%08x,%08x,%08x\n",
    pointCase,pointFault,second,level.time,ordinal,pointOld,pointOutput,a->nativeVisibilityQueriesF0,
    w[0],w[1],w[2],w[3],w[6],w[7],!!s[0].enemy.epoch,fogReads,bword(pointFrom[0]),bword(pointFrom[1]),
    bword(pointFrom[2]),bword(pointTo[0]),bword(pointTo[1]),bword(pointTo[2]));
}
static void inspectSight(unsigned ordinal,int second){
 const cod1ActorRecord_t*a=cod1Actors;
 const cod1SentientRecord_t*s=cod1Sentients;
 const C1ActorEyeCache*eye=cod1ActorEyes;
 const uint32_t*w=a->observations.row[1].word;
 const int passed=sightTrial<=-7;
 assert(!cod1Sight&&!cod1FaceTagBusy&&!cod1FaceTagOperation&&!cod1ControllerOperation.busy);
 assert(!remaining&&opened==readsDone&&opened==closed);
 assert(!ActorThreatMapOwner(&lease)&&!ActorMapPerceptionRun(&cod1ControllerOperation,NULL,0));
 if(pointCase)inspectPoint(ordinal,second);
 if(sightTrial>0){
  assert(!eye->valid&&!s[0].enemy.epoch&&!s[1].nativeAttackers3c);
  assert(!a->observationTargets[1].serial&&!a->observationTargets[1].owner.epoch);
  for(unsigned j=0;j<C1PER14_WORDS;j++)assert(!w[j]);
  if(sightTrial==26||pointMutation()==26){
   assert(ActorLeaseValid(&playerPair)&&!s[2].nativeAttackers3c&&!a->observationTargets[2].serial);
   for(unsigned j=0;j<C1PER14_WORDS;j++)assert(!a->observations.row[2].word[j]);
   printf("reused slot=%u generation=%u sentient=%u old=1 fresh=1\n",playerPair.entity.slot,
     playerPair.entity.generation,playerPair.sentientIndex);
  }
  assert(!normalBoxes&&!normalAreas&&a->nativeThreatCount7c8==5);
  assert(sightReads==1||sightReads==2);
  assert(fogReads==(pointFault?(pointFault>=23?2:1):sightTrial==21?1:sightTrial==22||sightTrial==27?2:0));
 }else if(!pointCase){
  assert(eye->valid&&eye->direction&&eye->tick==level.time&&!memcmp(&eye->lease,&lease,sizeof(lease)));
  assert(isfinite(eye->origin[0])&&isfinite(eye->origin[1])&&isfinite(eye->origin[2]));
  assert(sightReads==(modelTrial?2*a->dobj.summary.modelCount:2)&&fogReads==2*(1+second));
  confirmHead(eye,ordinal);
  assert(ActorVisibilityBinding(a,&playerPair)&&a->observationTargets[1].serial==playerPair.serial);
  assert(w[0]==passed&&!w[1]&&w[2]==level.time&&w[3]==(passed?level.time:0));
  assert(w[4]==(passed?0x1234:0)&&!w[7]);
  assert(a->nativeVisibilityQueriesF0==0xffffffff);
  if(passed){
   assert(w[6]==level.time&&w[11]==13&&w[12]==0x71);
   assert(a->rawGoalCell07e4==0xadcd1101&&!a->goalObservationTail[0]&&
      a->goalObservationTail[1]==level.time&&a->goalObservationTail[2]==level.time);
  }else assert(!w[6]);
  if(chosen()){
   assert(ActorRefEqual(&s[0].enemy,&playerPair.entity)&&s[0].nativeEnemyDeadline38==level.time+1000);
   assert(s[1].nativeAttackers3c==1&&!a->nativeThreatCount7c8);
   if(sightTrial==-10)assert(a->scriptedController.timer34==level.time+500);
   if(s[0].defaults.team==2)assert(a->scriptedController.timer34>=level.time+500);
  }else assert(!s[0].enemy.epoch&&!s[0].nativeEnemyDeadline38&&!s[1].nativeAttackers3c&&a->nativeThreatCount7c8==5);
 }
 printf("vision=%d step=%d leaf=%u sentient=%u seen=%u stamp=%u raw=%u enemy=%d deadline=%d timer=%d fog=%d read=%d head=%08x,%08x,%08x axis=%08x,%08x\n",
   sightTrial,second,ordinal,s[0].defaults.team,w[0],w[2],w[4],!!s[0].enemy.epoch,s[0].nativeEnemyDeadline38,
   a->scriptedController.timer34,fogReads,sightReads,bword(eye->origin[0]),bword(eye->origin[1]),bword(eye->origin[2]),
   bword(eye->forward[0]),bword(eye->forward[1]));
}
static void closeSight(void){
 ActorFaceTagReset();CW_ResetRegistry();
 memset(&cod1Sentients[0].rawGoal.entityGoal,0,sizeof(GscEntityRef));
 assert(G_Cod1ActorRelease(&playerPair,NULL,0)&&!cod1Sentients[0].enemy.epoch&&!cod1Sentients[0].nativeEnemyDeadline38);
 level.maxclients=0;level.clients=NULL;
 memset(g_entities,0,sizeof(*g_entities));
 printf("sight-trial=%d current=%u boxes=%d masks=%d\n",sightTrial,lease.entity.slot,normalBoxes,normalAreas);
}
static void modelSetup(void){
    cod1ActorRecord_t*a=cod1Actors;
    cod1ActorModelRegistration_t*reg=&a->assignedModel.registration;
    cod1ActorRegisteredModel_t*saved=cod1ActorRegisteredModels+5;
    withModel=variant%2||variant==22;
    assert(!a->dobj.present&&!reg->modelIndex&&!a->registeredAttachments.count);
    if(!withModel)return;
    /* A controlled one-model topology is installed with the same lease in both modules. */
    a->dobj.present=1;a->dobj.summary.version=COD1_DOBJ_VERSION;
    a->dobj.summary.bytes=sizeof(a->dobj.summary);a->dobj.summary.modelCount=1;
    a->dobj.summary.topologySerial=81;a->dobj.summary.boneCount=sightTrial?73:9;
    a->assignedModel.topology=a->dobj.summary;
    reg->lease=lease;reg->modelIndex=5;
    strcpy(reg->nativeName,sightTrial?"xmodel/character_german_WehrmactA":"xmodel/test_head");
    memset(saved,0,sizeof(*saved));saved->epoch=lease.entity.epoch;
    strcpy(saved->name,reg->nativeName);saved->resource=reg->resource;
    a->modelComposition.descriptorCount=1;
    strcpy(a->modelComposition.descriptors[0].model,reg->nativeName);
    a->spatial.linked=g_entities[144].r.linked=1;
    gentity_t*e=g_entities+144;
    VectorCopy(a->nativeData.entity.mins,e->r.mins);
    VectorCopy(a->nativeData.entity.maxs,e->r.maxs);
    VectorCopy(a->nativeData.entity.origin,e->r.currentOrigin);
    VectorCopy(a->nativeData.entity.angles,e->r.currentAngles);
    cod1SpatialActorLink_t initial={0};
    initial.version=COD1_SPATIAL_VERSION;initial.bytes=sizeof(initial);
    initial.key=ActorSpatialKey(&lease);
    initial.nativeContents=a->nativeData.entity.nativeContents;
    initial.nativeServerFlags=a->nativeData.entity.nativeServerFlags;
    initial.hasDObj=1;linkCalls=0;
    WorldInstall(g_entities,sizeof(g_entities[0]),level.num_entities,&initial);
    if(modelTrial){
        WorldBase(&reg->resource,&a->dobj.summary);
        a->assignedModel.topology=a->dobj.summary;
        saved->resource=reg->resource;
    }
    normalBoxes=normalAreas=nearby=0;controlAreas();
    assert(ActorMapLookModel(&lease,a));
    if(fault==9)++a->dobj.summary.topologySerial;
    if(fault==10)++reg->lease.serial;
    if(fault==11)++saved->epoch;
    assert(ActorMapLookModel(&lease,a)==(fault<9||fault>11));
}
extern int replaceFault,queueFault;
static int alteredQueue;
static void disturbIssued(C1NormalRecord*);
static void modelClear(void){
    if(!withModel)return;
    assert(requested==linkCalls-!!worldFault-(checkContacts>=2)-(sightTrial>0)-!!touchFault);
    printf("observed links=%d position=%u angles=%u unchanged=%d\n",requested,worldOrigin,worldAngle,unchanged);
    if(checkContacts==1&&!sightTrial&&!touchTrial){
        if(again){
            printf("before end boxes=%d areas=%d nearby=%d previous=%d\n",normalBoxes,normalAreas,nearby,requested+unchanged);
            assert(normalBoxes==(again==5?2:16+2*(again>2&&!replaceFault&&!queueFault))&&normalBoxes==requested+unchanged&&normalAreas==2*normalBoxes);
        }else assert(nearby>0&&normalBoxes==requested+unchanged-1&&normalAreas==2*normalBoxes);
        printf("empty coverage=%d maskcalls=%d neighbor=%d\n",normalBoxes,normalAreas,nearby);
    }
    contactClose();WorldStop();
    memset(&cod1Actors->dobj,0,sizeof(cod1Actors->dobj));
    memset(&cod1Actors->modelComposition,0,sizeof(cod1Actors->modelComposition));
    memset(&cod1Actors->assignedModel,0,sizeof(cod1Actors->assignedModel));
    memset(cod1ActorRegisteredModels+5,0,(modelTrial?6:1)*sizeof(*cod1ActorRegisteredModels));
    if(modelTrial)memset(&cod1Actors->registeredAttachments,0,sizeof(cod1Actors->registeredAttachments));
    cod1Actors->spatial.linked=g_entities[144].r.linked=0;
}
extern int refusal;
static int observes,disrupts;
static void check_record_current(void){
    C1NormalOperation*o=&cod1NormalOperation;
    assert(o->record&&cod1MapReview&&!cod1MapReview->tx.count&&!cod1NormalRecords[0]);
    assert(ActorMapReviewPrivate(cod1MapReview,sizeof(*cod1MapReview)));
    assert(ActorMapReviewPrivate(cod1MapReview->snapshot,cod1MapReview->snapshotBytes));
    assert(ActorNormalPrivate(o->record,sizeof(*o->record)));
    assert(!cod1GenericActors->notify->nameCount&&cod1GenericActors->notify->serial+1==cod1Actors->scriptedController.selectionSerial);
    if(++observes>1||!refusal)return;
    ++disrupts;
    switch(refusal){
      case 1:++cod1Actors->defaults.cell0774;break;
      case 2:g_entities[144].r.currentOrigin[0]+=3;break;
      case 3:++cod1ActorXAnim->tree.serverPoseRevision;break;
      case 4:++cod1GenericActors->revision;break;
      case 5:++cod1FaceFrames->gameFrame;break;
      case 6:++gscFrameCursor.mapClock.q.binding.resources.scripted;break;
      case 7:ActorNormalRetire(0,&lease.entity);assert(o->cancelled);break;
      case 8:++cod1ActorXAnim->identity;break;
      default:abort();
    }
}
extern int stepFault;
static unsigned interrupted,phaseWake;
static char observedPayload[128];
static float partial;
extern int loopFault;
static cod1ActorRecord_t nextOccupant;
static void releaseForReuse(void);

static struct {
    C1NormalRecord record,*pointer;
    C1FaceFrame frame,otherFrame;
    c1XAnimRow_t row,other;
    cod1ActorRecord_t actor;
    c1atl14Node_t nodes[C1GA_COUNT];
    uint64_t graph,tree,serial,otherTree;
    unsigned n,next,modified,seen,auth;
    int crossed;
} prior;
static void disturbIssued(C1NormalRecord*p){
    C1MapQueued*q=&cod1MapTrees.projection[0].queued;
    assert(queueFault&&!alteredQueue++&&q->selection==1);
    switch(queueFault){
      case 1:++q->lease;break;
      case 2:++q->identity;break;
      case 3:++q->frame;break;
      case 4:++q->selection;break;
      case 5:++q->registration;break;
      case 6:++q->slot;break;
      case 7:++q->record;break;
      case 8:++q->aux;break;
      case 9:q->ordinal=0;break;
      case 10:++p->mapSelection;break;
      case 11:++p->mapIdentity;break;
      case 12:++p->mapRegistration;break;
      case 13:++p->mapSlot;break;
      case 14:q->selection=0;break;
      case 15:++q->record;break;
      case 16:++q->aux;break;
      case 17:++q->slot;break;
      case 18:++q->registration;break;
      default:abort();
    }
}
static void fault_previous(void){
    C1NormalRecord*p=cod1NormalRecords[0];
    C1GARecord*r=cod1GenericActors;
    C1ActorXAnim*x=cod1ActorXAnim;
    cod1ActorRecord_t*a=cod1Actors;
    c1XAnimRow_t*row=x->tree.rows+x->tree.slots[prior.n];
    assert(!prior.modified++);
    switch(replaceFault){
    case 1:++a->scriptedController.selectionSerial;break;
    case 2:++cod1FaceFrames->frame;break;
    case 3:a->defaults.lifeWords[(0x2a4-0x26c)/4]=0;break;
    case 4:--p->updated;break;
    case 5:++r->notify->pendingTick[prior.n];break;
    case 6:p->endOrdinal=prior.n;break;
    case 7:++p->revision;break;
    case 8:++a->scriptedAux.revision;break;
    case 9:++row->registrationGeneration;break;
    case 10:++r->notify->serial;break;
    case 11:++x->tree.revision;break;
    case 12:++p->clipNative;break;
    case 13:++cod1FaceFrames->nextNote;break;
    case 14:++cod1ActorRegisteredModels[5].epoch;break;
    case 15:++a->scriptedController.selectionSerial;break;
    case 16:++cod1MapTrees.projection[0].record;break;
    case 17:++freshOperation.stage->request.now_ms;break;
    case 18:++row->server.oldCycle;break;
    case 19:freshOperation.cancelled=1;break;
    case 20:releaseForReuse();nextOccupant=cod1Actors[lease.actorIndex];break;
    default:abort();
    }
}
void prefix_guard(void){
    if(freshOperation.busy&&cod1GenericOperation.busy&&cod1MapReview&&endTrace&&entered&&!resumed){
        C1MapPrevious*old=cod1MapReview->snapshot;
        FreshPrefixCall*c=freshOperation.stage;
        assert(cod1MapReview->snapshotBytes==sizeof(*old)&& &old->review==cod1MapReview);
        assert(ActorMapReviewPrivate(old,sizeof(*old))&&FreshStoragePrivate(c,sizeof(*c)));
        assert(c->previousRecord==prior.pointer&&c->previousRevision==prior.record.revision);
        assert(c->previousClip==prior.n&&c->request.animation.ordinal==prior.next);
        assert(!memcmp(&old->row,&prior.row,sizeof(prior.row))&&!memcmp(&old->frame,&prior.frame,sizeof(prior.frame)));
        assert(!memcmp(&old->record,&prior.record,sizeof(prior.record)));
        assert(!old->review.tx.count&&old->review.tx.tree==&cod1ActorXAnim->tree&&old->review.names==1);
        if(!prior.auth++&&replaceFault>=7)fault_previous();
    }
}
static void save_prior(void){
    const C1GARecord*r=cod1GenericActors;
    C1NormalRecord*p=cod1NormalRecords[0];
    unsigned n=p->value.clip;
    assert(entered==1&&!prior.seen&&!resumed);
    prior.seen=1;prior.pointer=p;prior.record=*p;prior.actor=*cod1Actors;prior.frame=*cod1FaceFrames;
    prior.graph=r->revision;prior.tree=cod1ActorXAnim->tree.revision;prior.serial=r->notify->serial;
    prior.n=n;prior.next=again==4?n-1:n;
    prior.row=*C1XAnimGet(&cod1ActorXAnim->tree,n);
    assert(prior.serial==1&&prior.row.registrationGeneration==1&&prior.row.server.cycle==1);
    assert(prior.row.flag.token==n+1&&!strcmp(ActorGenericName(r,n),"sample"));
    assert(p->present&&p->updated==level.previousTime&&p->revision==17);
    assert(prior.actor.scriptedController.selectionSerial==1&&!prior.actor.critical.command_count);
    assert(prior.frame.open==!pairClock&&prior.frame.done==pairClock&&!prior.frame.count);
    assert(gscFrameCursor.mapClock.q.slot==144+pairClock);
    if(pairClock){
        prior.other=*C1XAnimGet(&cod1ActorXAnim[1].tree,n==919?928:919);
        prior.otherFrame=cod1FaceFrames[1];prior.otherTree=cod1ActorXAnim[1].tree.revision;
        assert(prior.otherFrame.open&&!prior.otherFrame.done&&primary==1&&endNotes==2&&endWakes==3);
    }
    memcpy(prior.nodes,r->nodes,sizeof(prior.nodes));
    if(again>2)assert(C1AGT14_SetAnim(cod1GenericDefinitions,prior.nodes,C1GA_COUNT,n,1,.2f,1,0));
    if(replaceFault&&replaceFault<=6)fault_previous();
}
static void check_prior_return(void){
    const C1GARecord*r=cod1GenericActors;
    const unsigned n=prior.n;
    const c1XAnimRow_t*leaf=C1XAnimGet(&cod1ActorXAnim->tree,n);
    int replaced=again>2;
    assert(prior.seen&&!replaceFault&&!prior.modified&&!prior.crossed&&resumed==1);
    ++prior.crossed;
    assert(prior.pointer==cod1NormalRecords[0]&&!memcmp(prior.pointer,&prior.record,sizeof(prior.record)));
    assert(!memcmp(&prior.frame,cod1FaceFrames,sizeof(prior.frame)));
    if(pairClock)assert(!memcmp(&prior.otherFrame,&cod1FaceFrames[1],sizeof(prior.otherFrame))&&
        prior.otherTree==cod1ActorXAnim[1].tree.revision&&
        !memcmp(&prior.other,C1XAnimGet(&cod1ActorXAnim[1].tree,prior.other.ordinal),sizeof(prior.other)));
    assert(r->revision==prior.graph+replaced&&cod1ActorXAnim->tree.revision==prior.tree+replaced);
    assert(cod1MapTrees.projection[0].record==r->revision&&cod1MapTrees.projection[0].tree==cod1ActorXAnim->tree.revision);
    assert(!memcmp(prior.nodes,r->nodes,sizeof(prior.nodes)));
    assert(leaf->generation==prior.row.generation&&!memcmp(&leaf->client,&prior.row.client,sizeof(leaf->client)));
    assert(!memcmp(&leaf->server,r->nodes+n,sizeof(leaf->server))&&leaf->server.phase==prior.row.server.phase);
    assert(r->notify->serial==prior.serial&&r->notify->nameCount==!replaced);
    assert(leaf->registrationGeneration==r->notify->generation[n]&&leaf->registrationGeneration==!replaced);
    assert(!memcmp(&leaf->flag,r->notify->flags+n,sizeof(leaf->flag)));
    assert(!strcmp(ActorGenericName(r,n),replaced?"":"sample"));
    if(replaced){
        cod1ActorCriticalState_t plan=ActorStateQueueKernel(&prior.actor);
        assert(prior.auth&&Cod1ActorScriptedQueuePush(&plan)==1&&plan.command_count==1);
        assert(plan.commands[0].operation==1&&plan.commands[0].state==9);
        ActorStateQueueCommit(&prior.actor,&plan);
        prior.actor.scriptedAux.prefix=FRESH_PREFIX_QUEUE_COMMITTED;
        prior.actor.scriptedAux.admitted=1;++prior.actor.scriptedAux.revision;
        assert(!leaf->flag.token&&leaf->flag.cursor==-1&&!leaf->flag.descendant);
    }else assert(!prior.auth);
    assert(!memcmp(&prior.actor,cod1Actors,sizeof(prior.actor)));
    printf("return clip=%u next=%u changed=%d peer=%d done=%d source=%u reads=%u q=%d op=%d state=%d names=%d kept=%u revision=%u phase=%.9g\n",
       n,prior.next,replaced,pairClock,prior.frame.done,gscFrameCursor.mapClock.q.slot,prior.auth,
       cod1Actors->critical.command_count,replaced?cod1Actors->critical.commands[0].operation:0,
       replaced?cod1Actors->critical.commands[0].state:0,r->notify->nameCount,(unsigned)r->notify->serial,
       (unsigned)prior.record.revision,leaf->server.phase);
}
void payload_observed(const char*n,const char*k){
    if(again&&endTrace&&n&&k&&!strcmp(k,"targetname")){
        if(!strcmp(n,"end"))++primary;
        if(!strcmp(n,"other_end"))++otherEnd;
        if(!strcmp(n,"old_released")){assert(!releasedMain++);assert(level.time==prior.frame.tick+50);}
        if(!strcmp(n,"repeat_entry")){++entered;save_prior();}
        if(!strcmp(n,"repeat_return")){++resumed;check_prior_return();}
        printf("observed at=%d key=%s\n",level.time,n);
        return;
    }
    C1ControllerAnimationOperation*o=&cod1ControllerAnimation;
    if(!o->busy||!o->vm_running)return;
    const unsigned leaf=cod1NormalRecords[0]->value.clip;
    const c1anm14Metadata_t*m=cod1LocoResources.metadata[leaf];
    char expected[128]={0};
    assert(m&&m->count&&(leaf==918||leaf==919||leaf==928)&&!strcmp(k,"targetname")&&n&&n[0]);
    assert(C1AGM14_Valid(m)&&m->notes[0].token==1);memcpy(expected,m->payload[0],128);
    printf("partial leaf=%u token=%u loop=%d count=%u expected=%s got=%s phase=%.9g cursor=%d\n",leaf,m->notes[0].token,m->loop,m->count,expected,n,cod1GenericActors->nodes[leaf].phase,(int)cod1GenericActors->notify->flags[leaf].cursor);
    assert(!strcmp(expected,n));
    assert(!phaseWake++&&strlen(n)<sizeof(observedPayload));
    strcpy(observedPayload,n);
    assert(cod1FaceFrames->open&&!cod1FaceFrames->done&&!cod1FaceFrames->count&&
           !cod1FaceFrames->nextNote&&o->map.mapped&&o->map.selection==1);
    partial=cod1GenericActors->nodes[leaf].phase;
    assert(partial>0&&partial<1&&cod1GenericActors->notify->flags[leaf].cursor==1);
    switch(loopFault){
      case 0:break;
      case 1:++cod1Actors->dobj.summary.topologySerial;break;
      case 2:++cod1Actors->scriptedController.revision;break;
      case 3:++cod1NormalRecords[0]->revision;break;
      case 4:++cod1ActorXAnim->identity;break;
      case 5:releaseForReuse();nextOccupant=cod1Actors[lease.actorIndex];break;
      default:abort();
    }
}
static void interrupt_step(void){
    C1ControllerAnimationOperation*o=&cod1ControllerAnimation;
    C1FaceFrameCall*c=cod1FaceFrameOperation;
    if(stepFault<=0||interrupted||!o->busy||!o->map.mapped||!o->checking||!c)return;
    assert(c->ctx==o&&c->frame.done&&!c->frame.open&&c->tree==cod1GenericActors);
    ++interrupted;
    switch(stepFault){
      case 1:++cod1Actors->defaults.cell0774;break;
      case 2:++cod1NormalRecords[0]->revision;break;
      case 3:++cod1ActorXAnim->tree.serverPoseRevision;break;
      case 4:++cod1GenericActors->revision;break;
      case 5:++cod1FaceFrames->gameFrame;break;
      case 6:++gscFrameCursor.mapClock.q.binding.resources.scripted;break;
      case 7:{int resume=88;assert(!G_Cod1ActorFaceFrameStep(&lease.entity,level.time,c->frame.frame,&resume,ActorControllerAnimationCurrent,o));
        assert(o->cancelled&&resume==88);break;}
      case 8:++cod1ActorXAnim->identity;break;
      default:abort();
    }
}
extern int updateFault;
static unsigned interruptedUpdate;
static void interrupt_update(void){
    C1ControllerOperation*o=&cod1ControllerOperation;
    C1FaceFrameCall*c=cod1FaceFrameOperation;
    if(updateFault<3||interruptedUpdate||!o->busy||o->kind!=C1CTRL_UPDATE||!cod1NormalUpdate.busy||
       !cod1NormalUpdate.checking||!c)return;
    assert(c->ctx==&cod1NormalUpdate&&c->frame.done&&!c->frame.open&&c->tree==cod1GenericActors);
    ++interruptedUpdate;
    switch(updateFault){
      case 3:++cod1NormalRecords[0]->revision;break;
      case 4:++cod1FaceFrames->gameFrame;break;
      case 5:++gscFrameCursor.mapClock.q.binding.resources.scripted;break;
      case 6:++cod1ActorXAnim->identity;break;
      case 7:++NativeStaticFind(&lease.entity)->stored.anglelerprateBits;break;
      case 8:assert(!ActorNormalUpdateCurrent(&cod1NormalUpdate)&&cod1NormalUpdate.cancelled);break;
      default:abort();
    }
}
extern int endFault;
static unsigned endReads,endDrift;
static void interrupt_final(void){
    C1ControllerOperation*o=&cod1ControllerOperation;
    C1FaceFrameCall*c=cod1FaceFrameOperation;
    if(!endTrace||endFault<1||endFault>4||endDrift||!o->busy||o->kind!=C1CTRL_UPDATE||
       !cod1NormalUpdate.busy||!cod1NormalUpdate.checking||!o->expected||o->expected->record.value.clip||!c)return;
    assert(c->ctx==&cod1NormalUpdate&&c->frame.done&&!c->frame.open&&c->tree==cod1GenericActors);
    if(++endReads!=2)return;
    ++endDrift;
    switch(endFault){
      case 1:++cod1NormalRecords[0]->revision;break;
      case 2:++cod1Actors->scriptedController.selectionSerial;break;
      case 3:++cod1ActorXAnim->identity;break;
      case 4:++gscFrameCursor.mapClock.q.previous;break;
      default:abort();
    }
}
void map_observe(void){
    touchGuardVisit();
    interrupt_final();
    interrupt_update();
    interrupt_step();
    if(cod1NormalOperation.busy&&cod1NormalOperation.checking){check_record_current();return;}
    if(!cod1MapReview||visited)return;
    assert(cod1GenericOperation.busy&&ActorGenericPrivate(cod1MapReview,sizeof(*cod1MapReview)));
    assert(ActorGenericPrivate(cod1MapReview->snapshot,cod1MapReview->snapshotBytes));
    assert(cod1MapReview->tx.tree==&cod1ActorXAnim->tree);
    if(!cod1MapReview->tx.count)assert(fault==5&&!(invokes%2));
    visited=1;++observed;
    if(fault<12||fault==16||((fault==13||fault==14)&&invokes==1))return;
    assert(!injected++&&borrow&&cod1ActorLookOperation.busy);
    switch(fault){
    case 12:++cod1ActorRegisteredModels[5].epoch;break;
    case 13:++cod1GenericActors->revision;break;
    case 14:++cod1ActorLookClocks->tick;break;
    case 15:++((GscActorLookRequest*)borrow)->animation[2].ordinal;break;
    case 17:cod1ActorLookOperation.cancelled=1;break;
    case 18:assert(G_Cod1ActorRelease(&lease,NULL,0));break;
    case 19:++cod1Actors->dobj.summary.topologySerial;cod1Actors->assignedModel.topology=cod1Actors->dobj.summary;break;
    default:abort();
    }
}
static void check_projection_at(int tick){
    C1GARecord*r=cod1GenericActors;
    C1ActorXAnim*o=cod1ActorXAnim;
    c1XAnimTree_t*t=&o->tree;
    unsigned count=0;
    assert(t->slots==slots&&!o->importChecked&&!o->importedRevision&&!o->closureBaseValid&&!o->commandBaseValid);
    assert(!cod1NativeAnimEnabled&&!cod1NativeDObjEnabled&&!cod1GenericReceipt&&!cod1GenericEpoch);
    assert(!cod1MapReview&&!cod1GenericOperation.busy);
    if(!r->used){
        assert(!o->identity&&!t->live&&!r->nodes&&!r->notify&&!r->names);
        assert(!cod1MapTrees.projection[0].record&&!cod1MapTrees.projection[0].tree);
    }else{
        assert(r->revision==installed+1&&r->runtime==ready.instance&&r->catalog==ready.space&&r->tick==tick);
        assert(cod1MapTrees.projection[0].record==r->revision&&cod1MapTrees.projection[0].tree==t->revision);
        assert(!memcmp(&r->lease,&lease,sizeof(lease))&&o->identity==identity&&r->notify->ownerIdentity==identity);
        assert(storage==r->nodes&&!r->notify->nameCount&&!r->notify->serial);
    }
    for(unsigned n=0;n<C1GA_COUNT;n++){
        const c1XAnimRow_t*row=C1XAnimGet(t,n);
        if(row){
            assert(r->used&&row->ordinal==n&&row->generation&&row->slot==t->slots[n]);
            assert(!memcmp(&row->server,r->nodes+n,sizeof(row->server)));
            assert(!memcmp(&row->flag,r->notify->flags+n,sizeof(row->flag)));
            assert(!row->client.currentWeight&&!row->client.goalWeight&&!row->registrationGeneration);
            ++count;
        }else if(r->used){
            c1atl14Node_t fresh={0};fresh.rate=1;
            assert(!memcmp(&fresh,r->nodes+n,sizeof(fresh))&&r->notify->flags[n].cursor==-1);
        }
        if(r->used)assert(!r->notify->flags[n].token&&!r->notify->generation[n]&&
                          !r->notify->pending[n]&&!r->notify->pendingTick[n]);
    }
    assert(count==t->live);
}
static unsigned as_bits(float x){unsigned bits;memcpy(&bits,&x,4);return bits;}
static void load_test(cod1ActorBankOwner_t*b){
    ActorPoolReset();cod1EntityReady=0;
    level.time=startNow();level.num_entities=145;g_gametype.integer=GT_SINGLE_PLAYER;
    cod1ActorSerial=44;cod1EntityGeneration[144]=3;
    memset(g_entities+144,0,sizeof(g_entities[144]));
    VectorSet(g_entities[144].r.currentOrigin,-128,24,16);
    postDrift=requested=unchanged=linkCalls=worldOrigin=worldAngle=0;
    g_entities[144].inuse=qtrue;g_entities[144].s.number=144;
    g_entities[144].r.svFlags=SVF_NOCLIENT;
    assert(G_Cod1ActorPlacedMapResourcesLoad(b));
    GscEntityRef e={77,144,3};
    NativeStaticMapReset();
    if(updateFault!=1){
    cod1EntityNativeStaticExtras_t extra={0};
    extra.modelByteAuthoritative=1;extra.anglelerprateBits=UINT32_C(0x44070000);
    extra.maxhealth=1;
    if(updateFault==2)extra.anglelerprateBits=UINT32_C(0x7fc00000);
    assert(!NativeStaticFind(&e)&&G_Cod1EntityPublishNativeStaticExtras(&e,&extra,NULL,0));
    assert(NativeStaticFind(&e)&&NativeStaticFind(&e)->extrasPresent);
    }
    assert(G_Cod1ActorReserve(&e,&lease,NULL,0)&&lease.serial==45&&!lease.actorIndex);
    assert(ActorMapTreeForLease(&lease)==&cod1ActorXAnim[0].tree);
}
void publish(GscSession*s,uint64_t id,GscActorCatalogView v){
    cod1ActorBankOwner_t b={77,37,id,v.program};
    gscTestEarlyProgram.consumed=0;
    gscTestSession=s;gscTestId=id;
    gscTestEarlyProgram.id=id;gscTestEarlyProgram.epoch=77;gscTestEarlyProgram.receipt=37;
    gscTestEarlyProgram.attempted=gscTestEarlyProgram.prepared=gscVehicleFramesSelected=1;
    level.spawning=qtrue;cod1EntityActive=1;cod1EntityEpoch=77;
    assert(!cod1GenericMapOwner.program&&G_Cod1GscPreparedBankLive(&b));
    dllEntry(filesystem);opened=readsDone=closed=remaining=0;
    assert(_setmode(_fileno(stdin),_O_BINARY)!=-1);
    load_test(&b);
    assert(opened&&readsDone==opened&&closed==opened&&!remaining);
    assert(G_Cod1ActorPlacedMapDataCurrent(&b,v.declared)&&GscMapActorBankReport(0));
    assert(cod1LocoResources.count>0&&cod1LocoResources.leaf[273].root&&cod1LocoResources.leaf[273].body&&cod1LocoResources.leaf[273].metadata);
    triggerBinds=triggerLinks=capsuleCount=solidCount=delivered=0;
    touchAuth=touchNoise=touchDone=touchCallback=insideTouch=tip=displaced=0;
    for(unsigned q=139;q<=143;q++)cod1EntityGeneration[q]=13;
    extern void contactSetup(void);contactSetup();
    level.spawning=qfalse;
    assert(!ActorGenericMapCurrent(&b)&&ActorGenericMapMatches(&b)&&!ActorGenericBuild());
    bank=b;
}
int liveActor(const GscEntityRef *q,uint64_t serial){
    cod1ActorLease_t l;
    return serial==lease.serial&&ActorGoalLease(q,&l)&&!memcmp(&l,&lease,sizeof l);
}
void prepared(GscSession*session,uint64_t id,GscActorCatalogView v){
    assert(session==gscTestSession&&id==gscTestId);
    gscTestEarlyProgram.consumed=1;ready=v;
    assert(!cod1GenericActors->used&&!cod1ActorXAnim->tree.live&&GscMapActorBankReport(1));
    assert(G_Cod1ActorInitializeNativeData(&lease,0,0,NULL,0));
    assert(cod1Actors->alive&&cod1Actors->nativeDataInitialized&&!cod1Actors->dobj.present);
    assert(G_Cod1ActorLeaseCurrent(&lease)&&ActorTopologyStageValid(&lease,0));
    validations=accepted=invokes=injected=0;
    G_Cod1EntityMapReady();assert(cod1EntityReady);
    assert(v.rows_available==!wide);
    assert(!cod1GenericMapPeer&&!cod1TurretAnimationReceipt);
    installed=observed=expired=rejected=lookCount=visited=0;
    oldCurrent=NULL;oldCtx=NULL;borrow=NULL;storage=NULL;identity=0;
    slots=cod1ActorXAnim->tree.slots;
    modelSetup();check_projection_at(level.time);
}
static void installedOnce(void){
    if(!installed){storage=cod1GenericActors->nodes;identity=cod1ActorXAnim->identity;}
    ++installed;check_projection_at(level.time);
}
int validate(void *u,const GscEntityRef*r,uint64_t id,int now,char*e,size_t n,int(*cur)(void*),void*p){
    const GscActorAnimationHost*an=G_Cod1ActorComposedAnimationHost();
    assert((fault==6||fault==7)&&an->validate==ActorGenericValidate);
    checkCallback(cur,p);++validations;
    assert(an->validate(an->user,r,id,now,e,n,cur,p)==1);
    ++accepted;return 1;
}
int invoke(void*u,const GscActorAnimationRequest*q,char*e,size_t n,int(*cur)(void*),void*p){
    const GscActorAnimationHost*an=G_Cod1ActorComposedAnimationHost();
    checkCallback(cur,p);++invokes;visited=0;
    assert(q->method==(fault==6?GSC_ACTOR_ANIMATION_SET:GSC_ACTOR_ANIMATION_KNOB_RESTART));
    assert(q->animation[0].ordinal==273&&an->invoke==ActorImmediateInvoke);
    assert(an->invoke(an->user,q,e,n,cur,p)==1&&visited);
    installedOnce();return 1;
}
static int check(void*u,const GscEntityRef*r,uint64_t id,int now,char*e,size_t n,int(*cur)(void*),void*p){
    assert(liveActor(r,45)&&id==ready.instance&&now==level.time&&cur(p)==1);
    const GscActorLookHost *h=G_Cod1ActorLookHost();
    assert(h->validate==ActorLookValidate&&h->invoke==ActorLookInvoke);
    ++validations;checkCallback(cur,p);
    GscEntityRef copy=*r;
    assert(!h->validate(h->user,&copy,id,now,e,n,cur,p));++rejected;
    int ok=h->validate(h->user,r,id,now,e,n,cur,p);
    if(!ok)printf("real validation refused case=%d reason=%s\n",fault,e);
    assert(ok&&cur(p)==1&&liveActor(r,45));
    ++accepted;
    assert(!h->validate(h->user,r,id,now,e,n,cur,p));++rejected;
    return ok;
}
static void checkNodes(const GscActorLookRequest*q){
    const C1ActorLookClock*clock=cod1ActorLookClocks;
    const c1XAnimTree_t*t=&cod1ActorXAnim->tree;
    c1al14State_t state;
    memcpy(&state,cod1GenericActors->lookCells,sizeof(state));
    assert(state.ready&&state.stamp==level.time&&!state.slopes[0]&&!state.slopes[1]);
    assert(clock->tick==level.time&&clock->epoch==lease.entity.epoch&&clock->lease==lease.serial);
    for(unsigned j=0;j<3;j++){
        assert(state.nodes[j]==q->animation[j].ordinal);
        const c1XAnimRow_t*row=C1XAnimGet(t,state.nodes[j]);
        if(!j)assert(row&&row->server.goalWeight==1&&row->server.rate==1);
        else if(row)assert(row->server.goalWeight==0);
    }
    if(fault!=5)return;
    for(unsigned i=0;i<C1GA_COUNT;i++){
        const c1XAnimRow_t*row=C1XAnimGet(t,i);
        if(!row)continue;
        const c1atl14Node_t*c=&row->server;
        printf("sample %d %u %u %u %u %u %u %u %u %u\n",lookCount-1,i,as_bits(c->phase),as_bits(c->oldPhase),
            c->cycle,c->oldCycle,as_bits(c->remaining),as_bits(c->goalWeight),as_bits(c->currentWeight),as_bits(c->rate));
    }
}
static int apply(void*u,const GscActorLookRequest*q,GscActorLookReply*out,char*e,size_t n,int(*cur)(void*),void*p){
    const GscActorLookHost*h=G_Cod1ActorLookHost();
    GscActorLookRequest copy=*q;GscActorLookReply before=*out;
    c1XAnimTree_t header=cod1ActorXAnim->tree;
    c1XAnimRow_t saved[16];C1GARecord previous=*cod1GenericActors;
    C1ActorLookClock prior=*cod1ActorLookClocks;
    assert(header.high<=16);
    if(header.high)memcpy(saved,header.rows+1,header.high*sizeof(*saved));
    checkCallback(cur,p);++invokes;visited=0;
    assert(q->runtime_identity==ready.instance&&q->catalog_identity==ready.space&&q->now_ms==startNow());
    assert(liveActor(&q->entity,45)&&q->method==GSC_ACTOR_LOOK_NODES&&accepted==invokes);
    assert(!h->invoke(h->user,&copy,out,e,n,cur,p));++rejected;
    if(fault==16){
        assert(!h->invoke(h->user,q,out,e,n,cur,(void*)((uintptr_t)p-1)));++rejected;
        assert(!h->invoke(h->user,q,(GscActorLookReply*)cod1ActorLookClocks,e,n,cur,p));++rejected;
        assert(!h->invoke(h->user,q,(GscActorLookReply*)cod1Actors,e,n,cur,p));++rejected;
    }
    assert(!memcmp(out,&before,sizeof(before)));
    borrow=q;
    int ok=h->invoke(h->user,q,out,e,n,cur,p);borrow=NULL;
    int success=fault<=8||fault==16||((fault==13||fault==14)&&invokes==1);
    if(ok!=success)printf("look case=%d ok=%d expected=%d visited=%d injected=%d reason=%s\n",fault,ok,success,visited,injected,e);
    assert(ok==success&&visited==(fault<9||fault>11));
    assert(!cod1ActorLookOperation.busy&&!cod1GenericOperation.busy&&!cod1MapReview);
    if(ok){
        assert(cur(p)==1&&!memcmp(&copy,q,sizeof(copy))&&out->kind==GSC_ACTOR_LOOK_RESULT_VOID&&!out->boolean);
        assert(!h->invoke(h->user,q,out,e,n,cur,p));++rejected;
        if(fault==5&&!(invokes%2))assert(cod1ActorXAnim->tree.live==header.live&&cod1ActorXAnim->tree.serial==header.serial);
        ++lookCount;installedOnce();checkNodes(q);
    }else{
        assert(!memcmp(out,&before,sizeof(before)));
        if(fault==13)--cod1GenericActors->revision;
        if(fault==14)--cod1ActorLookClocks->tick;
        if(fault==18){
            assert(!cod1NormalRecords[0]);
    assert(!ActorMapTreeForLease(&lease)&&!cod1GenericActors->used&&!cod1ActorXAnim->tree.live);
        }else{
            assert(!memcmp(&header,&cod1ActorXAnim->tree,sizeof(header))&&!memcmp(&previous,cod1GenericActors,sizeof(previous)));
            assert(!header.high||!memcmp(saved,header.rows+1,header.high*sizeof(*saved)));
            check_projection_at(level.time);
        }
        assert(!memcmp(&prior,cod1ActorLookClocks,sizeof(prior)));
    }
    return ok;
}
const GscActorLookHost *probeLook(void){
    static const GscActorLookHost h={NULL,check,apply};
    return &h;
}
/* Test only. The Session above returned a controlled placed INIT. Substitute
 * the two external dynamic provenance queries at the private controller seam.
 * No synthetic return is accepted by any public entry point. */
static GscEntityRef sourceRef={77,143,4};
static int checks,readsFrame,perturbed;
uint64_t ProbeIntake(const GscEntityRef*r){
    return r&&ActorRefEqual(r,&sourceRef)&&EntityValidate(NULL,r)?33:0;
}
static int always(void*p){return 1;}
uint64_t ProbeIssued(const GscSession*s,uint64_t id,const GscEntityRef*src,const GscEntityRef*owner,uint64_t serial){
    const C1SpawnControllerScope*f=&cod1SpawnControllerScope;
    C1ControllerOperation*o=&cod1ControllerOperation;
    ++checks;
    if(s!=gscTestSession||!id||id!=bank.id||!ProbeIntake(src)||serial!=lease.serial||
       !ActorRefEqual(owner,&lease.entity)||f->run.task_serial!=f->seal.task_serial)return 0;
    if(o->busy&&o->checking&&cod1FaceFrameOperation){
        assert(ActorControllerMapFrame(cod1FaceFrameOperation));
        assert(!G_Cod1ActorPlacedMapDataCurrent(&bank,C1GA_COUNT-1));
        if(++readsFrame==2&&variant>=20&&variant<=29){
            ++perturbed;
            switch(variant){
            case 20:return 0;
            case 21:assert(!ActorControllerCurrent(o));break;
            case 22:++cod1Actors->defaults.cell0774;break;
            case 23:++cod1GenericMapOwner.early;break;
            case 24:++cod1MapTrees.generation;break;
            case 25:++cod1GenericLookRevision;break;
            case 26:++cod1GenericMapPeer;break;
            case 27:++cod1ActorXAnim->tree.serverPoseRevision;break;
            case 28:assert(!G_Cod1ActorScriptedClockSelect(owner,level.time,ActorControllerCurrent,o));break;
            case 29:assert(G_Cod1ActorRelease(&lease,NULL,0));break;
            }
        }
    }
    return bank.program;
}
static int retired;
void publishRow(void);
void retireRow(int);
static cod1ActorRecord_t savedActor;
static C1GARecord savedGraph;
static C1ActorXAnim savedState;
static C1FaceFrame savedFrame;
static int ticks;
static void captureOwner(void){
    cod1ActorRecord_t*a=cod1Actors;
    C1GARecord*r=cod1GenericActors;
    assert(a->scriptedController.entered&&a->scriptedController.runtime==r->runtime&&!a->spawnCompletion.operation);
    if(placedFlow){
        publishRow();
        assert(FreshBootstrapTarget(&lease));
    }else{
        /* Only the external closed factory receipt is controlled, as in E0579. */
        a->spawnCompletion.operation=61;a->spawnCompletion.program=bank.program;
        a->spawnCompletion.runtime=r->runtime;a->spawnCompletion.catalog=r->catalog;
        a->spawnCompletion.serial=lease.serial;
    }
    g_entities[144].health=1;
    if(!placedFlow)assert(ActorFactoryCompletedTarget(&lease,r->runtime,r->catalog));
    assert(!cod1NormalRecords[0]&&ActorControllerFreshDomain(a)&&!a->critical.top);
    savedActor=*a;savedGraph=*r;savedState=*cod1ActorXAnim;savedFrame=*cod1FaceFrames;ticks=0;
}

static int same(void*p){return 1;}
void runFrame(int ordinal,int n){
    cod1ActorRecord_t*a=cod1Actors;
    C1GARecord*r=cod1GenericActors;
    C1FaceFrame*f=cod1FaceFrames;
    C1ActorXAnim*x=cod1ActorXAnim;
    GscR237FrameView v={0};
    GscSessionTiming timing;
    cod1ActorCriticalState_t expected=ActorStateQueueKernel(&savedActor);
    cod1ActorCriticalState_t live;
    char e[GSC_SESSION_ERROR_CAP]={0};
    int now=startNow()+50*n,advanced=1,rc;
    uint64_t initialRevision=r->revision,serial=0;
    assert(level.time+50==now&&f->tick==level.time&&r->tick==f->tick&&f->gameFrame==level.framenum);
    ++ticks;level.previousTime=level.time;level.time=now;++level.framenum;
    gscVehicleBankEpoch=bank.epoch;
    memset(&gscFrameCursor,0,sizeof(gscFrameCursor));
    gscFrameCursor.stage=GSC_FRAME_NATIVE;gscFrameCursor.sessionId=gscTestId;
    framesOutside=factories=playbacks=phases[0]=phases[1]=pauses=0;
    if(ordinal&&n==1)assert(Cod1ActorScriptedQueuePush(&expected));
    live=ActorStateQueueKernel(a);assert(!memcmp(&expected,&live,sizeof(live)));
    assert(!G_Cod1ActorFaceFrameBegin(&lease.entity,now,1,same,NULL));
    rc=GscVehicleSessionAdvance(now,&advanced,pauseFrame,e,sizeof(e));
    if(rc!=2)printf("prepare refused rc=%d why=%s stage=%d current=%d valid=%d actor=%d\n",
         rc,e,gscFrameCursor.mapClock.q.stage,GscMapClockCurrent(&gscFrameCursor.mapClock.q),
         gsc_session_entity_clock(gscTestSession,gscTestId,now,gscFrameCursor.mapClock.q.generation,gscVehicleBankEpoch,gscMapClockBinding.key),
         f->selected);
    assert(rc==2&&!e[0]&&framesOutside==1&&factories==1&&pauses==1&&advanced==1);
    C1MCCursor*c=&gscFrameCursor.mapClock;
    C1MCRequest*request=&c->q;
    assert(c->count==1&&!c->next&&request->slot==145&&request->stage==C1MC_PREPARE);
    assert(f->open&&!f->done&&f->frame==request->generation&&f->tick==now&&r->tick==now);
    assert(r->revision==initialRevision+1);
    ++installed;check_projection_at(now);
    assert(!gscMapClockCall&&!cod1MapActorCall&&!cod1GenericOperation.busy&&!cod1FaceFrameOperation);
    assert(GscTestResumeFrame(now)&&!GscTestResumeFrame(now+1));
    ++request->generation;assert(!GscTestResumeFrame(now));--request->generation;
    ++request->binding.key.catalog;assert(!GscTestResumeFrame(now));--request->binding.key.catalog;
    ++request->binding.bank.program;assert(!GscTestResumeFrame(now));--request->binding.bank.program;
    ++request->gameFrame;assert(!GscTestResumeFrame(now));--request->gameFrame;
    ++request->previous;assert(!GscTestResumeFrame(now));--request->previous;
    ++cod1MapTrees.generation;assert(!GscTestResumeFrame(now));--cod1MapTrees.generation;
    ++cod1LocoResources.revision;assert(!GscTestResumeFrame(now));--cod1LocoResources.revision;
    ++cod1GenericLookRevision;assert(!GscTestResumeFrame(now));--cod1GenericLookRevision;
    retiredPlan=1;assert(!GscTestResumeFrame(now));retiredPlan=0;
    C1MCReply out={0};C1MCRequest copy=*request;
    assert(!G_Cod1ActorMapClock(request,&out)&&!G_Cod1ActorMapClock(&copy,&out)&&!out.found);
    assert(!GscMapClockCall(&copy,&out));
    assert(!G_Cod1ActorFaceFrameStep(&lease.entity,now,f->frame,&advanced,same,NULL));
    assert(f->open&&r->revision==initialRevision+1&&!phases[0]&&!phases[1]&&!playbacks);
    assert(GscTestResumeFrame(now));
    rc=GscVehicleSessionAdvance(now,&advanced,pauseFrame,e,sizeof(e));
    if(rc!=1)printf("step rc=%d why=%s stage=%d next=%u\n",rc,e,request->stage,c->next);
    assert(rc==1&&!e[0]&&advanced==1&&!request->stage&&c->next==1);
    assert(framesOutside==1&&factories==1&&phases[0]==1&&phases[1]==1&&playbacks==1&&pauses==1);
    assert(r->revision==initialRevision+2&&r->tick==now&&r->notify->ownerIdentity==x->identity);
    assert(f->selected&&f->scripted&&!f->open&&f->done&&!f->poisoned&&!f->count&&f->gameFrame==level.framenum);
    ++installed;check_projection_at(now);
    assert(gsc_session_r237_frame_view(gscTestSession,gscTestId,&v)&&!v.frame_open&&v.frame_generation==f->frame&&v.host_now_ms==50*n);
    assert(gsc_session_timing(gscTestSession,&timing)&&timing.state==GSC_SESSION_RUNNING&&!timing.busy);
    assert(gsc_session_resume_game_frame(gscTestSession,gscTestId,now,f->frame,0));
    int readyNow=FoleyPrivateQueuedController(&lease.entity,now,f->frame,&serial);
    if(ordinal&&n==2)assert(Cod1ActorScriptedQueuePush(&expected));
    assert(readyNow==!!ordinal&&serial==(ordinal?lease.serial:0));
    live=ActorStateQueueKernel(a);assert(!memcmp(&expected,&live,sizeof(live)));
    assert(!a->turretMount.currentTop&&a->turretMount.currentStack[0]==4&&!cod1NormalRecords[0]);
    assert(!a->scriptedController.currentSource&&!a->scriptedController.selectionSerial);
    assert(!memcmp(&a->scriptedController,&savedActor.scriptedController,sizeof(a->scriptedController)));
    uint64_t rev=r->revision,tree=x->tree.revision;
    assert(GscVehicleSessionAdvance(now,&advanced,pauseFrame,e,sizeof(e))==1&&!advanced);
    assert(framesOutside==1&&factories==1&&phases[0]==1&&phases[1]==1&&playbacks==1&&pauses==1);
    assert(rev==r->revision&&tree==x->tree.revision);
    printf("map placed=%d wide=%d ordinal=%d tick=%d delta=%d command=%d actual=4 future=%d ready=%d faceDelta=%d revisions=%u paused=%d\n",
        placedFlow,wide,ordinal,ticks,now-startNow(),live.command_count,live.stack[live.top],readyNow,
        f->tick-startNow(),(unsigned)(r->revision-initialRevision),pauses);
}
/* Start with an already installed clock row. This is a controlled boundary
 * for the Step/notify experiment, not evidence that MAIN began the clip. */
static void seedLeaf(unsigned n,int named){
    C1GARecord*r=cod1GenericActors;
    C1ActorXAnim*x=cod1ActorXAnim;
    c1XAnimTxn_t tx={0};
    C1MapClipRead read={0};
    assert(ActorMapClipRead(n,lease.entity.epoch,&read));
    const c1anm14Metadata_t*m=cod1LocoResources.metadata[n];
    assert(m&&m->count&&m->frequency>0&&!m->loop);
    c1XAnimCommand_t cmd={C1XANIM_SET,n,0,named?n+1:0,1,named?0:.2f,1,0};
    assert(C1XAnimStart(&tx,&x->tree)&&C1XAnimCommandStage(&tx,&cmd,cod1LocoResources.metadata));
    c1XAnimRow_t*leaf=C1XAnimEdit(&tx,n);
    assert(leaf);
    printf("leaf=%u count=%u first=%.6f freq=%.6f named=%d\n",n,m->count,m->notes[0].phase,m->frequency,named);
    if(named){
        int k=m->notes[0].phase>.025f*m->frequency?0:(int)m->count-1;
        float start=m->notes[k].phase-.025f*m->frequency;
        assert(start>0&&start<1&&leaf->flag.token==n+1);
        leaf->server.phase=leaf->server.oldPhase=start;
        leaf->flag.cursor=(int16_t)C1ANC14_Cursor(m->notes,m->count,start);
        leaf->registrationGeneration=++r->notify->serial;
        assert(ActorGenericNameSet(r,n,"phase_probe",11));
    }
    assert(C1XAnimApply(&tx));
    for(unsigned j=0;j<tx.count;j++){
        unsigned o=tx.changes[j].ordinal;
        const c1XAnimRow_t*row=C1XAnimGet(&x->tree,o);
        assert(row);r->nodes[o]=row->server;r->notify->flags[o]=row->flag;
        r->notify->generation[o]=row->registrationGeneration;
    }
    ++r->revision;cod1MapTrees.projection[0].record=r->revision;
    cod1MapTrees.projection[0].tree=x->tree.revision;C1XAnimDiscard(&tx);
}
static void releaseForReuse(void){
    if(placedFlow)endRow();
    modelClear();cod1Actors->spatial.linked=g_entities[144].r.linked=0;
    assert(G_Cod1ActorRelease(&lease,NULL,0));
    ++cod1EntityGeneration[144];
    GscEntityRef fresh=lease.entity;++fresh.generation;
    cod1ActorLease_t next={0};
    assert(G_Cod1ActorReserve(&fresh,&next,NULL,0)&&next.serial!=lease.serial&&next.entity.slot==lease.entity.slot&&next.entity.generation!=lease.entity.generation);
    assert(!cod1FaceFrames->selected&&!cod1GenericActors->used&&!cod1ActorXAnim->tree.live);
    assert(!cod1FaceFrames[next.actorIndex].selected&&!cod1GenericActors[next.actorIndex].used&&
           !cod1ActorXAnim[next.actorIndex].tree.live&&next.actorIndex==1);
    retired=1;lease=next;
}
/* A second, controlled post-INIT owner exercises entity ordering. Its pool
 * index is larger, its entity slot smaller. All tree storage is independent. */
static cod1ActorLease_t another;
static void secondOwner(void){
    GscEntityRef ref={77,142,8};
    g_entities[142].inuse=1;g_entities[142].s.number=142;
    g_entities[142].r.svFlags=SVF_NOCLIENT;g_entities[142].health=1;
    cod1EntityGeneration[142]=8;
    assert(G_Cod1ActorReserve(&ref,&another,NULL,0)&&another.actorIndex==1);
    assert(G_Cod1ActorInitializeNativeData(&another,0,0,NULL,0));
    cod1ActorRecord_t*a=cod1Actors+1;
    C1GARecord*r=cod1GenericActors+1;
    C1ActorXAnim*x=cod1ActorXAnim+1;
    C1FaceFrame*f=cod1FaceFrames+1;
    assert(ActorGenericFresh(r,&another,ready.instance,ready.space,level.time));
    a->scriptedController=cod1Actors->scriptedController;
    a->scriptedController.actorSerial=another.serial;
    a->spawnCompletion.operation=76;a->spawnCompletion.program=bank.program;
    a->spawnCompletion.runtime=r->runtime;a->spawnCompletion.catalog=r->catalog;a->spawnCompletion.serial=another.serial;
    *f=*cod1FaceFrames;f->lease=another;f->identity=x->identity=r->notify->ownerIdentity;
    assert(f->identity!=cod1FaceFrames->identity&&f->tick==level.time);
    c1XAnimTxn_t tx={0};
    c1XAnimCommand_t cmd={C1XANIM_SET,914,0,0,1,0,.5f,0};
    assert(C1XAnimStart(&tx,&x->tree)&&C1XAnimCommandStage(&tx,&cmd,cod1LocoResources.metadata));
    assert(C1XAnimApply(&tx));ActorXAnimFrameMirror(r,&tx,0);C1XAnimDiscard(&tx);
    cod1MapTrees.projection[1].tree=x->tree.revision;cod1MapTrees.projection[1].record=++r->revision;
    assert(ActorFactoryCompletedTarget(&another,r->runtime,r->catalog));
}
static int faultAt,profileFault;
static void injectProfile(void){
    if(!faultAt)return;
    assert(!profileFault&&cod1MapActorCall&&cod1MapActorCall->operation==C1MC_STEP_CALL);
    assert(cod1FaceFrameOperation&&cod1FaceFrameOperation->xanim);
    profileFault=faultAt;
    switch(faultAt){
    case 1:++cod1MapTrees.generation;break;
    case 2:++cod1ActorXAnim->tree.serverPoseRevision;break;
    case 3:++cod1GenericActors->nodes[cod1ActorXAnim->tree.rows[1].ordinal].oldCycle;break;
    case 4:++cod1LocoResources.revision;break;
    default:abort();
    }
}
static void profileBoundary(void){
    int now=level.time+50,advanced=1;
    char e[GSC_SESSION_ERROR_CAP]={0};
    memset(&gscFrameCursor,0,sizeof(gscFrameCursor));
    gscFrameCursor.stage=GSC_FRAME_NATIVE;gscFrameCursor.sessionId=gscTestId;
    level.previousTime=level.time;level.time=now;++level.framenum;
    assert(GscVehicleSessionAdvance(now,&advanced,pauseFrame,e,sizeof(e))==2);
    assert(GscTestResumeFrame(now));
    uint64_t revision=cod1GenericActors->revision,tree=cod1ActorXAnim->tree.revision;
    unsigned n=cod1ActorXAnim->tree.rows[1].ordinal;
    assert(cod1ActorXAnim->tree.rows[1].generation&&n<C1GA_COUNT);
    profileFault=0;faultAt=1+2*placedFlow+wide;
    int rc=GscVehicleSessionAdvance(now,&advanced,pauseFrame,e,sizeof(e));
    printf("profile change=%d injected=%d result=%d\n",faultAt,profileFault,rc);
    assert(!rc&&profileFault==faultAt&&e[0]);
    assert(!cod1FaceFrameOperation&&!cod1GenericOperation.busy&&!cod1MapActorCall&&!gscMapClockCall);
    assert(cod1GenericActors->revision==revision&&cod1ActorXAnim->tree.revision==tree);
    assert(cod1FaceFrames->open&&!cod1FaceFrames->done&&!cod1FaceFrames->count);
    switch(faultAt){
    case 1:--cod1MapTrees.generation;break;
    case 2:--cod1ActorXAnim->tree.serverPoseRevision;break;
    case 3:--cod1GenericActors->nodes[n].oldCycle;break;
    case 4:--cod1LocoResources.revision;break;
    }
    faultAt=0;
}
void exerciseMore(int ordinal,int terminal){
    C1GARecord*r=cod1GenericActors;
    C1ActorXAnim*x=cod1ActorXAnim;
    C1FaceFrame*f=cod1FaceFrames;
    char e[GSC_SESSION_ERROR_CAP]={0};
    int now=level.time+50,advanced=1;
    int named=ordinal==918||ordinal==927;
    int drop=named&&wide;
    notes=wakes=0;lastPayload[0]=0;
    memset(&gscFrameCursor,0,sizeof(gscFrameCursor));
    gscFrameCursor.stage=GSC_FRAME_NATIVE;gscFrameCursor.sessionId=gscTestId;
    framesOutside=factories=playbacks=phases[0]=phases[1]=pauses=0;
    if(ordinal)seedLeaf(ordinal,named);
    if(ordinal==914)secondOwner();
    level.previousTime=level.time;level.time=now;++level.framenum;
    int rc=GscVehicleSessionAdvance(now,&advanced,pauseFrame,e,sizeof(e));
    if(rc!=2)printf("extra preparation failed rc=%d error=%s\n",rc,e);
    if(ordinal==914){
        C1MCCursor*c=&gscFrameCursor.mapClock;
        assert(rc==2&&pauses==1&&c->count==1&&c->owners[0].lease.entity.slot==142);
        assert(!f->open&&f->tick==now-50&&cod1FaceFrames[1].open&&cod1FaceFrames[1].tick==now);
        assert(GscTestResumeFrame(now));
        rc=GscVehicleSessionAdvance(now,&advanced,pauseFrame,e,sizeof(e));
        assert(rc==2&&pauses==2&&c->count==2&&c->owners[1].lease.entity.slot==144);
        assert(cod1FaceFrames[1].open&&!cod1FaceFrames[1].done&&!cod1GenericActors[1].nodes[914].phase);
    }
    assert(rc==2&&pauses==1+(ordinal==914)&&f->open&&f->tick==now&&!f->done&&!f->count);
    uint64_t gen=f->frame;
    float start=ordinal?r->nodes[ordinal].phase:0;
    if(!ordinal)cod1Actors->nativeData.entity.nativeEntityFlags|=0x10000u;
    assert(GscTestResumeFrame(now));
    rc=GscVehicleSessionAdvance(now,&advanced,pauseFrame,e,sizeof(e));
    printf("clock ordinal=%d result=%d notes=%u wakes=%u payload=%s before=%.6f after=%.6f error=%s\n",
            ordinal,rc,notes,wakes,lastPayload,start,ordinal?r->nodes[ordinal].phase:0,e);
    if(terminal){
        GscSessionTiming t;
        assert(ordinal==927&&!drop&&rc==1&&pauses==1&&notes==1&&wakes==1&&!playbacks);
        assert(phases[0]==1&&phases[1]==1&&gsc_session_timing(gscTestSession,&t)&&t.state==GSC_SESSION_COMPLETED);
        assert(gsc_session_resume_game_frame(gscTestSession,gscTestId,now,gen,0));
        puts("complete closed=1");
        return;
    }
    if(named){
        assert(rc==2&&pauses==2&&wakes==1&&notes>=1&&lastPayload[0]);
        assert(!playbacks&&phases[0]==1&&!phases[1]);
        C1MCCursor*c=&gscFrameCursor.mapClock;
        assert(c->q.stage==C1MC_STEP&&!c->next&&c->count==1&&c->q.expected.identity==x->identity);
        assert(f->open&&!f->done&&!f->count&&!f->nextNote&&!f->poisoned);
        assert(r->nodes[ordinal].phase>start&&r->nodes[ordinal].oldPhase==start);
        if(drop)releaseForReuse();
        assert(GscTestResumeFrame(now));
        rc=GscVehicleSessionAdvance(now,&advanced,pauseFrame,e,sizeof(e));
        printf("resume ordinal=%d result=%d drop=%d notes=%u wakes=%u payload=%s error=%s\n",
                ordinal,rc,drop,notes,wakes,lastPayload,e);
        assert(rc==1&&pauses==2&&wakes==1);
        assert(notes==(ordinal==927&&!drop?2:1));
    }else{
        assert(rc==1&&pauses==1+(ordinal==914)&&!notes&&!wakes);
        if(ordinal==914){
            C1FaceFrame*other=cod1FaceFrames+1;
            const c1XAnimRow_t*row=C1XAnimGet(&cod1ActorXAnim[1].tree,914);
            assert(other->done&&!other->open&&other->frame==gen&&row&&row->server.phase>0);
            assert(!memcmp(&row->server,cod1GenericActors[1].nodes+914,sizeof(row->server)));
            printf("two slots=142,144 passes=2 phases=%.6f,%.6f\n",row->server.phase,r->nodes[914].phase);
            assert(G_Cod1ActorRelease(&another,NULL,0));
        }
        if(!ordinal)cod1Actors->nativeData.entity.nativeEntityFlags&=~0x10000u;
    }
    assert(framesOutside==1&&factories==1&&phases[0]==1+named&&phases[1]==1&&playbacks==1);
    assert(!gscMapClockCall&&!cod1MapActorCall&&!cod1GenericOperation.busy&&!cod1FaceFrameOperation);
    assert(gsc_session_resume_game_frame(gscTestSession,gscTestId,now,gen,0));
    if(drop){
        assert(G_Cod1ActorLeaseCurrent(&lease)&&!f->selected&&!r->used&&!x->identity&&!x->tree.live);
        assert(!cod1FaceFrames[lease.actorIndex].selected&&!cod1GenericActors[lease.actorIndex].used&&!cod1ActorXAnim[lease.actorIndex].tree.live);
        assert(G_Cod1ActorRelease(&lease,NULL,0));
    }else{
        assert(!f->open&&!f->poisoned&&!!f->done==!!ordinal&&!f->count&&f->frame==gen);
        assert(r->revision==cod1MapTrees.projection[0].record&&x->tree.revision==cod1MapTrees.projection[0].tree);
        assert(r->notify->nameCount==named);
        if(ordinal){
            const c1XAnimRow_t*row=C1XAnimGet(&x->tree,ordinal);
            assert(row&&row->server.phase>start&&row->server.oldPhase==start&&
                   !memcmp(&row->server,r->nodes+ordinal,sizeof(row->server))&&
                   !memcmp(&row->flag,r->notify->flags+ordinal,sizeof(row->flag)));
            if(!named)assert(row->server.currentWeight>0&&row->server.currentWeight<1);
        }
    }
    if(!ordinal)profileBoundary();
}
void exercise(const GscPlacedInitRun*t){
    C1SpawnControllerScope*f=&cod1SpawnControllerScope;
    GscActorInitReturnRequest q={0},copy;
    C1GARecord*r=cod1GenericActors;
    cod1ActorRecord_t*a=cod1Actors;
    cod1ActorScriptedController_t*m=&a->scriptedController;
    C1FaceFrame*frame=cod1FaceFrames;
    C1ActorXAnim*x=cod1ActorXAnim;
    static const int times[]={0,1,50,17050,INT_MAX-2000};
    static const unsigned lows[]={0,0x1042,0xffff};
    static const unsigned blocks[]={0,1,0x100,0x80000000u};
    unsigned low=lows[(variant+wide)%3],block=blocks[(variant+2*wide)%4];
    int now=variant<10?times[variant/2]:17050;
    int success=variant<10,ok;
    assert(t->entry.status==GSC_ENTITY_ENTRY_RETURNED&&t->entry.task_serial&&t->entry_scope_released);
    assert(t->runtime_identity==r->runtime&&t->catalog_identity==r->catalog&&t->program_identity==bank.program);
    assert(!f->active&&!cod1ControllerOperation.busy&&!cod1ControllerProviderGate.entered);
    assert(m->initialized&&!m->entered&&m->actorSerial==lease.serial&&m->revision==1);
    assert(installed==1&&lookCount==1&&!frame->selected&&ActorControllerFreshDomain(a));
    assert(!a->turretMount.currentTop&&a->turretMount.currentStack[0]==4&&a->critical.stack[0]==4);
    /* Vary the controlled GAME timestamps after the component INIT. */
    level.time=now;r->tick=now;cod1ActorLookClocks->tick=now;
    a->defaults.pathWords[(0x6f8-0x374)/4]=low;
    a->defaults.cell0774=block;
    a->nativeData.entity.cell01a4=0xabcd;a->nativeData.entity.cell01a8=0xdeaf;
    g_entities[143].inuse=1;g_entities[143].s.number=143;cod1EntityGeneration[143]=4;
    q.entity=lease.entity;q.runtime_identity=r->runtime;q.catalog_identity=r->catalog;
    q.task_serial=t->entry.task_serial;q.now_ms=now;
    memset(f,0,sizeof(*f));f->session=gscTestSession;f->id=bank.id;f->program=bank.program;f->source=sourceRef;
    f->lease=lease;f->run=t->entry;f->seal=q;f->borrowed=&q;f->now=now;f->active=1;
    checks=readsFrame=perturbed=retired=cleanup=0;
    assert(ActorSpawnControllerCurrent(f));
    copy=q;
    assert(!ActorControllerInitReturnSelected(NULL,&copy,NULL,0,ActorSpawnControllerCurrent,f,1));
    assert(!ActorControllerInitReturn(NULL,&q,NULL,0,always,NULL));
    assert(!G_Cod1ActorScriptedClockSelect(&q.entity,now,always,NULL)&&!frame->selected);
    assert(!m->entered&&r->revision==2&&cod1MapTrees.projection[0].record==r->revision);
    C1ActorXAnim saved=*x;C1GARecord graph=*r;C1FaceFrame oldFrame=*frame;
    c1XAnimRow_t rows[32];assert(x->tree.high<32&&x->tree.live>0);
    memcpy(rows,x->tree.rows+1,x->tree.high*sizeof(*rows));
    cod1ActorScriptedController_t before=*m;C1ActorLookClock oldLook=*cod1ActorLookClocks;
    unsigned first=rows[0].ordinal;
    switch(variant){
    case 10:++f->source.generation;break;
    case 11:++f->program;break;
    case 12:++f->id;break;
    case 13:++cod1ActorRegisteredModels[5].epoch;break;
    case 14:++cod1MapTrees.projection[0].record;break;
    case 15:++cod1MapTrees.projection[0].tree;break;
    case 16:++q.runtime_identity;f->seal=q;break;
    case 17:++f->run.task_serial;break;
    case 18:++r->tick;break;
    case 19:++cod1GenericReceipt;break;
    case 30:++r->nodes[first].oldCycle;break;
    case 31:++x->identity;break;
    }
    ok=ActorControllerInitReturnSelected(NULL,&q,NULL,0,ActorSpawnControllerCurrent,f,1);
    printf("clock wide=%d variant=%d model=%d now=%d low=%u block=%u ok=%d checks=%d reads=%d drift=%d\n",
        wide,variant,withModel,now,low,block,ok,checks,readsFrame,perturbed);
    assert(ok==success&&perturbed==(variant>=20&&variant<=29));
    assert(!cod1ControllerOperation.busy&&!cod1ControllerProviderGate.entered&&!cod1ControllerProviderGate.pending&&
           !cod1FaceFrameOperation&&!cod1GenericOperation.busy&&!cod1MapReview);
    switch(variant){
    case 13:--cod1ActorRegisteredModels[5].epoch;break;
    case 14:--cod1MapTrees.projection[0].record;break;
    case 15:--cod1MapTrees.projection[0].tree;break;
    case 18:--r->tick;break;
    case 19:--cod1GenericReceipt;break;
    case 22:--a->defaults.cell0774;break;
    case 23:--cod1GenericMapOwner.early;break;
    case 24:--cod1MapTrees.generation;break;
    case 25:--cod1GenericLookRevision;break;
    case 26:--cod1GenericMapPeer;break;
    case 27:--x->tree.serverPoseRevision;break;
    case 29:retired=1;break;
    case 30:--r->nodes[first].oldCycle;break;
    case 31:--x->identity;break;
    }
    assert(cleanup==(retired?2:0));
    if(retired){
        assert(!ActorMapTreeForLease(&lease)&&!r->used&&!frame->selected&&!x->tree.live);
    }else{
        assert(!memcmp(&saved,x,sizeof(saved))&&!memcmp(rows,x->tree.rows+1,x->tree.high*sizeof(*rows)));
        assert(!memcmp(&oldLook,cod1ActorLookClocks,sizeof(oldLook)));
        assert(a->nativeData.entity.cell01a4==0xabcd&&a->nativeData.entity.cell01a8==0xdeaf);
        assert(a->defaults.pathWords[(0x6f8-0x374)/4]==low&&!a->defaults.pathWords[(0x6f4-0x374)/4]);
        if(ok){
            ++graph.revision;++installed;
            assert(readsFrame==2&&ActorSpawnControllerCurrent(f)&&m->entered&&m->initTask==q.task_serial&&
                m->entered_ms==now&&m->runtime==r->runtime&&m->catalog==r->catalog&&!m->currentSource&&m->revision==2);
            assert(!a->defaults.cell0774&&m->timer28==500&&m->timer2c==now+50&&m->timer34==now+2000);
            assert(frame->selected&&frame->scripted&&frame->scriptedCount>2&&!frame->count&&!frame->open&&
                   frame->identity==x->identity&&frame->tick==now&&frame->gameFrame==level.framenum&&
                   !memcmp(&frame->lease,&lease,sizeof(lease))&&frame->runtime==r->runtime&&frame->catalog==r->catalog);
            C1ActorRootOrderScratch order;
            assert(C1AGO14_Build(cod1GenericDefinitions,C1GA_COUNT,order.first,order.next,order.order,&order.frontier));
            for(unsigned k=0;k<frame->scriptedCount;k++)assert(frame->scriptedNative[k]==order.order[frame->scriptedSource[k]]);
            printf("timers %d %u %u %d %d %d %u %u %u\n",now,low,block,m->timer28,m->timer2c,m->timer34,
                a->defaults.pathWords[(0x6f4-0x374)/4],a->defaults.pathWords[(0x6f8-0x374)/4],a->defaults.cell0774);
            assert(!ActorControllerInitReturnSelected(NULL,&q,NULL,0,ActorSpawnControllerCurrent,f,1));
            assert(!G_Cod1ActorScriptedClockSelect(&q.entity,now,always,NULL));
            assert(m->revision==2&&frame->selected);
        }else{
            assert(!memcmp(m,&before,sizeof(before))&&!memcmp(frame,&oldFrame,sizeof(oldFrame)));
            assert(a->defaults.cell0774==block);
        }
        assert(!memcmp(&graph,r,sizeof(graph)));check_projection_at(level.time);
    }
    memset(f,0,sizeof(*f));assert(!ActorSpawnControllerCurrent(f));
    level.time=17050;
    captureOwner();
}
static int grants,readsSelect,rejections;
static int(*oldSelector)(void*);
static void*oldToken;

int GuardSelection(const cod1ActorBankOwner_t*b,
 const GscActorScriptedControllerHost*provider,GscControllerSelectWithCleanup select,
 const GscActorControllerRequest*q,int(*current)(void*),void*token,int claim,
 const cod1ActorLease_t*l,uint64_t identity){
    if(claim&&current!=same){
        GscActorControllerRequest copy=*q;
        C1MCCursor*c=&gscFrameCursor.mapClock;
        GscActorScriptedControllerHost alias=*provider;
        cod1ActorLease_t another=*l;
        ++another.entity.generation;
        assert(!grants&&current&&token&&q&&q->now_ms==level.time);
#define DENY(B,P,Q,U,T,L,I) do{assert(!LocalControllerSelection(B,P,select,Q,U,T,1,L,I));++rejections;}while(0)
        DENY(b,provider,&copy,current,token,l,identity);
        DENY(b,provider,q,current,NULL,l,identity);
        DENY(b,provider,q,same,token,l,identity);
        DENY(b,provider,q,current,token,&another,identity);
        DENY(b,provider,q,current,token,l,identity+1);
        alias.animation_step=NULL;
        DENY(b,&alias,q,current,token,l,identity);
        ++c->q.generation;DENY(b,provider,q,current,token,l,identity);--c->q.generation;
        ++c->q.binding.resources.look;DENY(b,provider,q,current,token,l,identity);--c->q.binding.resources.look;
        ++c->q.previous;DENY(b,provider,q,current,token,l,identity);--c->q.previous;
        ++c->controller;DENY(b,provider,q,current,token,l,identity);--c->controller;
        gscFrameCursor.stage=GSC_FRAME_POST;DENY(b,provider,q,current,token,l,identity);
        gscFrameCursor.stage=GSC_FRAME_ACTORS;
        assert(!LocalControllerSelection(b,provider,select,q,current,token,0,l,identity));
        ++rejections;
        assert(LocalControllerSelection(b,provider,select,q,current,token,1,l,identity)==1);
        ++grants;oldToken=token;oldSelector=current;
        if(endTrace&&endNotes&&(queueFault==15||queueFault==16))disturbIssued(cod1NormalRecords[0]);
        DENY(b,provider,q,current,token,l,identity);
#undef DENY
        return 1;
    }
    int result=LocalControllerSelection(b,provider,select,q,current,token,claim,l,identity);
    if(!claim&&result)++readsSelect;
    return result;
}

static unsigned startGrants,startReads,startDenied;
static int(*priorStart)(void*);
static void*startToken;
static C1GARecord dense;
static c1asr14Record_t reference;
static uint64_t beforeGraph,beforeTree,beforeAux;
static void dense_command(const GscActorScriptedPrefixRequest*q){
    unsigned n=q->animation.ordinal,root=q->root.ordinal;
    C1GARecord*r=cod1GenericActors;
    const c1anm14Metadata_t*m=cod1LocoResources.metadata[n];
    const c1ar14Root_t*bank[1]={cod1LocoResources.leaf[n].root};
    const gentity_t*e=g_entities+q->entity.slot;
    c1arc14Node_t p={0};
    c1arc14Result_t sample;
    c1al14State_t look;
    float origin[3],angles[3];
    assert(m&&bank[0]&&q->argc==6&&q->root_present&&!strcmp(q->notify,"sample"));
    assert(r->notify->serial+1==cod1Actors->scriptedController.selectionSerial&&!r->notify->nameCount);
    beforeGraph=r->revision;beforeTree=cod1ActorXAnim->tree.revision;beforeAux=cod1Actors->scriptedAux.revision;
    dense=*r;
    dense.nodes=malloc(C1GA_COUNT*sizeof(*r->nodes));
    dense.notify=malloc(sizeof(*r->notify));dense.names=calloc(C1GA_COUNT,sizeof(*r->names));
    assert(dense.nodes&&dense.notify&&dense.names);
    memcpy(dense.nodes,r->nodes,C1GA_COUNT*sizeof(*r->nodes));*dense.notify=*r->notify;
    memcpy(&look,r->lookCells,sizeof(look));
    if(look.yaw!=0&&look.ready){
        unsigned a=look.nodes[0],b=look.nodes[1],c=look.nodes[2];
        if(r->nodes[b].currentWeight>0)assert(ActorNormalLook104(&dense,b,r->nodes[b].currentWeight));
        else if(r->nodes[c].currentWeight>0)assert(ActorNormalLook104(&dense,c,r->nodes[c].currentWeight));
        assert(C1AGT14_SetAnim(cod1GenericDefinitions,dense.nodes,C1GA_COUNT,a,r->nodes[a].currentWeight,.2f,1,0));
    }
    assert(ActorNormalClearChildren(&dense,root));
    assert(C1AGFL14_Set(cod1GenericDefinitions,dense.nodes,dense.notify->flags,&cod1GenericTopology,
                         cod1LocoResources.metadata,n,n+1,1,.2f,1,!m->loop,0));
    assert(ActorGenericClearUnnamed(&dense)&&ActorGenericNameSet(&dense,n,q->notify,strlen(q->notify)));
    dense.notify->generation[n]=++dense.notify->serial;
    p.ordinal=cod1GenericSourceOrder.order[n];p.parent=-1;p.leaf=0;p.runtime_present=1;
    p.goalWeight=dense.nodes[n].goalWeight;p.currentWeight=dense.nodes[n].currentWeight;p.phase=dense.nodes[n].phase;
    assert(C1ARC14_Current(bank,1,&p,1,0,&sample));
    memcpy(origin,q->origin_bits,12);memcpy(angles,q->angles_bits,12);
    memset(&reference,0,sizeof(reference));
    assert(C1ASR14_NormalBasis(&reference,n,root,origin,angles));
    assert(C1ASR14_StartCorrection(&reference,sample.q2,sample.translation,e->r.currentOrigin,e->r.currentAngles));
}
static int advance_reference(unsigned leaf,const c1anm14Metadata_t*m,c1atl14Node_t*n,
        c1afl14State_t*flags,float dt,c1anc14Step_t*result){
    c1agc14Step_t full={0};
    if(!m->loop)return C1ANC14_Advance(n,flags,m->notes,m->count,m->frequency,0,dt,1,1,result);
    assert(C1AGM14_Valid(m)&&m->authoredCount==1&&m->loop==1&&m->notes[0].phase==.04f);
    assert(C1AGC14_Advance(cod1GenericDefinitions,dense.nodes,dense.notify->flags,&cod1GenericTopology,
                         cod1LocoResources.metadata,cod1LocoResources.frequency,dt,1,1,&full));
    assert(full.count<=1);
    result->usedDt=full.usedDt;result->count=full.count;result->resume=full.resume;
    if(full.count){
        assert(full.event[0].leaf==leaf&&full.event[0].node==leaf&&full.event[0].notify==leaf+1);
        result->payload[0]=full.event[0].payload;
    }
    *n=dense.nodes[leaf];*flags=dense.notify->flags[leaf];return 1;
}
static void dense_release(void){
    free(dense.nodes);free(dense.names);free(dense.notify);memset(&dense,0,sizeof(dense));
}
GscActorCatalogView GuardStart(const cod1ActorBankOwner_t*b,
 const GscActorScriptedStartHost*provider,const GscActorScriptedPrefixRequest*q,int(*current)(void*),
 void*token,int claim,const cod1ActorLease_t*l,uint64_t identity,uint64_t selection,uint64_t generation){
    GscActorCatalogView v;
    if(claim){
        GscActorScriptedPrefixRequest copy=*q;
        GscActorScriptedStartHost alias=*provider;
        cod1ActorLease_t other=*l;
        C1MCCursor*c=&gscFrameCursor.mapClock;
        assert(!startGrants&&current&&token&&!oldSelector(oldToken));
        assert(gsc_session_scripted_start_owner(provider,q,current,token)==l->serial);
        assert(!gsc_session_scripted_start_claim(provider,q,current,token));
        assert(!gsc_session_scripted_start_owner(provider,&copy,current,token));
        ++other.serial;alias.invoke=NULL;
#define DENY(P,Q,F,T,C,L,I,S,G) do{assert(!LocalStartView(b,P,Q,F,T,C,L,I,S,G).source);++startDenied;}while(0)
        DENY(provider,&copy,current,token,1,l,identity,selection,generation);
        DENY(provider,q,same,token,1,l,identity,selection,generation);
        DENY(provider,q,current,NULL,1,l,identity,selection,generation);
        DENY(provider,q,current,token,1,&other,identity,selection,generation);
        DENY(provider,q,current,token,1,l,identity+1,selection,generation);
        DENY(provider,q,current,token,1,l,identity,selection+1,generation);
        DENY(provider,q,current,token,1,l,identity,selection,generation+1);
        DENY(&alias,q,current,token,1,l,identity,selection,generation);
        DENY(provider,q,current,token,0,l,identity,selection,generation);
        ++c->controller;DENY(provider,q,current,token,1,l,identity,selection,generation);--c->controller;
        ++c->q.binding.resources.scripted;DENY(provider,q,current,token,1,l,identity,selection,generation);--c->q.binding.resources.scripted;
        ++c->q.previous;DENY(provider,q,current,token,1,l,identity,selection,generation);--c->q.previous;
        gscFrameCursor.stage=GSC_FRAME_POST;DENY(provider,q,current,token,1,l,identity,selection,generation);
        gscFrameCursor.stage=GSC_FRAME_ACTORS;
        v=LocalStartView(b,provider,q,current,token,claim,l,identity,selection,generation);
        assert(v.source&&v.program==b->program&&v.command[0].index&&v.command[1].index);
        DENY(provider,q,current,token,1,l,identity,selection,generation);
#undef DENY
        ++startGrants;priorStart=current;startToken=token;
        if(selection>1){assert(dense.nodes);dense_release();}
        dense_command(q);
        if(selection==2&&queueFault>=17)disturbIssued(NULL);
        return v;
    }
    v=LocalStartView(b,provider,q,current,token,claim,l,identity,selection,generation);
    if(v.source)++startReads;
    return v;
}
static unsigned admits,permits,blocked;
static int(*oldStep)(void*);static void*stepToken;
static int enters,exits,denials,methodDamage;
extern int modelFault;
int GuardAttachment(const cod1ActorBankOwner_t*b,const GscActorScriptedControllerHost*host,
 const GscActorControllerRequest*q,const GscActorControllerAnimationServices*api,int(*current)(void*),
 void*token,int phase,const cod1ActorLease_t*l,uint64_t identity,uint64_t selection,
 const GscEntityRef*ref,uint32_t method,const GscStringCastValue*args,int argc){
    C1ControllerAnimationOperation*o=&cod1ControllerAnimation;
    const C1MapMethodWake*w=o->map.wake;
    GscActorControllerRequest copy=*q;
    GscActorControllerAnimationServices provider=*api;
    cod1ActorLease_t other=*l;
    GscActorScriptedControllerHost alias=*host;
    GscEntityRef receiver=*ref;
    GscStringCastValue inputs[GSC_NATIVE_MAX_ARGS]={0};
    C1MCCursor*c=&gscFrameCursor.mapClock;
    assert(modelTrial&&phaseWake==1&&(phase==0||phase==1)&&w&&!!w->before==phase);
    assert(o->busy&&o->vm_running&&ActorControllerAnimationPrivate(w,sizeof(*w))&&G_Cod1EntityStorageProtected(w,sizeof(*w)));
    if(phase)assert(ActorControllerAnimationPrivate(w->before,sizeof(*w->before))&&G_Cod1EntityStorageProtected(w->before,sizeof(*w->before)));
    assert(argc>=0&&argc<=GSC_NATIVE_MAX_ARGS&&ref&&args&&current&&token);
    memcpy(inputs,args,argc*sizeof(*args));
    ++other.entity.generation;alias.animation_step=NULL;
#define MD(H,Q,A,U,T,P,L,I,S,R,M,V,N) do{assert(!LocalAttachment(b,H,Q,A,U,T,P,L,I,S,R,M,V,N));++denials;}while(0)
    MD(host,&copy,api,current,token,phase,l,identity,selection,ref,method,args,argc);
    MD(host,q,&provider,current,token,phase,l,identity,selection,ref,method,args,argc);
    MD(host,q,api,same,token,phase,l,identity,selection,ref,method,args,argc);
    MD(host,q,api,current,NULL,phase,l,identity,selection,ref,method,args,argc);
    MD(host,q,api,current,token,phase,&other,identity,selection,ref,method,args,argc);
    MD(host,q,api,current,token,phase,l,identity+1,selection,ref,method,args,argc);
    MD(host,q,api,current,token,phase,l,identity,selection+1,ref,method,args,argc);
    MD(&alias,q,api,current,token,phase,l,identity,selection,ref,method,args,argc);
    MD(host,q,api,current,token,!phase,l,identity,selection,ref,method,args,argc);
    MD(host,q,api,current,token,phase,l,identity,selection,&receiver,method,args,argc);
    MD(host,q,api,current,token,phase,l,identity,selection,ref,method+1,args,argc);
    MD(host,q,api,current,token,phase,l,identity,selection,ref,method,inputs,argc);
    MD(host,q,api,current,token,phase,l,identity,selection,ref,method,args,argc+1);
#define MS() MD(host,q,api,current,token,phase,l,identity,selection,ref,method,args,argc)
    ++c->controller;MS();--c->controller;
    ++c->q.generation;MS();--c->q.generation;
    ++c->q.binding.resources.scripted;MS();--c->q.binding.resources.scripted;
    ++c->q.previous;MS();--c->q.previous;
    gscFrameCursor.stage=GSC_FRAME_POST;MS();gscFrameCursor.stage=GSC_FRAME_ACTORS;
    ((GscEntityRef*)ref)->generation++;MS();((GscEntityRef*)ref)->generation--;
    if(argc){
        ((unsigned char*)args)[0]^=1;MS();((unsigned char*)args)[0]^=1;
    }
    assert(LocalAttachment(b,host,q,api,current,token,phase,l,identity,selection,ref,method,args,argc));
    MS();
#undef MS
#undef MD
    if(phase)++exits;else ++enters;
    printf("method=%u phase=%d args=%d tag=%s models=%u attachments=%u topology=%u denials=%d\n",
       method,phase,argc,argc>1?args[1].string:"-",cod1Actors->dobj.summary.modelCount,
       cod1Actors->registeredAttachments.count,(unsigned)cod1Actors->dobj.summary.topologySerial,denials);
    if(!phase&&modelFault==1){++methodDamage;return 0;}
    if(!phase&&modelFault==16&&enters==2){++methodDamage;return 0;}
    if(phase){
        cod1ActorRecord_t*a=cod1Actors;
        switch(modelFault){
        case 2:++methodDamage;return 0;
        case 3:++a->defaults.cell0774;break;
        case 4:++a->assignedModel.topology.topologySerial;break;
        case 5:++a->dobj.summary.topologySerial;break;
        case 6:a->modelComposition.descriptors[1].tag[0]^=1;break;
        case 7:++a->registeredAttachments.models[0].resource.scene;break;
        case 8:++a->scriptedController.revision;break;
        case 9:g_entities[144].r.currentAngles[0]+=1.0f;break;
        default:return 1;
        }
        ++methodDamage;
    }
    return 1;
}
int FixtureMethod(void*u,const GscEntityRef*ref,uint32_t m,const GscStringCastValue*args,int argc,char*error,size_t size){
    const GscEntityMethodHost*provider=G_Cod1ActorConstructorMethodHost();
    assert(!u&&ref&&modelTrial&&provider->invoke==ActorScriptMethod);
    int rc=provider->invoke(provider->user,ref,m,args,argc,error,size);
    if(rc==1&&cod1ControllerAnimation.vm_running){
        assert(cod1ControllerAnimation.map.wake&&!cod1ControllerAnimation.map.wake->before);
        if(modelFault==10){++cod1Actors->dobj.summary.topologySerial;++methodDamage;}
        if(modelFault==14){releaseForReuse();nextOccupant=cod1Actors[lease.actorIndex];++methodDamage;}
        if(modelFault==15){assert(argc);((unsigned char*)args)[0]^=1;++methodDamage;}
    }
    return rc;
}
C1MCRequest GuardStep(const cod1ActorBankOwner_t*b,const GscActorScriptedControllerHost*host,
 const GscActorControllerRequest*q,const GscActorControllerAnimationServices*api,int(*current)(void*),
 void*token,int claim,const cod1ActorLease_t*l,uint64_t identity,uint64_t selection){
    if(claim){
        GscActorControllerRequest copy=*q;
        GscActorControllerAnimationServices provider=*api;
        cod1ActorLease_t other=*l;
        GscActorScriptedControllerHost alias=*host;
        C1MCCursor*c=&gscFrameCursor.mapClock;
        assert(!admits&&current&&token&&!oldSelector(oldToken)&&!priorStart(startToken));
        ++other.entity.generation;alias.animation_step=NULL;
#define DENY(H,Q,A,U,T,C,L,I,S) do{assert(!LocalStepView(b,H,Q,A,U,T,C,L,I,S).generation);++blocked;}while(0)
        DENY(host,&copy,api,current,token,1,l,identity,selection);
        DENY(host,q,&provider,current,token,1,l,identity,selection);
        DENY(host,q,api,same,token,1,l,identity,selection);
        DENY(host,q,api,current,NULL,1,l,identity,selection);
        DENY(host,q,api,current,token,1,&other,identity,selection);
        DENY(host,q,api,current,token,1,l,identity+1,selection);
        DENY(host,q,api,current,token,1,l,identity,selection+1);
        DENY(&alias,q,api,current,token,1,l,identity,selection);
        DENY(host,q,api,current,token,0,l,identity,selection);
        ++c->controller;DENY(host,q,api,current,token,1,l,identity,selection);--c->controller;
        ++c->q.generation;DENY(host,q,api,current,token,1,l,identity,selection);--c->q.generation;
        ++c->q.binding.resources.scripted;DENY(host,q,api,current,token,1,l,identity,selection);--c->q.binding.resources.scripted;
        ++c->q.previous;DENY(host,q,api,current,token,1,l,identity,selection);--c->q.previous;
        gscFrameCursor.stage=GSC_FRAME_POST;DENY(host,q,api,current,token,1,l,identity,selection);
        gscFrameCursor.stage=GSC_FRAME_ACTORS;
        assert(!memcmp(cod1GenericActors->nodes,dense.nodes,C1GA_COUNT*sizeof(*dense.nodes)));
        assert(!memcmp(cod1GenericActors->notify,dense.notify,sizeof(*dense.notify)));
        assert(!memcmp(&cod1NormalRecords[0]->value,&reference,sizeof(reference)));
    }
    C1MCRequest v=LocalStepView(b,host,q,api,current,token,claim,l,identity,selection);
    if(v.generation){
        if(claim){DENY(host,q,api,current,token,1,l,identity,selection);++admits;oldStep=current;stepToken=token;}
        else ++permits;
    }else if(!stepFault)++blocked;
#undef DENY
    return v;
}
static unsigned upGrant,upRead,upBlock;
static int(*oldUpdate)(void*);
static void*updateToken;
int GuardUpdate(const cod1ActorBankOwner_t*b,const GscActorScriptedControllerHost*host,
 const GscActorControllerRequest*q,int(*current)(void*),void*token,int claim,
 const cod1ActorLease_t*l,uint64_t identity,uint64_t selection){
    if(claim){
        GscActorControllerRequest copy=*q;
        GscActorScriptedControllerHost alias=*host;
        C1MCCursor*c=&gscFrameCursor.mapClock;
        cod1ActorLease_t other=*l;
        ++other.entity.generation;alias.normal_update=NULL;
        assert(!upGrant&&token&&current&&!oldSelector(oldToken)&&!priorStart(startToken)&&!oldStep(stepToken));
#define DENY(H,Q,U,T,C,L,I,S) do{assert(!LocalUpdateView(b,H,Q,U,T,C,L,I,S));++upBlock;}while(0)
        DENY(host,&copy,current,token,1,l,identity,selection);
        DENY(host,q,current,NULL,1,l,identity,selection);
        DENY(host,q,same,token,1,l,identity,selection);
        DENY(&alias,q,current,token,1,l,identity,selection);
        DENY(host,q,current,token,1,&other,identity,selection);
        DENY(host,q,current,token,1,l,identity+1,selection);
        DENY(host,q,current,token,1,l,identity,selection+1);
        DENY(host,q,current,token,0,l,identity,selection);
        ++c->q.generation;DENY(host,q,current,token,1,l,identity,selection);--c->q.generation;
        ++c->q.binding.resources.scripted;DENY(host,q,current,token,1,l,identity,selection);--c->q.binding.resources.scripted;
        ++c->q.previous;DENY(host,q,current,token,1,l,identity,selection);--c->q.previous;
        ++c->controller;DENY(host,q,current,token,1,l,identity,selection);--c->controller;
        gscFrameCursor.stage=GSC_FRAME_POST;DENY(host,q,current,token,1,l,identity,selection);gscFrameCursor.stage=GSC_FRAME_ACTORS;
    }
    int ok=LocalUpdateView(b,host,q,current,token,claim,l,identity,selection);
    if(ok){
        if(claim){
            DENY(host,q,current,token,1,l,identity,selection);
#undef DENY
            ++upGrant;oldUpdate=current;updateToken=token;}
        else ++upRead;
    }else ++upBlock;
    return ok;
}
static unsigned poseCount;
static void pose_value(unsigned n,c1asr14Record_t*value,int first,int end){
    C1NormalRecord*live=cod1NormalRecords[0];
    const c1XAnimRow_t*row=C1XAnimGet(&cod1ActorXAnim[0].tree,n);
    const c1ar14Root_t*bank[1]={cod1LocoResources.leaf[n].root};
    const cod1EntityNativeStaticRecord_t*st=NativeStaticFind(&lease.entity);
    const gentity_t*e=g_entities+144;
    c1arc14Node_t p={0};
    c1arc14Result_t sample;
    c1asr14Pose_t pose;
    float rate;
    assert(live&&live->revision==poseCount+2&&live->present&&live->value.clip==(end?0:n));
    assert(st&&st->extrasPresent&&st->everChanged&&!st->sourceCertified);
    assert(st->stored.anglelerprateBits==UINT32_C(0x44070000));
    memcpy(&rate,&st->stored.anglelerprateBits,4);
    assert(rate==540.0f);
    assert(row&&row->server.goalWeight==1&&row->server.currentWeight>0&&row->server.rate==1);
    assert(!memcmp(&row->server,cod1GenericActors->nodes+n,sizeof(row->server)));
    assert(!memcmp(&row->flag,cod1GenericActors->notify->flags+n,sizeof(row->flag)));
    if(end){
        assert(!row->registrationGeneration&&!row->flag.token&&row->flag.cursor==-1);
        assert(!ActorGenericName(cod1GenericActors,n)[0]&&!cod1GenericActors->notify->nameCount);
    }else assert(row->registrationGeneration==live->mapRegistration&&row->flag.token==n+1&&!strcmp(ActorGenericName(cod1GenericActors,n),"sample"));
    p.ordinal=cod1GenericSourceOrder.order[n];p.parent=-1;p.leaf=0;p.runtime_present=1;
    p.goalWeight=row->server.goalWeight;p.currentWeight=row->server.currentWeight;p.phase=row->server.phase;
    assert(C1ARC14_Current(bank,1,&p,1,0,&sample)&&C1ASR14_UpdatePose(value,sample.q2,sample.translation,rate,&pose));
    assert(!value->firstUpdate==first);value->firstUpdate=1;if(end)value->clip=0;
    assert(!memcmp(&live->value,value,sizeof(*value))&&live->updated==level.time);
    assert(!memcmp(e->r.currentOrigin,pose.origin,12)&&!memcmp(e->r.currentAngles,pose.angles,12));
    assert(!memcmp(cod1Actors->nativeData.entity.origin,pose.origin,12));
    assert(!memcmp(cod1Actors->nativeData.entity.angles,pose.angles,12));
    ++poseCount;
}
static void check_pose(unsigned n,c1asr14Record_t*value,int first){
    pose_value(n,value,first,0);
}
static void visit_next(unsigned n){
    C1MCCursor*c=&gscFrameCursor.mapClock;
    C1FaceFrame*f=cod1FaceFrames;
    C1GARecord*r=cod1GenericActors;
    uint64_t previous=r->revision,at=f->frame;
    int now=level.time+50,advanced=1,rc;
    char e[GSC_SESSION_ERROR_CAP]={0};
    GscActorControllerPrefixRun base=observedRun;
    GscSessionTiming t;
    assert(!oldUpdate(updateToken)&&!oldStep(stepToken)&&!oldSelector(oldToken)&&!priorStart(startToken));
    level.previousTime=level.time;level.time=now;++level.framenum;
    memset(&gscFrameCursor,0,sizeof(gscFrameCursor));
    gscFrameCursor.stage=GSC_FRAME_NATIVE;gscFrameCursor.sessionId=gscTestId;
    framesOutside=factories=playbacks=phases[0]=phases[1]=pauses=0;
    grants=readsSelect=rejections=0;startGrants=startReads=startDenied=observes=disrupts=0;
    admits=permits=blocked=0;upGrant=upRead=upBlock=attemptUpdate=boxes=areas=checksumReads=0;
    rc=GscVehicleSessionAdvance(now,&advanced,pauseFrame,e,sizeof(e));
    if(rc!=2)printf("second prepare rc=%d error=%s\n",rc,e);
    assert(rc==2&&!e[0]&&framesOutside==1&&factories==1&&pauses==1&&advanced==1);
    assert(c->count==1&&!c->next&&f->open&&!f->done&&f->frame==at+1&&f->tick==now&&r->tick==now);
    assert(r->revision==previous+1&&GscTestResumeFrame(now));
    int extra=0;
    do{
        rc=GscVehicleSessionAdvance(now,&advanced,pauseFrame,e,sizeof(e));
        if(rc==2){
            assert(endTrace&&prior.next==n&&++extra==1&&c->q.stage==C1MC_STEP&&c->count==1&&!c->next);
            assert(f->open&&!f->done&&!f->count&&!f->nextNote&&!f->poisoned);
            assert(GscTestResumeFrame(now));
        }
    }while(rc==2);
    if(rc!=1)printf("second advance rc=%d stage=%d current=%u error=%s\n",rc,c->q.stage,c->next,e);
    assert(rc==1&&!e[0]&&advanced==1&&!c->q.stage&&c->next==1);
    if(endTrace)printf("second-cadence pauses=%u current=%d exclusive=%d passes=%u revisions=%llu notes=%u released=%u\n",pauses,phases[0],phases[1],extra+1,r->revision-previous,nextNoteCount,releasedMain);
    assert(f->done&&!f->open&&!f->poisoned&&r->revision==previous+2+2*extra);
    assert(framesOutside==1&&factories==1&&phases[0]==1+extra&&phases[1]==1&&playbacks==1&&pauses==1+extra);
    gscFrameCursor.stage=GSC_FRAME_ACTORS;
    assert(GscTestResumeFrame(now)&&G_Cod1MapControllerReady(c->owners,now,f->frame)==1);
    rc=GscMapControllerFrames(now,pauseFrame,e,sizeof(e));
    assert(gsc_session_timing(gscTestSession,&t));
    printf("next clip=%u rc=%d state=%d attempt=%d select=%d start=%u step=%u update=%u read=%u changed=%d selection=%llu task=%llu receipt=%llu result=%d present=%d now=%d revision=%llu error=%s\n",
         n,rc,t.state,attemptUpdate,grants,startGrants,admits,upGrant,upRead,observedRun.source_changed,
         observedRun.selection_serial,observedRun.task_serial,observedRun.main_receipt,observedRun.frontier,
         observedRun.record_present,now,cod1NormalRecords[0]->revision,e);
    assert(rc==2&&!e[0]&&c->controller==1&&attemptUpdate==1&&pauses==2+extra&&t.state==GSC_SESSION_RUNNING&&!t.busy);
    assert(grants==1&&readsSelect&&rejections==13&&!startGrants&&!admits&&upGrant==1&&upBlock==14&&upRead);
    assert(!observedRun.source_changed&&observedRun.selection_serial==base.selection_serial);
    assert(observedRun.task_serial==base.task_serial&&observedRun.main_receipt==base.main_receipt);
    assert(observedRun.frontier==(touchTrial&&touchTrial!=2?C1_STATE9_MAP_TOUCH_RETURNED:C1_STATE9_EMPTY_CONTACT_RETURNED)&&observedRun.record_present);
    assert(boxes==1&&areas==2&&!checksumReads);
    assert(r->revision==previous+3+2*extra);
    check_pose(n,&reference,0);
    assert(!oldUpdate(updateToken)&&!oldStep(stepToken)&&!oldSelector(oldToken)&&!priorStart(startToken));
    assert(GscTestResumeFrame(now)&&GscMapControllerFrames(now,pauseFrame,e,sizeof(e))==1&&attemptUpdate==1);
    assert(poseCount==2&&previous+3+2*extra==r->revision);
}
/* A separately allocated post-INIT clock. It lends only its real end
 * event to our script. No command, MAIN or state transition belongs to
 * this controlled peer. The receiving Actor above has all three. */
static void peer_clock(unsigned current){
    const unsigned n=current==919?928:919;
    const GscEntityRef ref={77,145,3};
    const c1anm14Metadata_t*meta=cod1LocoResources.metadata[n];
    const c1XAnimRow_t*first=C1XAnimGet(&cod1ActorXAnim->tree,current);
    cod1ActorRecord_t*a=cod1Actors+1;
    C1GARecord*r=cod1GenericActors+1;
    C1ActorXAnim*x=cod1ActorXAnim+1;
    C1FaceFrame*f=cod1FaceFrames+1;
    c1XAnimTxn_t tx={0};
    c1XAnimCommand_t cmd={C1XANIM_SET,n,0,n+1,1,0,1,0};
    assert(level.num_entities==145&&first&&meta&&meta->loop&&meta->count==2);
    level.num_entities=146;cod1EntityGeneration[145]=3;
    memset(g_entities+145,0,sizeof(g_entities[145]));
    g_entities[145].s.number=145;g_entities[145].r.svFlags=SVF_NOCLIENT;
    g_entities[145].inuse=1;g_entities[145].health=1;
    assert(G_Cod1ActorReserve(&ref,&another,NULL,0)&&another.actorIndex==1);
    assert(G_Cod1ActorInitializeNativeData(&another,0,0,NULL,0));
    assert(ActorGenericFresh(r,&another,ready.instance,ready.space,level.time));
    a->scriptedController=cod1Actors->scriptedController;
    a->scriptedController.actorSerial=another.serial;
    a->scriptedController.selectionSerial=0;a->scriptedController.lastSelectionFrame=0;
    a->scriptedController.currentSource=0;
    a->spawnCompletion.operation=76;a->spawnCompletion.program=bank.program;
    a->spawnCompletion.runtime=r->runtime;a->spawnCompletion.catalog=r->catalog;a->spawnCompletion.serial=another.serial;
    *f=*cod1FaceFrames;f->lease=another;f->identity=x->identity=r->notify->ownerIdentity;
    assert(f->identity!=cod1FaceFrames->identity&&f->tick==level.time&&!f->open&&f->done&&!f->count);
    assert(C1XAnimStart(&tx,&x->tree)&&C1XAnimCommandStage(&tx,&cmd,cod1LocoResources.metadata));
    c1XAnimRow_t*leaf=C1XAnimEdit(&tx,n);
    assert(leaf&&first->server.phase>.94f&&first->server.phase<1);
    leaf->server=first->server;
    leaf->flag.cursor=(int16_t)C1ANC14_Cursor(meta->notes,meta->count,leaf->server.phase);
    assert(leaf->flag.cursor==1&&leaf->flag.token==n+1);
    leaf->registrationGeneration=++r->notify->serial;
    r->notify->generation[n]=r->notify->serial;assert(ActorGenericNameSet(r,n,"sample",6));
    assert(C1XAnimApply(&tx));ActorXAnimFrameMirror(r,&tx,0);C1XAnimDiscard(&tx);
    cod1MapTrees.projection[1].tree=x->tree.revision;cod1MapTrees.projection[1].record=++r->revision;
    assert(ActorFactoryCompletedTarget(&another,r->runtime,r->catalog));
    assert(ActorMapLookModel(&another,a)&&ActorReserveProjection(r));
    printf("peer n=%u source=%u previous=%u current=%.9g cursor=%d\n",n,current,(unsigned)f->frame,first->server.phase,(int)r->notify->flags[n].cursor);
}
static void through_end(unsigned n){
    C1MCCursor*c=&gscFrameCursor.mapClock;
    C1FaceFrame*f=cod1FaceFrames;
    C1GARecord*r=cod1GenericActors;
    C1NormalRecord*record=cod1NormalRecords[0];
    GscActorControllerPrefixRun base=observedRun;
    GscSessionTiming t;
    unsigned yields=0;
    int cleared=0;
    alteredQueue=nextNoteCount=releasedMain=primary=entered=resumed=phaseErrors=0;cause[0]=0;
    memset(&prior,0,sizeof(prior));otherEnd=0;endTrace=1;endReads=endDrift=0;
    endNotes=endWakes=0;lastPayload[0]=0;
    assert(record&&record->value.clip==n&&poseCount==2&&record->revision==3);
    for(unsigned tick=3;tick<=225;tick++){
        int now=level.time+50,advanced=1,rc;
        uint64_t previous=r->revision,at=f->frame;
        uint64_t priorAux=cod1Actors->scriptedAux.revision;
        char e[GSC_SESSION_ERROR_CAP]={0};
        unsigned signals=endNotes;
        int paired=pairClock&&tick==17;
        if(paired)peer_clock(n);
        if(enemyTrial){
            int drop=enemyTrial>4?2:22;
            if(tick==drop+1)g_entities->flags|=FL_NOTARGET;
            if(tick==drop+2)g_entities->flags&=~FL_NOTARGET;
        }
        assert(!oldUpdate(updateToken)&&!oldStep(stepToken)&&!oldSelector(oldToken)&&!priorStart(startToken));
        level.previousTime=level.time;level.time=now;++level.framenum;
        memset(&gscFrameCursor,0,sizeof(gscFrameCursor));
        gscFrameCursor.stage=GSC_FRAME_NATIVE;gscFrameCursor.sessionId=gscTestId;
        framesOutside=factories=playbacks=phases[0]=phases[1]=pauses=0;
        grants=readsSelect=rejections=0;startGrants=startReads=startDenied=observes=disrupts=0;
        admits=permits=blocked=0;upGrant=upRead=upBlock=attemptUpdate=boxes=areas=checksumReads=0;
        rc=GscVehicleSessionAdvance(now,&advanced,pauseFrame,e,sizeof(e));
        if(rc!=2)printf("long prepare step=%u rc=%d error=%s\n",tick,rc,e);
        assert(rc==2&&!e[0]&&framesOutside==1&&factories==1&&pauses==1&&advanced==1);
        assert(c->count==1&&!c->next&&f->open&&!f->done&&f->frame==at+1&&f->tick==now&&r->tick==now);
        assert(r->revision==previous+1&&GscTestResumeFrame(now));
        if(paired){
            rc=GscVehicleSessionAdvance(now,&advanced,pauseFrame,e,sizeof(e));
            if(rc!=2)printf("second prepare status=%d reason=%s\n",rc,e);
            assert(rc==2&&c->count==2&&!c->next&&c->owners[1].lease.entity.slot==145);
            assert(GscTestResumeFrame(now));
        }
        if(again&&tick==17)strcpy(e,"earlier error");
        do{
            rc=GscVehicleSessionAdvance(now,&advanced,pauseFrame,e,sizeof(e));
            if(rc==2){
                ++yields;
                assert(pauses<9&&c->q.stage==C1MC_STEP&&c->next<=paired&&c->count==1+paired);
                C1FaceFrame*current=f+c->next;
                assert(current->open&&!current->done&&!current->count&&!current->nextNote&&!current->poisoned);
                if(endFault==11&&endNotes==1)releaseForReuse();
                assert(GscTestResumeFrame(now));
            }
        }while(rc==2);
        if(again&&(rc!=1||endNotes||tick==19)){
            assert(gsc_session_timing(gscTestSession,&t));
            printf("repeat trial=%d n=%u tick=%u host=%d status=%d stage=%d current=%u state=%d phase=%d notes=%u matches=%u primary=%d entered=%d resumed=%d errors=%d text=%s\n",
                  again,n,tick,now,rc,c->q.stage,c->next,t.state,phases[0],endNotes,endWakes,primary,entered,resumed,phaseErrors,e);
            int bad=!!replaceFault;
            assert(tick==17&&endNotes==1+paired&&endWakes==1+(again>1)+paired&&!strcmp(lastPayload,"end"));
            assert(phaseErrors==bad&&entered==(again>1)&&resumed==(!bad&&again>1));
            assert(!t.busy&&t.state==(bad?GSC_SESSION_FAILED:GSC_SESSION_RUNNING));
            assert(rc==!bad&&playbacks==!bad&&phases[0]==2+paired-bad&&phases[1]==!bad);
            if(bad){
                assert(!paired&&prior.seen&&!prior.crossed&&prior.modified);
                assert(!c->next&&c->q.stage==C1MC_STEP&&!strcmp(e,cause));
                if(replaceFault!=20){
                    assert(strstr(e,"native scripted prefix refused")&&strstr(e,"maps/session_probe::loop_continue/"));
                    assert(prior.pointer==cod1NormalRecords[0]&&cod1NormalRecords[0]->value.clip==prior.n);
                    assert(!cod1Actors->critical.command_count&&cod1Actors->scriptedAux.record==FRESH_AUX_OWNED);
                    assert(!cod1Actors->scriptedAux.prefix&&cod1GenericActors->notify->nameCount==1&&
                           cod1GenericActors->notify->flags[n].token==n+1&&!strcmp(ActorGenericName(cod1GenericActors,n),"sample"));
                    assert(cod1GenericActors->revision==prior.graph&&cod1ActorXAnim->tree.revision==prior.tree+(replaceFault==11));
                }else assert(retired&&!cod1NormalRecords[0]&&!cod1NormalRecords[1]&&
                    G_Cod1ActorLeaseCurrent(&lease)&&!memcmp(&nextOccupant,cod1Actors+lease.actorIndex,sizeof(nextOccupant)));
                if(replaceFault==20){
                    const cod1ActorLease_t*expiredOwner=&prior.record.lease;
                    assert(lease.actorIndex==1&&expiredOwner->actorIndex==0&&lease.entity.slot==expiredOwner->entity.slot);
                    assert(lease.serial!=expiredOwner->serial&&lease.entity.generation!=expiredOwner->entity.generation);
                    assert(!ActorMapTreeForLease(expiredOwner)&&!G_Cod1ActorLeaseCurrent(expiredOwner));
                    assert(!cod1ActorXAnim[0].identity&&!cod1ActorXAnim[0].tree.rows&&!cod1ActorXAnim[0].tree.live);
                    assert(ActorMapTreeForLease(&lease)==&cod1ActorXAnim[1].tree&&!cod1ActorXAnim[1].tree.live);
                    assert(!cod1GenericActors[1].used&&!cod1FaceFrames[1].selected);
                    assert(G_Cod1ActorRelease(&lease,NULL,0)&&!ActorMapTreeForLease(&lease));
                    printf("slot reuse prior=0 new=1 retained=0 released=2\n");
                }
                printf("denied fault=%d changed=%u reads=%u retired=%d\n",replaceFault,prior.modified,prior.auth,retired);
            }else{
                assert(!e[0]&&primary==1&&otherEnd==paired&&c->next==1+paired&&!c->q.stage);
                assert(prior.crossed==(again>1)&&f->done&&!f->open&&f->frame==at+1);
                assert(cod1NormalRecords[0]==record&&record->revision==17&&record->updated==level.previousTime);
                assert(cod1GenericActors->notify->nameCount==(again<3)&&cod1GenericActors->notify->serial==1);
                assert(cod1Actors->critical.command_count==(again>2)&&cod1Actors->turretMount.currentTop==1);
                assert(cod1Actors->scriptedController.selectionSerial==1);
                assert(G_Cod1MapControllerReady(&c->owners[0],now,f->frame)==1);
                if(again>2){
                    C1MapQueued issued=cod1MapTrees.projection[0].queued;
                    assert(issued.lease==lease.serial&&issued.selection==base.selection_serial&&issued.frame==f->frame);
                    assert(issued.registration==1&&issued.slot==record->mapSlot&&issued.record==record->revision);
                    assert(issued.identity==cod1ActorXAnim->identity&&issued.ordinal==n&&issued.aux==cod1Actors->scriptedAux.revision);
                    const unsigned next=again==3?n:n-1;
                    if(queueFault&&queueFault<15)disturbIssued(record);
                    gscFrameCursor.stage=GSC_FRAME_ACTORS;
                    assert(GscTestResumeFrame(now));
                    rc=GscMapControllerFrames(now,pauseFrame,e,sizeof(e));
                    assert(gsc_session_timing(gscTestSession,&t));
                    C1NormalRecord*newRecord=cod1NormalRecords[0];
                    printf("replace clip=%u next=%u rc=%d state=%d attempt=%d select=%d reads=%d start=%u step=%u update=%u read=%u changed=%d selection=%llu task=%llu receipt=%llu result=%d present=%d now=%d revision=%llu error=%s\n",
                        n,next,rc,t.state,attemptUpdate,grants,readsSelect,startGrants,admits,upGrant,upRead,observedRun.source_changed,
                        observedRun.selection_serial,observedRun.task_serial,observedRun.main_receipt,observedRun.frontier,
                        observedRun.record_present,now,newRecord?newRecord->revision:0,e);
                    if(queueFault){
                        const int after=queueFault>=17;
                        printf("queue-denied fault=%d admitted=%d alive=%d grants=%d altered=%d start=%u signal=%u old=%llu now=%llu\n",
                               queueFault,after,!!newRecord,grants,alteredQueue,startGrants,releasedMain,
                               issued.selection,cod1Actors->scriptedController.selectionSerial);
                        assert(alteredQueue==1&&rc==0&&!c->controller&&attemptUpdate==1);
                        assert(!t.busy&&t.state==GSC_SESSION_FAILED&&!releasedMain&&!admits&&!upGrant);
                        assert(!r->notify->nameCount&&r->notify->serial==1&&cod1ActorXAnim->identity==issued.identity);
                        assert(!cod1Actors->scriptedController.invalid&&cod1Actors->scriptedController.selectionSerial==1+after);
                        if(after){
                            assert(!newRecord&&cod1Actors->scriptedAux.record==FRESH_AUX_EMPTY);
                            assert(!cod1Actors->critical.command_count&&startGrants==1);
                        }else{
                            assert(newRecord==prior.pointer&&newRecord->revision==issued.record&&newRecord->value.clip==n);
                            assert(cod1Actors->critical.command_count==1&&!startGrants);
                        }
                        endTrace=0;return;
                    }
                    assert(rc==2&&!e[0]&&c->controller==1&&attemptUpdate==1&&t.state==GSC_SESSION_RUNNING&&!t.busy);
                    assert(grants==1&&readsSelect&&rejections==13&&startGrants==1&&admits==1&&upGrant==1&&upRead);
                    assert(observedRun.source_changed&&observedRun.selection_serial==base.selection_serial+1);
                    assert(observedRun.task_serial&&observedRun.task_serial!=base.task_serial);
                    assert(observedRun.main_receipt&&observedRun.main_receipt!=base.main_receipt);
                    assert(observedRun.frontier==C1_STATE9_EMPTY_CONTACT_RETURNED&&observedRun.record_present);
                    assert(newRecord&&newRecord->value.clip==next&&newRecord->mapSelection==2&&newRecord->mapRegistration==2);
                    assert(newRecord->mapIdentity==issued.identity&&newRecord->created==now&&newRecord->updated==now);
                    assert(!cod1MapTrees.projection[0].queued.selection&&!cod1Actors->critical.command_count);
                    assert(!oldUpdate(updateToken)&&!oldStep(stepToken)&&!oldSelector(oldToken)&&!priorStart(startToken));
                    assert(r->notify->nameCount==1&&r->notify->generation[next]==2&&r->notify->serial==2);
                    printf("changed from=%u to=%u phase0=%.9g before=%.9g after=%.9g cycle=%u serial=%llu generation=%llu oldslot=%llu aux=%llu delta=%llu released=%u\n",
                      n,next,prior.row.server.phase,dense.nodes[next].phase,r->nodes[next].phase,r->nodes[next].cycle,
                      r->notify->serial,newRecord->mapSlot,issued.slot,cod1Actors->scriptedAux.revision,
                      cod1Actors->scriptedAux.revision-issued.aux,releasedMain);
                    assert((newRecord->mapSlot==issued.slot)==(n==next)&&cod1Actors->scriptedAux.revision-issued.aux==2);
                    assert(n==next?r->nodes[next].phase==dense.nodes[next].phase:(!dense.nodes[next].phase&&r->nodes[next].phase>0));
                    poseCount=0;check_pose(next,&reference,1);
                    assert(GscTestResumeFrame(now));
                    rc=GscMapControllerFrames(now,pauseFrame,e,sizeof(e));
                    printf("continued rc=%d count=%u attempts=%d cursor=%u error=%s\n",rc,c->count,attemptUpdate,c->controller,e);
                    assert(rc==1&&!e[0]&&attemptUpdate==1&&c->controller==1+paired);
                }
                if(paired){
                    assert(cod1FaceFrames[1].done&&!cod1FaceFrames[1].open);
                    assert(cod1GenericActors[1].notify->nameCount==1&&cod1GenericActors[1].notify->serial==1);
                    assert(G_Cod1ActorRelease(&another,NULL,0));g_entities[145].inuse=0;level.num_entities=145;
                }
                if(again>2){
                    assert(!releasedMain&&endNotes==1+paired);
                    visit_next(prior.next);
                    printf("kept next=%u notes=%u released=%u frame=%llu time=%d\n",prior.next,nextNoteCount,releasedMain,f->frame,level.time);
                    assert(releasedMain==1&&endNotes==1+paired&&nextNoteCount==(again==3));
                }else assert(!releasedMain);
            }
            endTrace=0;return;
        }
        if(rc!=1)printf("long advance step=%u rc=%d stage=%d current=%u error=%s\n",tick,rc,c->q.stage,c->next,e);
        assert(rc==1&&!e[0]&&advanced==1&&!c->q.stage&&c->next==1);
        if(endFault==12&&cleared)releaseForReuse();
        if(retired){
            assert(G_Cod1ActorLeaseCurrent(&lease)&&!f->selected&&!r->used&&!cod1ActorXAnim->identity);
            assert(!cod1NormalRecords[0]&&!cod1NormalRecords[lease.actorIndex]);
            assert(!cod1FaceFrames[lease.actorIndex].selected&&!cod1GenericActors[lease.actorIndex].used&&
                   !cod1ActorXAnim[lease.actorIndex].tree.live);
            cod1ActorRecord_t occupant=cod1Actors[lease.actorIndex];
            gscFrameCursor.stage=GSC_FRAME_ACTORS;
            assert(GscTestResumeFrame(now)&&G_Cod1MapControllerReady(c->owners,now,c->q.generation)==0);
            assert(GscMapControllerFrames(now,pauseFrame,e,sizeof(e))==1&&c->controller==1&&!attemptUpdate);
            assert(!memcmp(&occupant,cod1Actors+lease.actorIndex,sizeof(occupant)));
            assert(endNotes==1+cleared&&endWakes==1&&G_Cod1ActorRelease(&lease,NULL,0));
            printf("end-reuse fault=%d step=%u events=%u woken=%u calls=%d\n",endFault,tick,endNotes,endWakes,attemptUpdate);
            endTrace=0;return;
        }
        assert(f->done&&!f->open&&!f->poisoned&&r->revision>=previous+2);
        assert(framesOutside==1&&factories==1&&phases[0]>=1&&phases[1]==1&&playbacks==1&&pauses>=1);
        gscFrameCursor.stage=GSC_FRAME_ACTORS;
        int valid=G_Cod1MapControllerReady(c->owners,now,f->frame);
        assert(GscTestResumeFrame(now)&&valid==1);
        int pausesBefore=pauses;
        uint64_t tree=cod1ActorXAnim->tree.revision,revision=r->revision;
        C1NormalRecord seal=*record;
        float origin[3],angles[3];
        memcpy(origin,g_entities[144].r.currentOrigin,12);
        memcpy(angles,g_entities[144].r.currentAngles,12);
        if(cleared)switch(endFault){
        case 5:++record->endSlot;break;
        case 6:++record->endTree;break;
        case 7:++record->endRegistration;break;
        case 8:++record->endSelection;break;
        case 9:--record->endFrame;break;
        case 10:++record->endOrdinal;break;
        }
        rc=GscMapControllerFrames(now,pauseFrame,e,sizeof(e));
        assert(gsc_session_timing(gscTestSession,&t));
        const c1XAnimRow_t*leaf=C1XAnimGet(&cod1ActorXAnim->tree,n);
        C1NormalRecord*p=cod1NormalRecords[0];
        if((!endFault&&(tick==50||tick==200||!p||!p->value.clip))||(!endFault&&rc!=2))
          printf("long clip=%u step=%u phase=%.9g prior=%.9g time=%d signals=%u wakes=%u payload=%s changes=%llu tree=%llu name=%u available=%u rc=%d select=%d start=%u stepCall=%u update=%u read=%u blocked=%u result=%d now=%u error=%s\n",
            n,tick,leaf->server.phase,leaf->server.oldPhase,level.time,endNotes,endWakes,!strcmp(lastPayload,"end")?"end":(lastPayload[0]?"other":""),r->revision-revision,
            cod1ActorXAnim->tree.revision-tree,r->notify->nameCount,!!p,rc,grants,startGrants,admits,upGrant,upRead,upBlock,observedRun.frontier,
            p?p->value.clip:0,e);
        if(endFault&&endFault<=10&&(endDrift||cleared)){
            assert(n==927&&p==record&&p->updated==level.previousTime);
            printf("end-refusal fault=%d step=%u select=%d grant=%u refused=%d state=%d old=%u names=%u closed=%u\n",endFault,tick,grants,upGrant,rc,t.state,p->value.clip,r->notify->nameCount,cleared);
            assert(!rc&&t.state==GSC_SESSION_FAILED&&!c->controller&&!t.busy);
            assert(r->revision==revision&&tree==cod1ActorXAnim->tree.revision);
            assert(!memcmp(&p->value,&reference,sizeof(reference))&&!memcmp(origin,g_entities[144].r.currentOrigin,12));
            assert(!memcmp(angles,g_entities[144].r.currentAngles,12));
            assert(!cod1NormalUpdate.busy&&!cod1FaceFrameOperation&&!cod1ControllerOperation.busy);
            assert(!boxes&&!checksumReads&&endNotes==2&&endWakes==1);
            if(endFault<=4){
                assert(endReads==2&&endDrift==1&&upGrant==1&&p->value.clip==n&&r->notify->nameCount==1);
                assert(!p->endOrdinal&&leaf->registrationGeneration==1&&leaf->flag.token==n+1);
                if(endFault==1)--p->revision;
                if(endFault==2)--cod1Actors->scriptedController.selectionSerial;
                if(endFault==3)--cod1ActorXAnim->identity;
                if(endFault==4)--gscFrameCursor.mapClock.q.previous;
            }else{
                assert(cleared&&!upGrant&&!endDrift&&!p->value.clip&&!r->notify->nameCount);
                *p=seal;
            }
            endTrace=0;return;
        }
        assert(rc==2&&!e[0]&&c->controller==1&&attemptUpdate==1&&pauses==pausesBefore+1&&t.state==GSC_SESSION_RUNNING&&!t.busy);
        assert(grants==1&&readsSelect&&rejections==13&&!startGrants&&!admits&&upGrant==1&&upBlock==14&&upRead);
        assert(!observedRun.source_changed&&observedRun.selection_serial==base.selection_serial);
        assert(observedRun.task_serial==base.task_serial&&observedRun.main_receipt==base.main_receipt);
        assert(!oldUpdate(updateToken)&&!oldStep(stepToken)&&!oldSelector(oldToken)&&!priorStart(startToken));
        assert(GscTestResumeFrame(now)&&GscMapControllerFrames(now,pauseFrame,e,sizeof(e))==1&&attemptUpdate==1);
        assert(cod1MapTrees.projection[0].tree==cod1ActorXAnim->tree.revision&&cod1MapTrees.projection[0].record==r->revision);
        if(cleared){
            assert(!p&&observedRun.frontier==GSC_ACTOR_CONTROLLER_RESUMED4_THINK_HELD&&!observedRun.record_present);
            assert(cod1Actors->scriptedAux.record==FRESH_AUX_EMPTY&&cod1Actors->scriptedAux.revision==priorAux+1);
            assert(!cod1Actors->turretMount.currentTop&&cod1Actors->turretMount.currentStack[0]==4);
            assert(cod1Actors->scriptedController.resumed4&&!boxes&&!checksumReads&&r->revision==revision);
            assert(!p&&tree==cod1ActorXAnim->tree.revision&&!leaf->flag.token&&!r->notify->nameCount);
            assert(poseCount==tick-1&&endNotes==signals&&!strcmp(lastPayload,"end"));
            printf("closed n=%u poses=%u release=%u events=%u woken=%u pauses=%u final=%llu\n",n,poseCount,tick,endNotes,endWakes,yields,f->frame);
            endTrace=0;return;
        }
        assert(p==record&&p->updated==now&&p->revision==tick+1);
        assert(observedRun.frontier==(touchTrial&&touchTrial!=2?C1_STATE9_MAP_TOUCH_RETURNED:C1_STATE9_EMPTY_CONTACT_RETURNED)&&observedRun.record_present);
        assert(boxes==1&&areas==2&&!checksumReads&&r->revision==revision+1);
        if(p->value.clip)check_pose(n,&reference,0);
        else{
            assert(leaf->server.phase==1&&tree+1==cod1ActorXAnim->tree.revision);
            assert(p->endOrdinal==n&&p->endFrame==f->frame&&p->endTree==cod1ActorXAnim->identity);
            assert(!r->notify->nameCount&&r->notify->serial==1&&!leaf->registrationGeneration);
            assert(!leaf->flag.token&&leaf->flag.cursor==-1&&p->endSlot==leaf->generation);
            assert(p->endSelection==base.selection_serial&&p->endRegistration==1);
            pose_value(n,&reference,0,1);
            cleared=1;
        }
        if(enemyTrial){
            const int drop=enemyTrial>4?2:22;
            assert(!cleared&&n==914&&poseCount==tick);
            inspectSight(n,tick-1);
            if(tick==drop+2){
                assert(endNotes==1&&endWakes==1&&lastPayload[0]&&strcmp(lastPayload,"end"));
                printf("enemy-note count=%u wakes=%u partial=%u\n",endNotes,endWakes,yields);
                endTrace=0;return;
            }
        }
    }
    abort();
}
void runSelector(int ordinal){
    boxes=areas=checksumReads=0;assert(!oldUpdate||!oldUpdate(updateToken));attemptUpdate=upGrant=upRead=upBlock=0;
    partial=0;observedPayload[0]=0;phaseWake=interrupted=0;
    admits=permits=blocked=0;assert(!oldStep||!oldStep(stepToken));
    C1MCCursor*c=&gscFrameCursor.mapClock;
    C1FaceFrame*f=cod1FaceFrames;
    const cod1ActorRecord_t*a=cod1Actors;
    const cod1ActorScriptedController_t*m=&a->scriptedController;
    GscActorControllerPrefixRun run={0};
    char e[GSC_SESSION_ERROR_CAP]={0};
    GscActorControllerRequest q={0};
    GscActorControllerSelection out={0};
    GscSessionTiming t;
    int rc;
    uint64_t serial=0;
    assert(!priorStart||!priorStart(startToken));
    startGrants=startReads=startDenied=observes=disrupts=0;
    grants=readsSelect=rejections=0;
    assert(!oldSelector||!oldSelector(oldToken));
    assert(c->count==1&&c->next==1&&!c->controller&&!c->q.stage&&c->q.generation==f->frame);
    gscFrameCursor.stage=GSC_FRAME_POST;
    assert(GscTestResumeFrame(level.time));
    ++c->q.generation;assert(!GscTestResumeFrame(level.time));--c->q.generation;
    ++c->q.binding.resources.scripted;assert(!GscTestResumeFrame(level.time));--c->q.binding.resources.scripted;
    gscFrameCursor.stage=GSC_FRAME_ACTORS;
    assert(GscTestResumeFrame(level.time));
    assert(G_Cod1MapControllerReady(c->owners,level.time,f->frame)==!!ordinal);
    C1MCPrepared wrong=c->owners[0];++wrong.identity;
    assert(G_Cod1MapControllerReady(&wrong,level.time,f->frame)==-1);
    assert(G_Cod1MapControllerReady(c->owners,level.time,f->frame+1)==-1);
    assert(gsc_session_resume_game_frame(gscTestSession,gscTestId,level.time,f->frame,0));
    assert(FoleyPrivateQueuedController(&lease.entity,level.time,f->frame,&serial)==!!ordinal);
    q.entity=lease.entity;q.actor_serial=lease.serial;q.now_ms=level.time;
    q.runtime_identity=m->runtime;q.catalog_identity=m->catalog;q.frame_generation=f->frame;
    assert(!G_Cod1ActorSelectWithCleanup(NULL,&q,&out,e,sizeof(e),same,NULL,NULL));
    assert(!out.source_changed&&!out.selection_serial&&!m->selectionSerial);
    assert(!gsc_session_r243_controller_prefix(gscTestSession,gscTestId,&lease.entity,lease.serial,
                    f->frame+1,&run,e,sizeof(e)));
    assert(gsc_session_timing(gscTestSession,&t)&&t.state==GSC_SESSION_RUNNING&&!t.busy);
    if(!ordinal){assert(!serial&&!m->currentSource&&!grants&&!rejections&&!readsSelect);
       e[0]=0;
       assert(GscMapControllerFrames(level.time,pauseFrame,e,sizeof(e))==1&&c->controller==1&&!e[0]&&pauses==1);
       assert(GscTestResumeFrame(level.time)&&GscMapControllerFrames(level.time,pauseFrame,e,sizeof(e))==1);
       assert(!m->currentSource&&!m->selectionSerial&&!grants&&!cod1NormalRecords[0]);
       puts("empty control");return;}
    assert(serial==lease.serial);
    if(sightTrial)givePlayer();
    enters=exits=denials=methodDamage=0;
    interruptedUpdate=0;
    float initial[6],actorInitial[6];
    memcpy(initial,g_entities[144].r.currentOrigin,12);memcpy(initial+3,g_entities[144].r.currentAngles,12);
    memcpy(actorInitial,a->nativeData.entity.origin,12);memcpy(actorInitial+3,a->nativeData.entity.angles,12);
    memset(e,0,sizeof(e));
    rc=GscMapControllerFrames(level.time,pauseFrame,e,sizeof(e));
    assert(gsc_session_timing(gscTestSession,&t));
    cod1ActorCriticalState_t queue=ActorStateQueueKernel(a);
    printf("select ordinal=%d result=%d state=%d actual=%u queue=%u source=%d serial=%llu frame=%llu record=%d why=%s\n",
        ordinal,rc,t.state,(unsigned)a->turretMount.currentStack[a->turretMount.currentTop],
        queue.command_count,m->currentSource,m->selectionSerial,m->lastSelectionFrame,
        cod1NormalRecords[0]!=NULL,e);
    C1MapClipRead clip={0};
    if(ordinal==919||ordinal==928)printf("parked leaf=%d open=%d done=%d pending=%u next=%u wake=%u partial=%.9g admits=%u up=%u attempt=%d link=%d\n",ordinal,f->open,f->done,f->count,f->nextNote,phaseWake,partial,admits,upGrant,attemptUpdate,linkCalls);
    if(modelTrial){
        assert(!cod1ControllerAnimation.busy&&!cod1ControllerAnimation.map.wake&&!cod1FaceFrameOperation);
        assert(phaseWake==1);
        printf("attachment=%d fault=%d leaf=%d opened=%d closed=%d denied=%d updates=%u links=%d\n",
            modelTrial,modelFault,ordinal,enters,exits,denials,upGrant,linkCalls);
        if(modelFault){
            assert(!rc&&t.state==GSC_SESSION_FAILED&&!c->controller&&!t.busy);
            assert(!upGrant&&!linkCalls&&!boxes&&!areas&&!checksumReads&&partial>0&&admits==1);
            assert(oldStep&&!oldStep(stepToken)&&!oldSelector(oldToken)&&!priorStart(startToken));
            assert(!cod1ControllerOperation.busy&&!cod1NormalUpdate.busy);
            assert(enters==1+(modelFault==16)&&exits==(modelFault!=1&&modelFault!=11&&modelFault!=12&&modelFault!=13));
            assert(denials==21*(enters+exits));
            assert(methodDamage==(modelFault!=11&&modelFault!=12&&modelFault!=13));
            if(modelFault==14){
                assert(retired&&lease.actorIndex==1&&!cod1NormalRecords[0]&&!cod1NormalRecords[1]);
                assert(!f->open&&!f->done&&!f->selected&&!cod1FaceFrames[1].selected);
                assert(!cod1GenericActors[1].used&&!cod1ActorXAnim[1].tree.live);
                assert(G_Cod1ActorLeaseCurrent(&lease)&&!memcmp(&nextOccupant,cod1Actors+1,sizeof(nextOccupant)));
                assert(G_Cod1ActorRelease(&lease,NULL,0));
            }else{
                C1NormalRecord*p=cod1NormalRecords[0];
                assert(!retired&&f->open&&!f->done&&!f->count&&!f->nextNote);
                assert(p&&p->updated==-1&&p->revision==1&&!p->value.firstUpdate);
                assert(!memcmp(&p->value,&reference,sizeof(reference))&&!memcmp(initial,g_entities[144].r.currentOrigin,12));
                if(modelFault==3)--cod1Actors->defaults.cell0774;
                if(modelFault==4)--cod1Actors->assignedModel.topology.topologySerial;
                if(modelFault==5||modelFault==10)--cod1Actors->dobj.summary.topologySerial;
                if(modelFault==6)cod1Actors->modelComposition.descriptors[1].tag[0]^=1;
                if(modelFault==7)--cod1Actors->registeredAttachments.models[0].resource.scene;
                if(modelFault==8)--cod1Actors->scriptedController.revision;
                if(modelFault==9)memcpy(g_entities[144].r.currentAngles,initial+3,12);
                assert(!memcmp(initial+3,g_entities[144].r.currentAngles,12)&&!memcmp(actorInitial,cod1Actors->nativeData.entity.origin,12));
                assert(!memcmp(actorInitial+3,cod1Actors->nativeData.entity.angles,12)&&cod1GenericActors->nodes[ordinal].phase==partial);
                assert(cod1Actors->registeredAttachments.count==4+(modelFault==1||modelFault==11||modelFault==13));
                assert(ActorMapLookModel(&lease,a));
            }
            printf("model refused=%d edited=%d retired=%d parked=%d steps=%u early=%d\n",
               modelFault,methodDamage,retired,f->open,admits,!!strstr(e,"actual phase6 animation service refused:"));
            dense_release();return;
        }
        assert(enters==exits&&enters==(modelTrial==1||modelTrial==3?2:1));
        assert(denials==(modelTrial==4?40:42)*enters);
        assert(a->registeredAttachments.count==(modelTrial==3?5:modelTrial==2?4:0));
        if(modelTrial==3)assert(!strcmp(a->modelComposition.descriptors[5].tag,"tag_weapon_left"));
    }
    if(loopFault){
        assert(attemptUpdate==1&&!rc&&t.state==GSC_SESSION_FAILED&&!c->controller&&!t.busy);
        assert(!linkCalls&&!boxes&&!areas&&!checksumReads&&!upGrant);
        assert(!cod1ControllerAnimation.busy&&!cod1FaceFrameOperation&&!cod1NormalUpdate.busy&&!cod1ControllerOperation.busy);
        assert(phaseWake==1&&partial>0&&admits==1&&oldStep&&!oldStep(stepToken));
        assert(!oldSelector(oldToken)&&!priorStart(startToken));
        printf("interrupted fault=%d leaf=%d wakes=%u partial=%.9g actual=%d open=%d up=%u links=%d reused=%d\n",
            loopFault,ordinal,phaseWake,partial,!!strstr(e,"actual phase6 animation service refused:"),f->open,upGrant,linkCalls,retired);
        if(loopFault==5){
            assert(retired&&lease.actorIndex==1&&!cod1NormalRecords[0]&&!cod1NormalRecords[1]);
            assert(!f->open&&!f->done&&!f->selected&&!cod1FaceFrames[1].selected);
            assert(!cod1GenericActors[1].used&&!cod1ActorXAnim[1].tree.live);
            assert(G_Cod1ActorLeaseCurrent(&lease)&&!memcmp(&nextOccupant,cod1Actors+1,sizeof(nextOccupant)));
            assert(G_Cod1ActorRelease(&lease,NULL,0));
        }else{
            C1NormalRecord*p=cod1NormalRecords[0];
            assert(!retired&&f->open&&!f->done&&!f->count&&!f->nextNote);
            assert(p&&p->updated==-1&&p->revision==1+(loopFault==3)&&!p->value.firstUpdate);
            assert(!memcmp(&p->value,&reference,sizeof(reference))&&!memcmp(initial,g_entities[144].r.currentOrigin,12));
            assert(!memcmp(initial+3,g_entities[144].r.currentAngles,12)&&!memcmp(actorInitial,a->nativeData.entity.origin,12));
            assert(!memcmp(actorInitial+3,a->nativeData.entity.angles,12));
            if(loopFault==1)--cod1Actors->dobj.summary.topologySerial;
            if(loopFault==2)--cod1Actors->scriptedController.revision;
            if(loopFault==3)--p->revision;
            if(loopFault==4)--cod1ActorXAnim->identity;
            assert(cod1GenericActors->nodes[ordinal].phase==partial);
        }
        dense_release();return;
    }
    if(sightTrial>0){
        assert(withModel&&linkCalls==1&&attemptUpdate==1&&!postDrift);
        assert(!rc&&t.state==GSC_SESSION_FAILED&&!c->controller&&!t.busy);
        assert(!boxes&&!areas&&!checksumReads&&!cod1NormalUpdate.busy);
        recover();
        assert(cod1NormalRecords[0]&&cod1NormalRecords[0]->updated==level.time&&cod1NormalRecords[0]->revision==2);
        assert(!memcmp(g_entities[144].r.currentOrigin,a->nativeData.entity.origin,12));
        assert(memcmp(initial,a->nativeData.entity.origin,12)&&g_entities[144].r.linkcount==2);
        assert(!oldUpdate(updateToken)&&oldSelector&&!oldSelector(oldToken));
        if(sightTrial==23)assert(strstr(e,pointFault>=23?"changed owner":"ENGINE point sight query refused"));
        inspectSight(ordinal,0);
        contactIdle();dense_release();return;
    }
    if(touchTrial&&touchFault){
        assert(withModel&&linkCalls==1&&attemptUpdate==1&&!postDrift);
        assert(!rc&&t.state==GSC_SESSION_FAILED&&!c->controller&&!t.busy);
        assert(!cod1ControllerOperation.busy&&!cod1NormalUpdate.busy);
        assert(cod1NormalRecords[0]&&cod1NormalRecords[0]->updated==level.time&&cod1NormalRecords[0]->revision==2);
        assert(!oldUpdate(updateToken)&&oldSelector&&!oldSelector(oldToken));
        assert(boxes==1&&areas==((touchFault==15||touchFault==16)?2:1)&&!checksumReads);
        assert(!delivered&&!insideTouch&&tip==1&&touchNoise==12*touchAuth);
        assert(capsuleCount==(touchFault!=13&&touchFault!=14)&&solidCount==capsuleCount);
        assert(touchAuth==(touchFault>=15)&&touchDone==(touchFault==15||touchFault==16));
        assert(displaced==(touchFault==12||touchFault==15||touchFault==17));
        if(displaced)assert(!memcmp(&displacedBrush,g_entities+141,sizeof(displacedBrush)));
        if(touchFault==6)--cod1EntityGeneration[144];
        if(touchFault==10)--gscFrameCursor.mapClock.q.binding.resources.scripted;
        if(touchFault==11||touchFault==18)--cod1Actors->defaults.cell0774;
        contactIdle();
        printf("fault touch=%d shape=%d areas=%d auth=%d denied=%d returned=%d visits=%d replaced=%d\n",
            touchFault,capsuleCount,areas,touchAuth,touchNoise,touchDone,touchCallback,displaced);
        dense_release();
        return;
    }
    if(checkContacts>=2){
        int n=checkContacts;
        assert(withModel&&linkCalls==1&&attemptUpdate==1&&!postDrift);
        assert(!rc&&t.state==GSC_SESSION_FAILED&&!c->controller&&!t.busy);
        assert(boxes==1&&areas==(n==8||n==9?0:n==5||n==6?2:1)&&!checksumReads);
        assert(!cod1ControllerOperation.busy&&!cod1NormalUpdate.busy);
        assert(cod1NormalRecords[0]&&cod1NormalRecords[0]->updated==level.time&&cod1NormalRecords[0]->revision==2);
        assert(!memcmp(g_entities[144].r.currentOrigin,a->nativeData.entity.origin,12));
        assert(memcmp(initial,a->nativeData.entity.origin,12));
        assert(!oldUpdate(updateToken)&&oldSelector&&!oldSelector(oldToken));
        assert(g_entities[144].r.linkcount==2);
        if(n==4)--cod1EntityGeneration[143];
        if(n==5)--gscFrameCursor.mapClock.q.binding.resources.scripted;
        contactIdle();
        printf("contact-refusal=%d leaf=%u boxes=%d areas=%d pose=%d link=%d\n",n,ordinal,boxes,areas,cod1NormalRecords[0]->value.firstUpdate,g_entities[144].r.linkcount);
        dense_release();
        return;
    }
    if(worldFault){
        assert(withModel&&linkCalls==1&&attemptUpdate==1&&postDrift==(worldFault>=6));
        assert(!rc&&t.state==GSC_SESSION_FAILED&&!c->controller&&!t.busy);
        assert(!boxes&&!areas&&!checksumReads&&!cod1ControllerOperation.busy&&!cod1NormalUpdate.busy);
        assert(cod1NormalRecords[0]&&cod1NormalRecords[0]->updated==level.time&&cod1NormalRecords[0]->revision==2);
        assert(!memcmp(g_entities[144].r.currentOrigin,a->nativeData.entity.origin,12));
        assert(memcmp(initial,a->nativeData.entity.origin,12));
        assert(!oldUpdate(updateToken)&&oldSelector&&!oldSelector(oldToken));
        int count=g_entities[144].r.linkcount;
        printf("link-refusal=%d leaf=%u entered=%d drift=%d count=%d boxes=%d committed=%d\n",worldFault,ordinal,linkCalls,postDrift,count,boxes,cod1NormalRecords[0]->value.firstUpdate);
        assert(count==1+(worldFault>=6)+(worldFault==8));
        if(worldFault==6)--cod1Actors->dobj.summary.topologySerial;
        if(worldFault==7)g_entities[144].r.absmin[0]-=1;
        if(worldFault==8)--g_entities[144].r.linkcount;
        if(worldFault==9)--gscFrameCursor.mapClock.q.binding.resources.scripted;
        if(worldFault==10)--cod1Actors->defaults.cell0774;
        dense_release();
        return;
    }
    if(updateFault){
        C1NormalRecord*p=cod1NormalRecords[0];
        printf("update-refusal=%d leaf=%d select=%d start=%u step=%u grant=%u blocked=%u changed=%u revision=%llu first=%d\n",
            updateFault,ordinal,grants,startGrants,admits,upGrant,upBlock,interruptedUpdate,p?p->revision:0,p?p->value.firstUpdate:-1);
        assert(!rc&&t.state==GSC_SESSION_FAILED&&!t.busy&&!c->controller&&pauses==1&&attemptUpdate==1);
        assert(strstr(e,"normal controller prefix refused:"));
        assert(grants==1&&startGrants==1&&admits==1&&upGrant==1&&upBlock>=14&&interruptedUpdate==(updateFault>=3));
        assert(p&&p->updated==-1&&p->revision==1+(updateFault==3)&&!p->value.firstUpdate);
        assert(!memcmp(&p->value,&reference,sizeof(reference))&&!memcmp(initial,g_entities[144].r.currentOrigin,12));
        assert(!memcmp(initial+3,g_entities[144].r.currentAngles,12)&&!memcmp(actorInitial,a->nativeData.entity.origin,12));
        assert(!memcmp(actorInitial+3,a->nativeData.entity.angles,12));
        assert(!cod1NormalUpdate.busy&&!cod1FaceFrameOperation&&!cod1ControllerOperation.busy&&!oldUpdate(updateToken));
        assert(!boxes&&!checksumReads&&cod1GenericActors->revision-beforeGraph==3+2*phaseWake);
        if(updateFault==3)--p->revision;
        if(updateFault==4)--cod1FaceFrames->gameFrame;
        if(updateFault==5)--gscFrameCursor.mapClock.q.binding.resources.scripted;
        if(updateFault==6)--cod1ActorXAnim->identity;
        if(updateFault==7)--NativeStaticFind(&lease.entity)->stored.anglelerprateBits;
        dense_release();
        return;
    }
    if(!refusal&&!stepFault){
        assert(cod1NormalRecords[0]);
        C1NormalRecord*rec=cod1NormalRecords[0];
        printf("updated grant=%u reads=%u blocked=%u rc=%d session=%d ready=%d first=%d changed=%d selection=%llu task=%llu receipt=%llu result=%d present=%d now=%d age=%d revision=%llu actor=%g entity=%g\n",upGrant,upRead,upBlock,rc,t.state,c->controller,rec->value.firstUpdate,observedRun.source_changed,
           observedRun.selection_serial,observedRun.task_serial,observedRun.main_receipt,observedRun.frontier,observedRun.record_present,
           level.time,rec->updated,rec->revision,a->nativeData.entity.origin[1],g_entities[144].r.currentOrigin[1]);
        printf("physical boxes=%d areas=%d checksum=%d\n",boxes,areas,checksumReads);
        assert(!oldUpdate(updateToken)&&rc==2&&attemptUpdate==1&&pauses==2&&c->controller==1);
        assert(t.state==GSC_SESSION_RUNNING&&!t.busy&&grants==1&&readsSelect&&rejections==13);
        assert(startGrants==1&&admits==1&&upGrant==1&&upBlock==14&&upRead&&boxes==1&&areas==2&&!checksumReads);
        assert(observedRun.source_changed&&observedRun.selection_serial==1&&observedRun.task_serial&&observedRun.main_receipt);
        assert(observedRun.frontier==(touchTrial&&touchTrial!=2?C1_STATE9_MAP_TOUCH_RETURNED:C1_STATE9_EMPTY_CONTACT_RETURNED)&&observedRun.record_present);
        assert(phaseWake==(ordinal==918||ordinal==919||ordinal==928));
        const c1XAnimRow_t*leaf=C1XAnimGet(&cod1ActorXAnim[0].tree,ordinal);
        C1GARecord*r=cod1GenericActors;
        assert(withModel&&admits==1&&permits>1&&blocked==15&&!interrupted);
        assert(!f->open&&f->done&&!f->count&&!f->nextNote&&f->tick==level.time&&f->gameFrame==level.framenum);
        assert(rec->revision==2&&rec->updated==level.time);
        printf("phase6 leaf=%d admits=%u permits=%u blocked=%u open=%d done=%d count=%u r=%llu tree=%llu phase=%.9g cursor=%d current=%g goal=%g rate=%g wake=%u partial=%.9g bytes=%u\n",ordinal,admits,permits,blocked,
            f->open,f->done,f->count,r->revision-beforeGraph,cod1ActorXAnim->tree.revision-beforeTree,
            leaf->server.phase,(int)leaf->flag.cursor,leaf->server.currentWeight,leaf->server.goalWeight,leaf->server.rate,
            phaseWake,partial,(unsigned)strlen(observedPayload));
        assert(phaseWake==(ordinal==918||ordinal==919||ordinal==928));
        const c1anm14Metadata_t*m=cod1LocoResources.metadata[ordinal];
        c1atl14Node_t expected=dense.nodes[ordinal];
        c1afl14State_t flags=dense.notify->flags[ordinal];
        c1anc14Step_t first={0},again={0};
        float dt;
        assert(ActorGenericDt(50,&dt));
        assert(m&&advance_reference(ordinal,m,&expected,&flags,dt,&first));
        assert(first.count==phaseWake&&first.resume==phaseWake);
        if(first.resume){
            assert(first.usedDt>0&&first.usedDt<dt&&expected.phase==partial&&expected.oldPhase==0);
            assert(first.payload[0]==m->notes[0].token);
            assert(advance_reference(ordinal,m,&expected,&flags,dt,&again));
            assert(!again.resume&&!again.count&&again.usedDt==dt);
        }else assert(first.usedDt==dt);
        assert(!memcmp(&leaf->server,&expected,sizeof(expected))&&!memcmp(&leaf->flag,&flags,sizeof(flags)));
        printf("reference leaf=%d again=%u first=%.9g last=%.9g old=%.9g\n",ordinal,first.resume,first.usedDt,again.usedDt,expected.oldPhase);
        assert(r->revision-beforeGraph==4+2*phaseWake&&cod1ActorXAnim->tree.revision-beforeTree==2+phaseWake);
        assert(leaf->flag.cursor==phaseWake&&leaf->flag.token==ordinal+1&&leaf->registrationGeneration==1);
        assert(leaf->server.currentWeight==dense.nodes[ordinal].currentWeight&&leaf->server.goalWeight==1&&
               leaf->server.oldPhase==0&&leaf->server.phase>partial&&leaf->server.rate==1);
        assert(!memcmp(&r->nodes[ordinal],&leaf->server,sizeof(leaf->server)));
        assert(!memcmp(&r->notify->flags[ordinal],&leaf->flag,sizeof(leaf->flag)));
        assert(r->notify->nameCount==1&&r->notify->generation[ordinal]==1&&r->notify->serial==1&&
            !strcmp(ActorGenericName(r,ordinal),"sample"));
        assert(cod1MapTrees.projection[0].tree==cod1ActorXAnim->tree.revision&&cod1MapTrees.projection[0].record==r->revision);
        poseCount=0;check_pose(ordinal,&reference,1);
        assert(GscTestResumeFrame(level.time)&&GscMapControllerFrames(level.time,pauseFrame,e,sizeof(e))==1&&attemptUpdate==1);
        if(sightTrial){
            inspectSight(ordinal,0);
            if(enemyTrial){
                const int drop=enemyTrial>4?2:22;
                assert(pointCase==1&&(sightTrial==-7||sightTrial==-8)&&ordinal==914);
                visit_next(ordinal);inspectSight(ordinal,1);
                through_end(ordinal);
                printf("enemy-cycle case=%d team=%u first=%d expiry=%d drop=%d time=%d ticks=%d now=%d refs=%u deadline=%d\n",
                    enemyTrial,cod1Sentients->defaults.team,pointStart,pointStart+1000,drop,pointStart+drop*50,drop+2,
                    level.time,cod1Sentients[1].nativeAttackers3c,cod1Sentients->nativeEnemyDeadline38);
            }else if(!chosen()){visit_next(ordinal);inspectSight(ordinal,1);}
        }else if(touchTrial){checkTouch(1);visit_next(ordinal);checkTouch(2);}
        else{visit_next(ordinal);through_end(ordinal);}
        dense_release();
        return;
    }
    assert(!c->controller&&pauses==1&&a->scriptState.current.present&&a->scriptState.reason.present&&
         !strcmp(a->scriptState.current.text,"Scripted Main")&&!strcmp(a->scriptState.reason.text,"code"));
    assert(grants==1&&readsSelect&&rejections==13&&oldSelector&&!oldSelector(oldToken));
    C1NormalRecord*record=cod1NormalRecords[0];
    const c1XAnimRow_t*leaf=C1XAnimGet(&cod1ActorXAnim[0].tree,ordinal);
    C1GARecord*r=cod1GenericActors;
    assert(!rc&&t.state==GSC_SESSION_FAILED&&!t.busy);
    assert(!cod1MapReview&&!cod1NormalOperation.busy&&!cod1NormalOperation.record&&!cod1FaceFrameOperation);
    assert(priorStart&&!priorStart(startToken)&&startGrants==1&&startDenied==14&&observes&&disrupts==!!refusal);
    if(refusal){
        assert(!record&&strstr(e,"line 14: native normal scripted start refused:"));
        assert(a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED&&a->scriptedAux.record==FRESH_AUX_EMPTY);
        assert(a->scriptedAux.revision==beforeAux&&!r->notify->nameCount&&!r->notify->serial);
        assert(!leaf&&cod1ActorXAnim->tree.revision==beforeTree&&r->revision==beforeGraph+(refusal==4));
        switch(refusal){
           case 1:--cod1Actors->defaults.cell0774;break;
           case 2:g_entities[144].r.currentOrigin[0]-=3;break;
           case 3:--cod1ActorXAnim->tree.serverPoseRevision;break;
           case 4:--r->revision;break;
           case 5:--cod1FaceFrames->gameFrame;break;
           case 6:--gscFrameCursor.mapClock.q.binding.resources.scripted;break;
           case 7:break;
           case 8:--cod1ActorXAnim->identity;break;
        }
        check_projection_at(level.time);
        printf("drift=%d leaf=%u start=%u denied=%u tree=0 record=0 names=0\n",refusal,ordinal,startGrants,startDenied);
        dense_release();
        return;
    }
    assert(record&&record->present&&leaf&&startReads==1);
    assert(!oldStep||!oldStep(stepToken));
    assert(!cod1ControllerAnimation.busy);
    if(stepFault>0){
        assert(withModel&&admits==1&&blocked==15&&interrupted==1&&permits>1);
        switch(stepFault){
            case 1:--cod1Actors->defaults.cell0774;break;
            case 2:--cod1NormalRecords[0]->revision;break;
            case 3:--cod1ActorXAnim->tree.serverPoseRevision;break;
            case 4:--cod1GenericActors->revision;break;
            case 5:--cod1FaceFrames->gameFrame;break;
            case 6:--gscFrameCursor.mapClock.q.binding.resources.scripted;break;
            case 7:break;
            case 8:--cod1ActorXAnim->identity;break;
        }
    }
    assert(stepFault>0||(!withModel&&!admits&&!permits&&!interrupted));
    assert(!phaseWake);
    printf("step-refusal=%d leaf=%d granted=%u denied=%u changed=%u\n",stepFault,ordinal,admits,blocked,interrupted);
    assert(strstr(e,"actual phase6 animation service refused:"));
    assert(record->revision==1&&record->created==level.time&&record->updated==-1);
    assert(!memcmp(&record->lease,&lease,sizeof(lease))&&record->runtime==m->runtime&&record->catalog==m->catalog);
    assert(!record->clockSelection&&record->resources==cod1ScriptedResources.revision);
    assert(record->clipNative==cod1GenericSourceOrder.order[ordinal]&&!memcmp(&record->value,&reference,sizeof(reference)));
    assert(r->revision==beforeGraph+1&&a->scriptedAux.revision==beforeAux+1&&cod1ActorXAnim->tree.revision==beforeTree+1);
    assert(cod1MapTrees.projection[0].tree==cod1ActorXAnim->tree.revision&&cod1MapTrees.projection[0].record==r->revision);
    assert(!memcmp(r->nodes,dense.nodes,C1GA_COUNT*sizeof(*r->nodes)));
    assert(!memcmp(r->notify,dense.notify,sizeof(*r->notify))&&ActorGenericNamesEqual(r,&dense));
    assert(leaf->flag.token==ordinal+1&&leaf->registrationGeneration==1&&r->notify->nameCount==1&&
        leaf->server.goalWeight==1&&leaf->server.phase==0&&leaf->server.rate==1&&leaf->flag.cursor==0);
    assert(!strcmp(ActorGenericName(r,ordinal),"sample"));
    assert(ActorReserveProjection(r));
    C1MapSetReview review={0};review.items=review.local;review.capacity=4;
    assert(C1XAnimStart(&review.tx,&cod1ActorXAnim->tree)&&ActorMapReviewRows(&review,r,0)&&review.names==1);
    C1XAnimDiscard(&review.tx);if(review.items!=review.local)free(review.items);
    printf("record leaf=%u start=%u read=%u denied=%u token=%u serial=%llu count=%u phase=%g weight=%g goal=%g cursor=%d name=%s dense=%u basis=%u\n",
       ordinal,startGrants,startReads,startDenied,leaf->flag.token,leaf->registrationGeneration,r->notify->nameCount,leaf->server.phase,
       leaf->server.currentWeight,leaf->server.goalWeight,(int)leaf->flag.cursor,ActorGenericName(r,ordinal),C1GA_COUNT,(unsigned)sizeof(reference));
    dense_release();
    assert(a->turretMount.currentTop==1&&a->turretMount.currentStack[1]==9&&!queue.command_count);
    assert(m->currentSource==4&&m->selectionSerial==1&&m->lastSelectionFrame==f->frame);
    assert(a->scriptedAux.prefix==FRESH_PREFIX_UNUSED&&a->scriptedAux.record==FRESH_AUX_OWNED);
    assert(ActorMapClipRead(ordinal,lease.entity.epoch,&clip));
    assert(ActorScriptedIndex(ordinal)==-1&&!ActorScriptedBody(ordinal)&&!ActorScriptedRoot(ordinal));
    assert(clip.root&&clip.body&&clip.metadata);
    printf("proof now=%d grants=%d reads=%d rejected=%d scripted=%d loco=%d leaf=%u frame=%llu\n",
       level.time,grants,readsSelect,rejections,ActorScriptedIndex(ordinal),
       !!clip.root&&!!clip.body&&!!clip.metadata,(unsigned)ordinal,f->frame);
    assert(!run.selection_serial&&!run.task_serial&&!run.main_status&&!run.main_receipt&&!run.record_present);
    assert(!gsc_session_r243_controller_prefix(gscTestSession,gscTestId,&lease.entity,serial,c->q.generation,&run,e,sizeof(e)));
    assert(m->selectionSerial==1&&grants==1&&!oldSelector(oldToken));
}
void finish(void){
    if(oldCurrent){assert(!oldCurrent(oldCtx));++expired;}
    assert(expired==2*invokes&&injected==(fault>=12&&fault!=16));
    assert(installed==2+2*ticks);
    printf("end wide=%d case=%d model=%d installed=%d look=%d reviews=%d expired=%d rejected=%d live=%d\n",
        wide,fault,withModel,installed,lookCount,observed,expired,rejected,cod1ActorXAnim->tree.live);
    assert(ticks==1||ticks==2);
    if(placedFlow&&!retired){
        endRow();
        if(!withModel)cod1Actors->spatial.linked=g_entities[144].r.linked=0;
    }
    if(sightTrial)closeSight();
    if(!retired)modelClear();
    if(!retired)assert(G_Cod1ActorRelease(&lease,NULL,0));
    assert(!ActorMapTreeForLease(&lease)&&!cod1GenericActors->used&&!cod1ActorXAnim->tree.live);
    ActorLookReset();ActorPoolReset();ActorGenericReset();assert(!cod1MapTrees.ready&&!cod1ActorXAnim->tree.slots);
    assert(!cod1GenericMapOwner.program&&!cod1LocoResources.epoch&&!cod1GenericTopology.count);
    gscTestSession=NULL;
}
/* This path actually uses the public placed-INIT operation and the normal
 * return from the Session. Control only its pre-existing completed row,
 * model inputs and prelude. No script or GAME store supplies the clock. */
static int(*parentCurrent)(void*);
static void*parentContext;
static int returnCalls,frameCalls,damaged;
static int observeCurrent(void*p){
    assert(p==parentContext&&parentCurrent&&parentCurrent(p));
    C1ControllerOperation*o=&cod1ControllerOperation;
    if(o->busy&&o->checking&&cod1FaceFrameOperation){
        assert(ActorControllerMapFrame(cod1FaceFrameOperation));
        assert(!G_Cod1ActorPlacedMapDataCurrent(&bank,C1GA_COUNT-1));
        assert(!o->map.session&&o->map.placed==cod1PlacedControllerScope.borrowed);
        if(++frameCalls==2&&variant>=20&&variant<=29){
            ++damaged;
            switch(variant){
            case 20:return 0;
            case 21:assert(!ActorControllerCurrent(o));break;
            case 22:++cod1Actors->defaults.cell0774;break;
            case 23:++cod1GenericMapOwner.early;break;
            case 24:++cod1MapTrees.generation;break;
            case 25:++cod1GenericLookRevision;break;
            case 26:++cod1GenericMapPeer;break;
            case 27:++cod1ActorXAnim->tree.serverPoseRevision;break;
            case 28:assert(!G_Cod1ActorScriptedClockSelect(&lease.entity,level.time,ActorControllerCurrent,o));break;
            case 29:++o->map.bank.program;break;
            }
        }
    }
    return 1;
}
int observeReturn(void*u,const GscPlacedInitReturnRequest*input,char*error,size_t n,int(*cur)(void*),void*ctx){
    C1GARecord*r=cod1GenericActors;
    C1ActorXAnim*x=cod1ActorXAnim;
    GscPlacedInitReturnRequest copy=*input;
    const GscPlacedInitReturnRequest*given=input;
    unsigned first=x->tree.rows[1].ordinal;
    assert(placedFlow&&!parentCurrent&&!parentContext&&cur(ctx)==1);
    assert(input->init.now_ms==0&&input->host_now_ms==level.time&&input->session_id==bank.id&&
        input->program_identity==bank.program&&input->init.runtime_identity==ready.instance&&
        input->init.catalog_identity==ready.space&&input->init.task_serial);
    assert(cod1PlacedControllerScope.active&&!cod1SpawnControllerScope.active);
    ++returnCalls;
    parentCurrent=cur;parentContext=ctx;
    switch(variant){
    case 10:given=&copy;break;
    case 11:++cod1GenericMapOwner.program;break;
    case 12:++cod1GenericMapOwner.id;break;
    case 13:++cod1ActorRegisteredModels[5].epoch;break;
    case 14:++cod1MapTrees.projection[0].record;break;
    case 15:++cod1MapTrees.projection[0].tree;break;
    case 16:++copy.init.runtime_identity;given=&copy;break;
    case 17:++copy.init.task_serial;given=&copy;break;
    case 18:++r->tick;break;
    case 19:++cod1GenericReceipt;break;
    case 30:++r->nodes[first].oldCycle;break;
    case 31:++x->identity;break;
    }
    int ok=G_Cod1ActorPlacedInitReturn(u,given,error,n,observeCurrent,ctx);
    switch(variant){
    case 11:--cod1GenericMapOwner.program;break;
    case 12:--cod1GenericMapOwner.id;break;
    case 13:--cod1ActorRegisteredModels[5].epoch;break;
    case 14:--cod1MapTrees.projection[0].record;break;
    case 15:--cod1MapTrees.projection[0].tree;break;
    case 18:--r->tick;break;
    case 19:--cod1GenericReceipt;break;
    case 22:--cod1Actors->defaults.cell0774;break;
    case 23:--cod1GenericMapOwner.early;break;
    case 24:--cod1MapTrees.generation;break;
    case 25:--cod1GenericLookRevision;break;
    case 26:--cod1GenericMapPeer;break;
    case 27:--x->tree.serverPoseRevision;break;
    case 30:--r->nodes[first].oldCycle;break;
    case 31:--x->identity;break;
    }
    if(ok)assert(!G_Cod1ActorPlacedInitReturn(u,input,error,n,cur,ctx));
    parentCurrent=NULL;parentContext=NULL;
    return ok;
}
int exercisePlaced(const GscActorBootstrapServices*api,GscPlacedInitRun*out,char*e,size_t n){
    C1GARecord*r=cod1GenericActors;
    C1ActorXAnim*x=cod1ActorXAnim;
    cod1ActorRecord_t*a=cod1Actors;
    C1FaceFrame*frame=cod1FaceFrames;
    cod1ActorScriptedController_t*m=&a->scriptedController;
    cod1ActorScriptedController_t before=*m;
    unsigned low=(variant%2?0x1042:0xffff),block=(wide?1:0x100);
    static GscPlacedInitRun repeated;
    cod1ActorLease_t given=lease;
    int now=level.time;
    assert(placedFlow&&now==startNow()&&api->placed_init_return_current&&!api->placed_cohort);
    assert(!cod1PlacedInitBusy&&!cod1PlacedControllerScope.active&&!cod1SpawnControllerScope.active);
    beginRow(lease);
    a->positionPostinit=a->placedTargetApplied=a->spatial.linked=g_entities[144].r.linked=1;
    a->defaults.pathWords[(0x6f8-0x374)/4]=low;
    a->defaults.cell0774=block;
    a->nativeData.entity.cell01a4=0xabcd;a->nativeData.entity.cell01a8=0xdeaf;
    assert(!a->placedInitAttempted&&G_Cod1ActorBootstrapPostinitCurrent(&given));
    assert(!m->entered&&!frame->selected&&m->initialized&&m->revision==1);
    retired=cleanup=returnCalls=frameCalls=damaged=0;
    int ok=G_Cod1ActorPlacedInitInitial(api,&given,out,e,n);
    printf("placed wide=%d variant=%d model=%d now=%d low=%u block=%u ok=%d returns=%d frames=%d drift=%d\n",
        wide,variant,withModel,now,low,block,ok,returnCalls,frameCalls,damaged);
    if(ok!=(variant<10)||returnCalls!=1)printf("problem %s\n",e);
    assert(ok==(variant<10)&&returnCalls==1&&damaged==(variant>=20&&variant<=29));
    assert(installed==1&&lookCount==1&&a->placedInitAttempted&&!cleanup);
    assert(!cod1PlacedControllerScope.active&&!cod1PlacedInitBusy&&!cod1ControllerOperation.busy&&
        !cod1ControllerProviderGate.entered&&!cod1ControllerProviderGate.pending&&
        !cod1GenericOperation.busy&&!cod1MapReview&&!cod1FaceFrameOperation);
    if(ok){
        ++installed;
        assert(frameCalls==2&&out->entry.task_serial&&out->currentstate_completed&&out->root_pop_observed);
        assert(G_Cod1ActorPlacedInitCohortCurrent(&given,out));
        assert(out->entry_scope_released&&out->entry.status==GSC_ENTITY_ENTRY_RETURNED&&!out->active_children);
        assert(m->entered&&m->initTask==out->entry.task_serial&&m->entered_ms==now&&m->revision==2);
        assert(m->runtime==ready.instance&&m->catalog==ready.space&&!m->currentSource&&r->revision==3);
        assert(frame->selected&&frame->scripted&&frame->scriptedCount>2&&!frame->count&&!frame->open&&
            frame->identity==x->identity&&frame->tick==now&&frame->gameFrame==level.framenum&&
            !memcmp(&frame->lease,&lease,sizeof(lease))&&frame->runtime==r->runtime&&frame->catalog==r->catalog);
        assert(!a->defaults.cell0774&&m->timer28==500&&m->timer2c==now+50&&m->timer34==now+2000);
        assert(!a->defaults.pathWords[(0x6f4-0x374)/4]&&a->defaults.pathWords[(0x6f8-0x374)/4]==low);
        assert(a->nativeData.entity.cell01a4==now&&a->nativeData.entity.cell01a8==2);
        printf("stored %d %u %u %d %d %d %u %u %u %u %u\n",now,low,block,m->timer28,m->timer2c,m->timer34,
            a->defaults.pathWords[(0x6f4-0x374)/4],a->defaults.pathWords[(0x6f8-0x374)/4],a->defaults.cell0774,
            a->nativeData.entity.cell01a4,a->nativeData.entity.cell01a8);
        assert(!G_Cod1ActorPlacedInitInitial(api,&given,&repeated,NULL,0));
        assert(G_Cod1ActorPlacedInitCohortCurrent(&given,out)&&m->revision==2);
    }else{
        assert(!frame->selected&&!memcmp(&before,m,sizeof(before))&&r->revision==2);
        assert(a->nativeData.entity.cell01a4==0xabcd&&a->nativeData.entity.cell01a8==0xdeaf);
        assert(a->defaults.cell0774==block&&!G_Cod1ActorPlacedInitCohortCurrent(&given,out));
    }
    check_projection_at(level.time);
    assert(ok);captureOwner();
    return ok;
}
#include "current.inc"
