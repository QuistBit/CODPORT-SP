#include "g_cod1_actor_tag_matrix584.h"
/* Include after actual generic owner. No gun, no bind/current fallback. */
#include "../../qcommon/cod1_actor_tags14.h"
#include "../../qcommon/cod1_actor_unmounted_tree14.h"
#include "../g_cod1_actor_unmounted_tags.h"
typedef struct {uint64_t epoch;cod1ActorModelComposition_t composition;c1ad14Resource_t*full;C1GroupTagBinding *binding[2];} C1UActorTagResource;
static C1UActorTagResource cod1UnmountedTagResources[8];
static uint64_t cod1UnmountedTagBusy,cod1UnmountedTagSerial;
static int ActorUnmountedTagPrivate(const void*p,size_t n){unsigned i,j;if(ActorGroupTagPrivate(p,n)||ActorOverlap(p,n,cod1UnmountedTagResources,sizeof(cod1UnmountedTagResources))||ActorOverlap(p,n,&cod1UnmountedTagBusy,sizeof(cod1UnmountedTagBusy))||ActorOverlap(p,n,&cod1UnmountedTagSerial,sizeof(cod1UnmountedTagSerial)))return 1;for(i=0;i<8;i++){c1ad14Resource_t*r=cod1UnmountedTagResources[i].full;if(ActorOverlap(p,n,cod1UnmountedTagResources[i].binding[0],sizeof(C1GroupTagBinding))||ActorOverlap(p,n,cod1UnmountedTagResources[i].binding[1],sizeof(C1GroupTagBinding)))return 1;if(r){if(ActorOverlap(p,n,r,sizeof(*r))||ActorOverlap(p,n,r->assembly,sizeof(*r->assembly)))return 1;for(j=0;j<8;j++)if(r->raw[j]&&ActorOverlap(p,n,r->raw[j],sizeof(*r->raw[j])))return 1;}}return 0;}
static void ActorUnmountedTagReset(void){unsigned i;ActorGroupBonesForget(C1BONE_UNMOUNTED,C1BONE_DISMOUNT);if(!++cod1UnmountedTagSerial)++cod1UnmountedTagSerial;for(i=0;i<8;i++){free(cod1UnmountedTagResources[i].binding[0]);free(cod1UnmountedTagResources[i].binding[1]);C1AD14_Free(cod1UnmountedTagResources[i].full);memset(cod1UnmountedTagResources+i,0,sizeof(*cod1UnmountedTagResources));}}
typedef struct {const GscEntityRef*borrowed;const char*name;char copiedName[128];uint64_t serial;GscEntityRef actor;cod1ActorLease_t lease;cod1ActorRecord_t actorBefore;gentity_t entityBefore;cod1ActorModelComposition_t composition;float origin[3],angles[3],weights[98],phases[2][21];int now;int(*current)(void*);void*context;} C1UActorTagCall;
static int ActorUnmountedTagUninterrupted(void*ctx){(void)ctx;return 1;}
static int ActorUnmountedTagCurrent(C1UActorTagCall*c){float weights[98],phases[2][21];cod1ActorRecord_t*a;if(!c||c->serial!=cod1UnmountedTagSerial||!ActorGoalBuffers(c->borrowed,sizeof(*c->borrowed),NULL,0,NULL,0)||!ActorGoalBuffers(c->name,strlen(c->copiedName)+1,NULL,0,NULL,0)||memcmp(c->borrowed,&c->actor,sizeof(c->actor))||memcmp(c->name,c->copiedName,strlen(c->copiedName)+1)||!ActorLeaseValid(&c->lease)||!cod1EntityReady||level.spawning||level.restarted||c->now!=level.time)return 0;a=cod1Actors+c->lease.actorIndex;if(a->turretMount.mounted||memcmp(a,&c->actorBefore,sizeof(*a))||memcmp(g_entities+c->actor.slot,&c->entityBefore,sizeof(c->entityBefore))||!a->dobj.present||a->dobj.busy||a->dobj.summary.skippedCount||a->dobj.summary.modelCount!=c->composition.descriptorCount||!G_Cod1ActorUnmountedSample(&c->actor,c->now,weights,phases,ActorUnmountedTagUninterrupted,NULL))return 0;return !memcmp(weights,c->weights,sizeof(weights))&&!memcmp(phases,c->phases,sizeof(phases));}
static int ActorUnmountedTagFence(C1UActorTagCall*c){return ActorUnmountedTagCurrent(c)&&c->current(c->context)==1&&ActorUnmountedTagCurrent(c);}
static void*ActorUnmountedTagRead(C1UActorTagCall*c,const char*path,size_t*size){fileHandle_t f=0;void*p=NULL;int n=trap_FS_FOpenFile(path,&f,FS_READ);if(!ActorUnmountedTagFence(c)||n<1||n>16*1024*1024||!f)goto done;p=malloc(n);if(!p)goto done;memset(p,0,n);trap_FS_Read(p,n,f);if(!ActorUnmountedTagFence(c)){free(p);p=NULL;}else *size=n;done:if(f)trap_FS_FCloseFile(f);if(!ActorUnmountedTagFence(c)){free(p);p=NULL;}return p;}
static C1UActorTagResource*ActorUnmountedTagResource(C1UActorTagCall*c){C1UActorTagResource staged,*slot=NULL;c1at14Input_t input[8];void*models[8]={0},*parts[8]={0};char partNames[8][128],path[256];c1mrModelHeader_t header;unsigned i;int ok=0;
 for(i=0;i<8;i++){if(cod1UnmountedTagResources[i].epoch==c->actor.epoch&&!memcmp(&cod1UnmountedTagResources[i].composition,&c->composition,sizeof(c->composition)))return cod1UnmountedTagResources+i;if(!cod1UnmountedTagResources[i].full&&!slot)slot=cod1UnmountedTagResources+i;}if(!slot)return NULL;memset(&staged,0,sizeof(staged));memset(input,0,sizeof(input));staged.epoch=c->actor.epoch;staged.composition=c->composition;if(!c->composition.descriptorCount||c->composition.descriptorCount>8)goto done;
 for(i=0;i<c->composition.descriptorCount;i++){const char*model=c->composition.descriptors[i].model;const char*tag=c->composition.descriptors[i].tag;if(!memchr(model,0,128)||strncmp(model,"xmodel/",7)||!C1DT_String(tag))goto done;models[i]=ActorUnmountedTagRead(c,model,&input[i].modelBytes);if(!models[i]||!C1MR_DecodeModel(models[i],input[i].modelBytes,&header)||!C1MR_CopyName(header.lodName[0],partNames[i]))goto done;Com_sprintf(path,sizeof(path),"xmodelparts/%s",partNames[i]);parts[i]=ActorUnmountedTagRead(c,path,&input[i].partsBytes);if(!parts[i])goto done;input[i].model=models[i];input[i].parts=parts[i];input[i].modelName=model+7;input[i].partsName=partNames[i];input[i].tag=tag;}
 if(!C1AD14_Create(input,c->composition.descriptorCount,&staged.full)||!ActorUnmountedTagFence(c)||slot->full)goto done;*slot=staged;staged.full=NULL;ok=1;
 done:for(i=0;i<8;i++){free(models[i]);free(parts[i]);}C1AD14_Free(staged.full);return ok?slot:NULL;
}
static int ActorUnmountedPose(const C1UActorTagCall *call,
                    const c1ad14Resource_t *resource,c1aw14Pose_t *pose){
    c1ast14Bank_t bank;
    c1ast14Node_t nodes[C1ALT14_NODES];
    c1ab14Accumulator_t accumulated[128];
    unsigned group,j,count;
    if(cod1GenericActors[call->lease.actorIndex].detachedMG){
        const c1ab14Clip_t *mg[2][21];
        for(group=0;group<2;group++)for(j=0;j<21;j++)mg[group][j]=cod1TurretBodies[group][20-j];
        if(!C1ALT14_Bank(resource,mg,&cod1GenericLookBank,&bank) ||
           !C1ALT14_Nodes(call->weights,call->phases,nodes))return 0;
        count=C1ALT14_NODES;
    }else{
        if(!C1AUT14_Bank(resource,&cod1GenericUnmountedBank,&bank) ||
           !C1AUT14_Nodes(call->weights,call->phases,nodes))return 0;
        count=C1AUT14_NODES;
    }
    return C1AST14_Sample(&bank,nodes,count,accumulated,128) &&
           C1AD14_Build(resource,accumulated,bank.bones,pose);
}
static int ActorUnmountedTagBegin(C1UActorTagCall *c,const GscEntityRef *actor,
    const char *name,int now,int(*current)(void*),void *context){
    memset(c,0,sizeof(*c));
    c->serial=cod1UnmountedTagSerial;
    c->borrowed=actor;c->actor=*actor;c->name=name;strcpy(c->copiedName,name);
    c->now=now;c->current=current;c->context=context;
    if(!ActorGoalLease(actor,&c->lease)||cod1Actors[c->lease.actorIndex].turretMount.mounted)return 0;
    c->actorBefore=cod1Actors[c->lease.actorIndex];c->entityBefore=g_entities[actor->slot];
    c->composition=c->actorBefore.modelComposition;
    memcpy(c->origin,c->entityBefore.r.currentOrigin,12);memcpy(c->angles,c->entityBefore.r.currentAngles,12);
    cod1UnmountedTagBusy=c->actor.epoch;
    return 1;
}
static void ActorUnmountedTagEnd(const C1UActorTagCall *c){
    if(cod1UnmountedTagBusy==c->actor.epoch)cod1UnmountedTagBusy=0;
}
int G_Cod1ActorUnmountedTagMatrix(const GscEntityRef*actor,const char*name,int now,float out[16],int(*current)(void*),void*context){C1UActorTagCall c;C1UActorTagResource*r;c1aw14Pose_t pose;float matrix[16];int bone,ok=0;
 if(!actor||!name||!out||!current||cod1UnmountedTagBusy||now!=level.time||!C1DT_String(name)||!name[0]||!ActorGoalBuffers(actor,sizeof(*actor),out,64,NULL,0)||!ActorGoalBuffers(name,strlen(name)+1,out,64,NULL,0)||ActorUnmountedTagPrivate(out,64))return 0;{cod1ActorLease_t faceLease;if(ActorGoalLease(actor,&faceLease)&&ActorFaceClockSelected(faceLease.actorIndex))return G_Cod1ActorFaceTagMatrix(actor,name,now,out,current,context);}if(!ActorUnmountedTagBegin(&c,actor,name,now,current,context))return 0;if(!G_Cod1ActorUnmountedSample(actor,now,c.weights,c.phases,ActorUnmountedTagUninterrupted,NULL)||!ActorUnmountedTagFence(&c))goto done;
 r=ActorUnmountedTagResource(&c);
 if(!r||!ActorUnmountedTagFence(&c)||(bone=C1AT14_Find(r->full->assembly,c.copiedName))<0)goto done;
 if(cod1NativeDObjEnabled){
  int detached=!!cod1GenericActors[c.lease.actorIndex].detachedMG;
  if(!ActorGroupQueryBones(&c.lease,c.actorBefore.dobj.summary.topologySerial,r->full,&r->binding[detached],
      detached?C1BONE_DISMOUNT:C1BONE_UNMOUNTED,&cod1GenericLookBank,c.weights,c.phases,NULL,0,
      (unsigned)bone,c.origin,c.angles,matrix))goto done;
 }else if(!ActorUnmountedPose(&c,r->full,&pose)||!C1AW584_TagMatrix(&pose,c.origin,c.angles,(unsigned)bone,matrix))goto done;
 if(!ActorUnmountedTagFence(&c)||!ActorGoalBuffers(actor,sizeof(*actor),out,64,NULL,0)||!ActorGoalBuffers(name,strlen(c.copiedName)+1,out,64,NULL,0)||ActorUnmountedTagPrivate(out,64))goto done;memcpy(out,matrix,64);ok=1;
 done:ActorUnmountedTagEnd(&c);return ok;
}
int G_Cod1ActorUnmountedTagWorld(const GscEntityRef*actor,const char*name,int now,float origin[3],float angles[3],int(*current)(void*),void*context){float matrix[16],a[3];size_t n;if(!actor||!name||!origin||!angles||!C1DT_String(name))return 0;n=strlen(name)+1;if(!ActorGoalBuffers(actor,sizeof(*actor),origin,12,NULL,0)||!ActorGoalBuffers(actor,sizeof(*actor),angles,12,NULL,0)||!ActorGoalBuffers(name,n,origin,12,NULL,0)||!ActorGoalBuffers(name,n,angles,12,NULL,0)||ActorOverlap(origin,12,angles,12)||ActorUnmountedTagPrivate(origin,12)||ActorUnmountedTagPrivate(angles,12))return 0;if(!G_Cod1ActorUnmountedTagMatrix(actor,name,now,matrix,current,context)||!C1AT14_MatrixAngles(matrix,a))return 0;memcpy(origin,matrix+12,12);memcpy(angles,a,12);return 1;}
