"""Exercise render_test GAME -> v29 -> CGAME -> native CPU mesh with user-supplied v14 data."""
import argparse
from contextlib import ExitStack
from pathlib import Path
import struct
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / "tools/source-revisions/campaign/src"
COMMON = r"""
#include <stdint.h>
#include <fcntl.h>
#include <io.h>
#include "q_shared.h"
#include "bg_public.h"
#include "renderer/cod1_actor_assembly14.h"
#define CHECK(x) do {if (!(x)) {fprintf(stderr,"failed at %d: %s\n",__LINE__,#x); exit(1);}} while (0)
typedef struct {uint64_t epoch;unsigned slot,generation;} GscEntityRef;
typedef struct {entityState_t s;void *client;} gentity_t;
static GscEntityRef current={0x124000008a1ull, 175, 19};
static gentity_t g_entities[MAX_GENTITIES];
static struct {int time;} level={1000};
static int G_Cod1EntitySameAllocation(const GscEntityRef *r){
    return r->epoch==current.epoch&&r->slot==current.slot&&r->generation==current.generation;
}
static int G_Cod1EntityCapture(const gentity_t *e,GscEntityRef *out){
    if(e!=g_entities+current.slot||e->s.number!=(int)current.slot)return 0;*out=current;return 1;
}
static char cfg[2048][1024],names[128][128];
static unsigned char *data[128];
static int sizes[128],files,opened,reads,shortRead,retire,writes;
static int word(void){
    int n;CHECK(fread(&n,4,1,stdin)==1&&n>0&&n<=16*1024*1024);return n;
}
int Q_stricmp(const char *a,const char *b){return _stricmp(a,b);}
int Q_stricmpn(const char *a,const char *b,int n){return _strnicmp(a,b,n);}
static void trap_GetConfigstring(int index,char *buffer,int length){
    CHECK(index>0&&index<2048&&strlen(cfg[index])<(size_t)length);strcpy(buffer,cfg[index]);
}
static void trap_SetConfigstring(int index,const char *value){
    CHECK(index>0&&index<2048&&strlen(value)<1024&&!cfg[index][0]);
    ++writes;strcpy(cfg[index],value);
}
static int trap_FS_FOpenFile(const char *path,fileHandle_t *file,fsMode_t mode){
    CHECK(mode==FS_READ&&!opened);
    for(int i=1;i<=files;++i)if(!Q_stricmp(names[i],path)){
        *file=opened=i;return sizes[i];
    }
    *file=0;return -1;
}
static int trap_FS_ReadCount(void *p,int n,fileHandle_t f){
    CHECK(f==opened&&sizes[f]==n);memcpy(p,data[f],n);++reads;
    if(retire){retire=0;++current.generation;}
    return n-shortRead;
}
static void trap_FS_FCloseFile(fileHandle_t f){CHECK(opened&&f==opened);opened=0;}
/* GAME decodes fixed root motion when creating an attachment. */
#define GAMEDLL 1
#include "g_cod1_render_actor.inc"
#undef GAMEDLL

typedef struct {entityState_t actor;} cgfa4Lease_t;
typedef struct {c1ad14Resource_t *resource;c1asc14Cache_t sourceCache;} cgfa4Resource_t;
static c1ab14Clip_t *cgSourcePoseClips[C1ASP14_RESOURCES];
static int CGFA4_Current(const cgfa4Lease_t *l){return C1SourcePoseWireValid(&l->actor,level.time);}
static void *CGFA4_Read(const cgfa4Lease_t *l,const char *path,int *size){
    fileHandle_t file=0;
    *size=trap_FS_FOpenFile(path,&file,FS_READ);
    if(!file)return NULL;
    void *p=malloc(*size);CHECK(p&&trap_FS_ReadCount(p,*size,file)==*size);
    trap_FS_FCloseFile(file);return p;
}
#define CGAP32_Start() 0
#define CGAP32_End(...) ((void)0)
#define CGAP32_Decoded(...) ((void)0)
#define CGAP32_TreeMode C1ASC14_Sample
#define CG_Printf printf
#include "cg_cod1_source_pose.inc"

static c1aa14Resource_t *mesh(const cod1TurretActorResourceState_t *d){
    c1aa14PartInput_t part[8]={0};
    c1aa14Resource_t *r=NULL;
    char lod[8][64];
    for(int i=0;i<d->partCount;++i){
        c1mrModelHeader_t h;
        part[i].modelName=d->model[i];part[i].tag=d->tag[i];
        part[i].model=GRT_Read("xmodel",d->model[i],&part[i].modelBytes);
        CHECK(part[i].model&&C1MR_DecodeModel(part[i].model,part[i].modelBytes,&h));
        strcpy(lod[i],h.lodName[0]);part[i].partsName=lod[i];
        part[i].parts=GRT_Read("xmodelparts",lod[i],&part[i].partsBytes);
        part[i].mesh=GRT_Read("xmodelsurfs",lod[i],&part[i].meshBytes);
        CHECK(part[i].parts&&part[i].mesh);
    }
    CHECK(C1AA14_Create(part,d->partCount,&r));
    for(int i=0;i<d->partCount;++i){
        free((void*)part[i].model);free((void*)part[i].parts);free((void*)part[i].mesh);
    }
    return r;
}

static cnsArena_t arena;
static const char foley[]="character_foley|head_foley|gear_us_helmet_scrim|gear_us_foley|weapon_thompson@tag_weapon_right";
static const char elder[]="character_elder|head_elder|gear_us_helmet_net|gear_us_elder|weapon_m1carbine@tag_weapon_right";
static const char moody[]="character_moody|head_moody|gear_us_helmet|gear_us_moody";
static const char driver[]="character_german_wehrmacta|basehead2_01";
static const char *clips[]={"stand_alert_1","facial_alert01","combatrun_forward_1","germantruck_driver_drive_loop",
    "kubelwagon_moody_sitidle","death_stand_dropinplace","prone_crawl"};
/* The pose host and the game rig code must address the same live slot. */
#define ent (g_entities[current.slot])
static void place(const char *model){
    int count=(int)strcspn(model,"|");
    snprintf(cfg[CS_MODELS+2],1024,"xmodel/%.*s",count,model);
    ent.s.number=current.slot;ent.s.modelindex=2;ent.s.pos.trBase[1]=51;ent.s.apos.trBase[0]=-17;
}
static void actor(const char *model,const char *anim){
    cgfa4Resource_t client={0};
    cod1TurretActorResourceState_t def;
    c1aa14Resource_t *r;
    cv14Transform first[128]={0};
    c1aa14Frame_t *frame=NULL;
    ++current.generation;place(model);
    printf("test body=%s anim=%s ",cfg[CS_MODELS+2],*anim?anim:"bind");fflush(stdout);
    CHECK(G_RenderTestActor(&ent,model,anim,0,1));
    CHECK(C1TAW_Composition(cfg[ent.s.cod1TurretActorConfig],&def));
    CHECK((client.resource=GRT_DObj(&def))!=NULL);
    r=mesh(&def);
    for(int tick=0;tick<3;++tick){
        c1asp14Packet_t p;c1asp14Decoded_t decoded;
        cgfa4Lease_t l;cv14Transform t[128]={0};c1aw14Pose_t pose;
        c1ab14Accumulator_t a[128]={0};
        unsigned expected=*anim?(strchr(anim,'+')?2:1):0;
        int n=reads,elapsed=tick==2?INT_MAX:tick*227;
        level.time+=50;
        CHECK(G_RenderTestActor(&ent,model,anim,elapsed,0));
        CHECK(reads==n&&ent.s.cod1TurretActorGeneration==(int)current.generation&&
              ent.s.cod1TurretEpochHi==(int)(current.epoch>>32)&&ent.s.cod1TurretActorTick==level.time);
        CHECK(C1SourcePoseWireValid(&ent.s,level.time)&&C1SourcePoseWireRead(&ent.s,&p));
        CHECK(C1ASP14_Decode(&p,&decoded)&&decoded.leaves==expected);
        l.actor=ent.s;CHECK(CGFA4_SourceSample(&l,&client,a));
        for(unsigned j=0;j<p.count;++j){
            int id=c1asp14Definition[p.source[j]].leaf;if(id<0)continue;
            const c1ab14Clip_t *clip=cgSourcePoseClips[id];CHECK(clip);
            uint64_t dt=(uint64_t)elapsed*clip->fps,span=1000ull*clip->intervals;
            if(clip->flags&1u)dt%=span;else if(dt>span)dt=span;
            CHECK(p.phase[j]==(float)((double)dt/span));
        }
        CHECK(C1AD14_Build(client.resource,a,r->topology.boneCount,&pose));
        for(unsigned j=0;j<pose.bones;++j){
            double norm=0;
            for(int k=0;k<4;++k)norm+=(double)pose.q[j][k]*pose.q[j][k];
            CHECK(norm>1e-12&&norm<1e15);norm=sqrt(norm);
            for(int k=0;k<4;++k)t[j].q[k]=(float)(pose.q[j][k]/norm);
            memcpy(t[j].p,pose.matrix[j]+12,12);
        }
        if(!tick)memcpy(first,t,sizeof(first));
        if(tick==1)CHECK((memcmp(first,t,sizeof(first))!=0)==(expected>0));
        CNS_Reset(&arena);
        frame=C1AA14_CaptureFull(r,t,pose.bones,&arena);
        CHECK(frame&&frame->partCount==def.partCount&&frame->surfaceCount>=frame->partCount);
        for(unsigned j=0;j<frame->partCount;++j)CHECK(!strcmp(frame->modelName[j],def.model[j]));
    }
    printf("parts=%u bones=%u surfaces=%u\n",frame->partCount,frame->boneCount,frame->surfaceCount);
    C1AA14_Free(r);C1AD14_Free(client.resource);
}
static void rejection(void){
    place(foley);CHECK(G_RenderTestActor(&ent,foley,clips[0],0,1));
    entityState_t saved=ent.s;int slot=saved.cod1TurretActorConfig,n=writes;
    CHECK(!G_RenderTestActor(&ent,foley,"missing_clip",10,1));
    CHECK(!G_RenderTestActor(&ent,foley,"stand_alert_1+",10,1));
    CHECK(!G_RenderTestActor(&ent,foley,"stand_alert_1+stand_alert_1",10,1));
    CHECK(!G_RenderTestActor(&ent,foley,"stand_alert_1+facial_alert01+prone_crawl",10,1));
    CHECK(!G_RenderTestActor(&ent,foley,"combatrun_forward_1",10,0));
    CHECK(!G_RenderTestActor(&ent,"character_foley|head_foley@tag_bad",clips[0],10,1));
    CHECK(!G_RenderTestActor(&ent,"character_foley|../head_foley",clips[0],10,1));
    CHECK(!G_RenderTestActor(&ent,"character_foley|unknown_head",clips[0],10,1));
    CHECK(!G_RenderTestActor(&ent,"character_foley",clips[0],10,0));
    CHECK(!G_RenderTestActor(&ent,moody,clips[0],10,1));
    CHECK(!G_RenderTestActor(&ent,foley,clips[0],-1,0));
    shortRead=1;CHECK(!G_RenderTestActor(&ent,foley,clips[0],10,1));shortRead=0;
    cfg[slot][0]='x';CHECK(!G_RenderTestActor(&ent,foley,clips[0],10,0));cfg[slot][0]='c';
    ++current.epoch;CHECK(!G_RenderTestActor(&ent,foley,clips[0],10,0));--current.epoch;
    retire=1;CHECK(!G_RenderTestActor(&ent,foley,clips[0],10,1));
    CHECK(!G_RenderTestActor(&ent,foley,clips[0],10,0));
    for(int i=0;i<MAX_COD1_ACTOR_CONFIGS;++i)strcpy(cfg[C1TAW_ConfigIndex(i)],"occupied");
    CHECK(!G_RenderTestActor(&ent,foley,clips[0],10,1));
    CHECK(!memcmp(&saved,&ent.s,sizeof(saved))&&!opened&&n==writes);
    CHECK(!strcmp(cfg[CS_COD1_JUMPER],"private"));
}
/* Script model XAnim, local vehicle tags and CGAME submissions. */
#undef ent
#include "g_cod1_render_rig.inc"
typedef struct {entityState_t currentState,nextState;int interpolate;
    vec3_t lerpOrigin,lerpAngles;} centity_t;
typedef struct {int serverTime;} snapshot_t;
static snapshot_t first,second;
static struct {snapshot_t *snap,*nextSnap;float frameInterpolation;} cg={&first,&second,.5f};
static struct {int cod1MapEntities;} cgs={1};
static int cg_renderTestActive=1,accepted,submitted,registered,refuse;
static const char *stageName;
static c1aa14Resource_t *asset;
static c1aa14Frame_t *geometry;
static const char *CG_ConfigString(int index){CHECK(index>0&&index<2048);return cfg[index];}
static void *CGTA_Read(const char *path,int *size){return CGFA4_Read(NULL,path,size);}
static void CG_RenderTestObserved(const centity_t *cent,const char *stage,int handle,int ok){
    stageName=stage;accepted=ok;if(ok)CHECK(handle==17);
}
static int trap_R_RegisterCod1TurretActor(const cod1TurretActorResourceState_t *d){
    CHECK(!asset&&d->partCount>=1&&d->partCount<=8&&d->tag[0][0]==0);
    if(refuse==1)return 0;
    asset=mesh(d);++registered;return 17;
}
static int trap_R_AddCod1TurretActorToScene(const cod1TurretActorRenderState_t *s){
    CHECK(s->ownerNum==(int)current.slot&&s->hModel==17&&s->generation==current.generation);
    CHECK(s->epochHi==(uint32_t)(current.epoch>>32)&&s->epochLo==(uint32_t)current.epoch);
    CHECK(s->sampleTick==first.serverTime&&s->boneCount==asset->topology.boneCount);
    cv14Transform t[128];
    for(int i=0;i<s->boneCount;++i){
        memcpy(t[i].q,s->q[i],16);memcpy(t[i].p,s->p[i],12);
        CHECK(C1AA14_TransformValid(t+i));
    }
    CNS_Reset(&arena);
    geometry=C1AA14_CaptureFull(asset,t,s->boneCount,&arena);
    CHECK(geometry&&geometry->surfaceCount);++submitted;
    return refuse==2?0:1;
}
/* Instantiate the ordinary client layout separately in this shared TU.
 * Only snapshot fields and configstrings cross the GAME/CGAME boundary. */
#undef BG_COD1_RENDER_RIG_H
#define c1rig14Resource_t client_c1rig14Resource_t
#define c1rig14Read_t client_c1rig14Read_t
#define C1RIG14_NameChar client_C1RIG14_NameChar
#define C1RIG14_Composition client_C1RIG14_Composition
#define C1RIG14_DObj client_C1RIG14_DObj
#define C1RIG14_Name client_C1RIG14_Name
#define C1RIG14_Model client_C1RIG14_Model
#define C1RIG14_Primary client_C1RIG14_Primary
#define C1RIG14_Text client_C1RIG14_Text
#define C1RIG14_Valid client_C1RIG14_Valid
#define C1RIG14_Index client_C1RIG14_Index
#define C1RIG14_Free client_C1RIG14_Free
#define C1RIG14_Load client_C1RIG14_Load
#define C1RIG14_Sample client_C1RIG14_Sample
#include "cg_cod1_render_rig.inc"
#undef c1rig14Resource_t
#undef c1rig14Read_t
#undef C1RIG14_NameChar
#undef C1RIG14_Composition
#undef C1RIG14_DObj
#undef C1RIG14_Name
#undef C1RIG14_Model
#undef C1RIG14_Primary
#undef C1RIG14_Text
#undef C1RIG14_Valid
#undef C1RIG14_Index
#undef C1RIG14_Free
#undef C1RIG14_Load
#undef C1RIG14_Sample
_Static_assert(sizeof(client_c1rig14Resource_t)<sizeof(c1rig14Resource_t),"GAME-only root state");
#define ent (g_entities[current.slot])

static void match(const char *tag){
    vec3_t pos,ang,axis[3];float original[16];unsigned i;
    CHECK(G_RenderTestRigTag(&ent,tag,pos,ang));
    for(i=0;i<geometry->boneCount;++i)if(!strcmp(geometry->boneName[i],tag))break;
    CHECK(i<geometry->boneCount);
    if(memcmp(pos,geometry->world[i].p,12)!=0)fprintf(stderr,"step=%d i=%u gam=%.9g %.9g %.9g cg=%.9g %.9g %.9g\n",ent.s.time,i,pos[0],pos[1],pos[2],geometry->world[i].p[0],geometry->world[i].p[1],geometry->world[i].p[2]);
    CHECK(memcmp(pos,geometry->world[i].p,12)==0);
    C1AW14_Axis(geometry->world[i].q,original);
    AnglesToAxis(ang,axis);
    for(int j=0;j<3;++j)for(int k=0;k<3;++k)CHECK(fabs(axis[j][k]-original[4*j+k])<.001);
    CHECK(!G_RenderTestRigTag(&ent,"tag_absent",pos,ang));
}
static void composite(const char *name,const char *anim){
    const c1rig14Resource_t *resource=grtRigClips+C1RIG14_Index(ent.s.cod1TurretActorConfig);
    const char *description=cfg[ent.s.cod1TurretActorConfig];
    const c1dtTopology_t *top=&asset->topology;
    CHECK(!strcmp(name,C1RIG14_Model(resource))&&!strcmp(anim,resource->anim));
    if(!strchr(name,'|')){
        CHECK(!resource->dobj&&!resource->composition&&top->modelCount==1&&!strncmp(description,"c1rig1|",7));
        return;
    }
    CHECK(resource->dobj&&resource->composition&&top->modelCount==2&&!strncmp(description,"c1rig2|",7));
    CHECK(resource->dobj->assembly->topology.boneCount==geometry->boneCount);
    CHECK(geometry->partCount==2&&geometry->boneCount==top->boneCount);
    CHECK(geometry->partCount==asset->partCount);
    for(unsigned i=0;i<asset->partCount;++i)CHECK(!strcmp(geometry->modelName[i],asset->part[i].source.modelName));
    for(unsigned i=0;i<top->boneCount;++i){
        const c1dtBone_t *b=top->bones+i;
        if(b->duplicateBone>=0){
            CHECK(b->duplicateBone<(int)i);
            CHECK(!memcmp(geometry->world+i,geometry->world+b->duplicateBone,sizeof(cv14Transform)));
        }
    }
    if(!strncmp(name,"viewmodel_hands_sten|",21)){
        int anchor=C1DT_FindBone(top,"tag_weapon");
        CHECK(top->boneCount==50&&resource->clip->bones==48&&resource->unmapped==1);
        CHECK(anchor>=0&&top->models[1].anchorBone==anchor&&top->models[1].firstBone==45);
        for(unsigned i=0;i<resource->clip->bones;++i){
            CHECK((resource->map[i]==127)==(!strcmp(resource->clip->bone[i].name,"tag_brass")));
        }
        match("tag_weapon");match("tag_flash");match("sten_clip");
    }else if(!strncmp(name,"viewmodel_",10)){
        int anchor=C1DT_FindBone(top,"tag_weapon");
        CHECK(top->boneCount==62&&resource->clip->bones==49&&anchor>=0);
        const c1dtModel_t *bar=top->models+1;
        CHECK(anchor<(int)bar->firstBone&&bar->firstBone==55);
        if(strchr(name,'@')){
            CHECK(bar->anchorBone==anchor&&top->duplicateCount==0);
            CHECK(top->bones[bar->firstBone].parentBone==anchor);
        }else{
            CHECK(bar->anchorBone<0&&top->duplicateCount==1);
            CHECK(top->bones[bar->firstBone].duplicateBone==anchor);
        }
        unsigned attachments=0;
        for(unsigned i=0;i<resource->clip->bones;++i){
            attachments+=resource->map[i]>=bar->firstBone;
            if(!strcmp(resource->clip->bone[i].name,"tag_weapon"))CHECK(resource->map[i]==anchor);
        }
        CHECK(attachments==6);
        match("tag_weapon");match("tag_flash");match("bar_clip");
    }else{
        CHECK(top->boneCount==97&&top->duplicateCount==3&&top->models[1].anchorBone<0);
        match("tag_eye");match("bip01 head");match("bip01 neck");match("bip01 spine2");match("jaw");
    }
}
static void rig(const char *name,const char *anim,const char *tag,int dt){
    centity_t cent={0};
    cv14Transform start[128]={0};
    int n=registered;
    memset(&ent,0,sizeof(ent));
    ++current.generation;place(name);level.time+=100;first.serverTime=level.time;
    printf("test rig=%s anim=%s ",name,anim);fflush(stdout);
    CHECK(G_RenderTestRig(&ent,name,anim,0,1));
    const c1rig14Resource_t *resource=grtRigClips+C1RIG14_Index(ent.s.cod1TurretActorConfig);
    const char *route=resource->unmapped?"rig_partial":"rig";
    cent.currentState=ent.s;
    refuse=1;CHECK(CG_RenderTestRig(&cent)&&!accepted&&!strcmp(stageName,"rig_register"));refuse=0;
    CHECK(CG_RenderTestRig(&cent)&&accepted&&!strcmp(stageName,route));
    CHECK(registered==n+1);match(tag);composite(name,anim);
    memcpy(start,geometry->world,geometry->boneCount*sizeof(*start));
    int count=reads;
    level.time+=dt;first.serverTime=level.time;
    CHECK(G_RenderTestRig(&ent,name,anim,dt,0));
    cent.currentState=ent.s;
    CHECK(CG_RenderTestRig(&cent)&&accepted);match(tag);
    CHECK(registered==n+1&&count==reads);composite(name,anim);
    /* Authored holds can cover most of a one-shot clip. Search its original
       frame times before treating a stationary sample as a missing pose. */
    if(dt&&!memcmp(start,geometry->world,geometry->boneCount*sizeof(*start))){
        const c1ab14Clip_t *clip=grtRigClips[C1RIG14_Index(ent.s.cod1TurretActorConfig)].clip;
        for(unsigned j=1;j<=clip->intervals;++j){
            dt=(int)(j*1000u/clip->fps);level.time+=33;first.serverTime=level.time;
            CHECK(G_RenderTestRig(&ent,name,anim,dt,0));
            cent.currentState=ent.s;CHECK(CG_RenderTestRig(&cent)&&accepted);match(tag);
            if(memcmp(start,geometry->world,geometry->boneCount*sizeof(*start)))break;
        }
    }
    CHECK((memcmp(start,geometry->world,geometry->boneCount*sizeof(*start))!=0)==(dt!=0));
    cent.nextState=cent.currentState;
    cent.nextState.time+=40;cent.nextState.time2+=40;cent.interpolate=1;
    second.serverTime=first.serverTime+40;
    CHECK(CGR_Elapsed(&cent,&cent.currentState)==dt+20);
    cent.nextState.effect2Time++;CHECK(CGR_Elapsed(&cent,&cent.currentState)==dt);
    CHECK(CG_RenderTestRig(&cent)&&accepted);match(tag);
    refuse=2;CHECK(CG_RenderTestRig(&cent)&&!accepted&&!strcmp(stageName,route));refuse=0;
    int config=ent.s.cod1TurretActorConfig,hits=submitted;
    char version=cfg[config][5];
    cfg[config][5]=version=='1'?'2':'1';
    CHECK(CG_RenderTestRig(&cent)&&!accepted&&!strcmp(stageName,"rig_config"));
    cfg[config][5]=version;
    if(strchr(name,'|')){
        char prior[1024];strcpy(prior,cfg[config]);
        char *sep=strchr(cfg[config]+7,'|');CHECK(sep);sep[1]='x';
        CHECK(CG_RenderTestRig(&cent)&&!accepted&&!strcmp(stageName,"rig_config"));
        CHECK(!G_RenderTestRig(&ent,name,anim,dt,0));
        strcpy(cfg[config],prior);
        strcpy(prior,cfg[CS_MODELS+2]);strcpy(cfg[CS_MODELS+2],"xmodel/c47");
        CHECK(CG_RenderTestRig(&cent)&&!accepted&&!strcmp(stageName,"rig_config"));
        CHECK(!G_RenderTestRig(&ent,name,anim,dt,0));
        strcpy(cfg[CS_MODELS+2],prior);
    }
    cfg[config][0]='x';
    CHECK(CG_RenderTestRig(&cent)&&!accepted&&!strcmp(stageName,"rig_config"));
    CHECK(!G_RenderTestRig(&ent,name,anim,dt,0));cfg[config][0]='c';
    cent.currentState.effect2Time=0;
    CHECK(CG_RenderTestRig(&cent)&&!accepted&&!strcmp(stageName,"rig_wire"));
    cent.currentState.effect1Time=0;CHECK(!CG_RenderTestRig(&cent)&&hits==submitted);
    ++current.generation;
    CHECK(!G_RenderTestRig(&ent,name,anim,dt,0));
    vec3_t pos,angles;CHECK(!G_RenderTestRigTag(&ent,tag,pos,angles));
    CHECK(G_RenderTestRig(&ent,name,anim,dt,1));
    cent.currentState=ent.s;cent.interpolate=0;CHECK(CG_RenderTestRig(&cent)&&accepted&&registered==n+1);match(tag);
    CHECK(count==reads&&!opened);
    printf("tag=%s bones=%u surfaces=%u dt=%d\n",tag,geometry->boneCount,geometry->surfaceCount,dt);
    CG_RenderTestRigsReset();C1AA14_Free(asset);asset=NULL;
}
static void vehicleTag(void){
    memset(&ent,0,sizeof(ent));place("vehicle_german_truck");
    ent.s.eType=ET_GENERAL;ent.s.density=COD1_VEHICLE_NET_MARKER;
    ent.s.effect1Time=(int)(current.epoch>>32);
    ent.s.effect2Time=current.generation;ent.s.effect3Time=(int)current.epoch;
    ent.s.angles2[0]=ent.s.angles2[1]=ent.s.angles2[2]=1;
    vec3_t pos,angles,moved;
    CHECK(G_RenderTestRigTag(&ent,"tag_driver",pos,angles));
    ent.s.origin2[0]=13;
    CHECK(G_RenderTestRigTag(&ent,"tag_driver",moved,angles)&&memcmp(pos,moved,12));
    ent.s.effect2Time++;CHECK(!G_RenderTestRigTag(&ent,"tag_driver",pos,angles));
    ent.s.effect2Time--;
    int n=writes;
    CHECK(!G_RenderTestRig(&ent,"vehicle_german_truck","",0,1));
    CHECK(!G_RenderTestRig(&ent,"vehicle_german_truck","../parachute_idlea",0,1));
    CHECK(!G_RenderTestRig(&ent,"vehicle_german_truck","parachute_idlea",0,1));
    CHECK(!G_RenderTestRig(&ent,"vehicle_german_truck","invalid",0,1));
    CHECK(!G_RenderTestRig(&ent,"c47","c47_idlea",0,1));
    CHECK(n==writes&&!opened);
}
static void rejectComposite(void){
    const char *h="viewmodel_hands_new|viewmodel_bar@tag_weapon";
    ++current.generation;place(h);
    entityState_t before=ent.s;
    int n=writes;
    CHECK(!G_RenderTestRig(&ent,h,"",20,1));
    CHECK(!G_RenderTestRig(&ent,h,"parachute_idlea",20,1));
    CHECK(!G_RenderTestRig(&ent,"viewmodel_hands_new","viewmodel_bar_reload",20,1));
    CHECK(!G_RenderTestRig(&ent,"viewmodel_hands_new|viewmodel_bar@tag_missing","viewmodel_bar_reload",20,1));
    CHECK(!G_RenderTestRig(&ent,"viewmodel_hands_new||viewmodel_bar","viewmodel_bar_reload",20,1));
    CHECK(!G_RenderTestRig(&ent,"viewmodel_hands_new|viewmodel_bar@","viewmodel_bar_reload",20,1));
    CHECK(!G_RenderTestRig(&ent,"viewmodel_hands_new|../viewmodel_bar","viewmodel_bar_reload",20,1));
    CHECK(!G_RenderTestRig(&ent,"viewmodel_hands_new|head_foley","viewmodel_bar_reload",20,1));
    CHECK(!G_RenderTestRig(&ent,"viewmodel_hands_new|viewmodel_bar@tag_weapon","missing",20,1));
    CHECK(!G_RenderTestRig(&ent,"viewmodel_hands_new|character_foley@tag_weapon","stand_alert_1",20,1));
    CHECK(!memcmp(&before,&ent.s,sizeof(before))&&n==writes&&!opened);
}
static void rigs(void){
    rig("parachute_animrig","parachute_idlea","tag_player",227);
    rig("parachute_animrig","parachute_jumpa","tag_player",527);
    rig("parachute_animrig","parachute_hita","tag_player",227);
    rig("c47","c47_idlea","tag_door_left",227);
    rig("c47","c47_spin","tag_prop_right",497);
    rig("vehicle_german_truck","germantruck_truck_closedoor","tag_driver",2467);
    rig("vehicle_tank_t34","t34_fire","tag_barrel",33);
    rig("vehicle_plane_stuka","stuka_takeoff","tag_engine_left",371);
    rig("vehicle_german_kubelwagen","kubelwagon_car_startcar","tag_body",1213);
    rig("character_foley|head_foley","stand_alert_1","tag_eye",227);
    rig("character_foley|head_foley","facial_alert01","jaw",227);
    rig("character_elder|head_elder","airborne_idleA","tag_eye",227);
    rig("viewmodel_hands_new|viewmodel_bar@tag_weapon","viewmodel_bar_idle","tag_flash",0);
    rig("viewmodel_hands_new|viewmodel_bar@tag_weapon","viewmodel_bar_reload","bar_clip",1027);
    rig("viewmodel_hands_new|viewmodel_bar@tag_weapon","viewmodel_bar_fire","tag_flash",127);
    rig("viewmodel_hands_new|viewmodel_bar","viewmodel_bar_reload","bar_clip",1027);
    rig("viewmodel_hands_sten|viewmodel_sten@tag_weapon","viewmodel_sten_reload","sten_clip",927);
    rejectComposite();
    vehicleTag();
    G_RenderTestRigsReset();
}

"""

CHECK = COMMON + r"""
int main(void){
    _setmode(_fileno(stdin),_O_BINARY);
    files=word();CHECK(files<128);
    for(int i=1;i<=files;++i){
        int n=word();CHECK(n<128&&fread(names[i],1,n,stdin)==n);
        sizes[i]=word();data[i]=malloc(sizes[i]);CHECK(data[i]&&fread(data[i],1,sizes[i],stdin)==sizes[i]);
    }
    arena.capacity=16u*1024*1024;arena.data=malloc(arena.capacity);CHECK(arena.data);
    strcpy(cfg[CS_COD1_JUMPER],"private");
    for(int i=0;i<16;++i)strcpy(cfg[C1TAW_ConfigIndex(i)],"occupied");
    actor(foley,"");actor(foley,clips[0]);actor(foley,"stand_alert_1+facial_alert01");
    actor(elder,clips[2]);actor(driver,clips[3]);actor(moody,clips[4]);
    actor(foley,clips[5]);actor(elder,clips[6]);
    actor(elder,"airborne_idleA");actor(elder,"airborne_jumpA");
    actor(elder,"airborne_hitA");actor(elder,"airborne_landing_roll");
    CHECK(writes==4);rigs();rejection();CHECK(writes==21);
    for(int i=1;i<=files;++i)free(data[i]);
    for(unsigned i=0;i<C1ASP14_RESOURCES;++i)C1AB14_Free(cgSourcePoseClips[i]);
    free(arena.data);
    puts("render_actor_pose OK CPU frame capture only, no GL visibility claim");
    return 0;
}
"""


def packed(data):
    return struct.pack("<I", len(data)) + data


def inputs(main):
    models = """
        character_foley head_foley gear_us_helmet_scrim gear_us_foley weapon_thompson
        character_elder head_elder gear_us_helmet_net gear_us_elder weapon_m1carbine
        character_moody head_moody gear_us_helmet gear_us_moody
        character_german_wehrmacta basehead2_01
        viewmodel_hands_new viewmodel_bar viewmodel_hands_sten viewmodel_sten
    parachute_animrig c47 vehicle_german_truck vehicle_tank_t34 vehicle_plane_stuka vehicle_german_kubelwagen
    """.split()
    anims = """stand_alert_1 facial_alert01 combatrun_forward_1 germantruck_driver_drive_loop
               kubelwagon_moody_sitidle death_stand_dropinplace prone_crawl
               airborne_idlea airborne_jumpa airborne_hita airborne_landing_roll
               viewmodel_bar_idle viewmodel_bar_reload viewmodel_bar_fire viewmodel_sten_reload
               parachute_idlea parachute_jumpa parachute_hita c47_idlea c47_spin germantruck_truck_closedoor
               t34_fire stuka_takeoff kubelwagon_car_startcar""".split()
    with ExitStack() as stack:
        index = {}
        for path in sorted(main.glob("*.pk3"), key=lambda p: p.name.lower()):
            archive = stack.enter_context(zipfile.ZipFile(path))
            for key in archive.namelist():
                index[key.lower().replace("\\", "/")] = (archive, key)

        files = {}

        def add(key):
            archive, name = index[key.lower()]
            files[key] = archive.read(name)
            return files[key]

        for name in models:
            model = add("xmodel/" + name)
            assert struct.unpack_from("<H", model)[0] == 14
            lod = model[30:model.index(0, 30)].decode("ascii")
            add("xmodelparts/" + lod)
            add("xmodelsurfs/" + lod)
        for name in anims:
            add("xanim/" + name)
        return struct.pack("<I", len(files)) + b"".join(
            packed(name.encode("ascii")) + packed(data) for name, data in files.items())


def run_pose(check, data, asan):
    flags = ["/Od", "/fsanitize=address", "/Zi"] if asan else ["/O2"]
    paths = [PROFILE / "game", PROFILE / "cgame", ROOT / "src/game",
             ROOT / "src/cgame", ROOT / "src"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "pose.c").write_text(check, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, "/DWIN32",
                        "/D_WINDOWS", "/D_CRT_SECURE_NO_WARNINGS", *["/I" + str(p) for p in paths],
                        "/Gy", "pose.c", str(ROOT / "src/game/q_math.c"),
                        "/link", "/incremental:no", "/opt:ref"], check=True, cwd=path)
        subprocess.run([path / "pose.exe"], input=data, check=True, cwd=path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main", type=Path, required=True)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    run_pose(CHECK, inputs(args.main), args.asan)


if __name__ == "__main__":
    main()
