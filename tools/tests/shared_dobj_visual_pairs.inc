/* Linked into an isolated CGAME cg_ents.c. Binary samples and game resources
 * are read from the supplied local files. The original archive omitted full
 * model compositions; the same explicit attachments are used on both paths. */
#include "../game/bg_cod1_voice_stream.h"
#include <stdarg.h>
#include <stdio.h>
#define CHECK(x) do{if(!(x)){fprintf(stderr,"failed line %d: %s\n",__LINE__,#x);exit(2);}}while(0)
typedef struct {int h[9];float origin[3],angles[3],payload[190];} visualWire_t;
typedef struct {int h[8];float data[38];} visualFrame_t;
static FILE *visualFiles[16];
static c1spModels_t visualModels;
static cod1TurretActorRenderState_t visualSubmitted;
static unsigned visualSubmissions;
static const cod1TurretActorRenderState_t *directExpected;
static cod1TurretActorRenderState_t directPayload[2];
static unsigned directCalls,directAccepted,directAcceptedFlag[2],directSource[2],directRejectOnce;
static unsigned directCaseCount,directAttemptsTotal,directAcceptedTotal;
static unsigned visualVoicePlays,visualVoiceCommands,visualVoiceAcks;
static const char *const visualVoiceArgv[]={
    "c1v","1","0000000000000002","0000000000000006","sound/voiceovers/us/training/Training_Foley_01.wav",
    "000000c7","00000003","4586c800","c59c6800","c2afbf57","3f2e147b","3f800000","42a00000","459c4000",
    "0000000000000001","000000e4","SUBTITLE_TRAINING_FOLEY_START1","00000000","00000000"};
void dllEntry(int(QDECL *callback)(int,...));
#include "shared_dobj_prerender_visual.inc"

static int QDECL VisualSystem(int op,...){
    va_list args;int result=0;
    va_start(args,op);
    if(op==CG_GETSERVERCOMMAND){
        CHECK(va_arg(args,int)==177);++visualVoiceCommands;result=1;
    }else if(op==CG_ARGC){result=sizeof(visualVoiceArgv)/sizeof(*visualVoiceArgv);}
    else if(op==CG_ARGV){
        int index=va_arg(args,int);char *out=va_arg(args,char*);int cap=va_arg(args,int);
        CHECK(index>=0&&(unsigned)index<sizeof(visualVoiceArgv)/sizeof(*visualVoiceArgv));snprintf(out,cap,"%s",visualVoiceArgv[index]);
    }else if(op==CG_CVAR_VARIABLESTRINGBUFFER){
        const char *key=va_arg(args,const char*);char *out=va_arg(args,char*);int cap=va_arg(args,int);
        snprintf(out,cap,"%s",!strcmp(key,"ui_cod1Language")?"english":"");
    }else if(op==CG_COD1_VOICE_STREAM){
        const int *request=va_arg(args,const int*);
        if(*request==C1V_STREAM_PLAY){++visualVoicePlays;result=5500;}else result=0;
    }else if(op==CG_SENDCLIENTCOMMAND){
        const char *command=va_arg(args,const char*);CHECK(!strncmp(command,"c1d ",4));++visualVoiceAcks;
    }else if(op==CG_FS_FOPENFILE){
        const char *name=va_arg(args,const char*);fileHandle_t *handle=va_arg(args,fileHandle_t*);
        int mode=va_arg(args,int),i;FILE *file;
        CHECK(mode==FS_READ&&!strstr(name,"..")&&!strchr(name,':'));
        file=fopen(name,"rb");
        if(!file){
            int ack;
            printf("asset %s\n",name);fflush(stdout);ack=getchar();CHECK(ack=='\n');
            file=fopen(name,"rb");
        }
        for(i=1;i<16&&visualFiles[i];i++);
        CHECK(i<16);*handle=file?i:0;result=-1;
        if(file){visualFiles[i]=file;fseek(file,0,SEEK_END);result=ftell(file);rewind(file);}
    }else if(op==CG_FS_READ){
        void *dst=va_arg(args,void*);int len=va_arg(args,int),h=va_arg(args,int);
        CHECK(h>0&&h<16&&visualFiles[h]);result=(int)fread(dst,1,len,visualFiles[h]);
        CHECK(result==len);
    }else if(op==CG_FS_FCLOSEFILE){
        int h=va_arg(args,int);CHECK(h>0&&h<16&&visualFiles[h]);fclose(visualFiles[h]);visualFiles[h]=NULL;
    }
    else if(op==CG_C1SP_CURRENT){
        unsigned slot=va_arg(args,unsigned);c1spRead_t *q=va_arg(args,c1spRead_t*);
        c1spObject_t *o=va_arg(args,c1spObject_t*);result=VisualCurrent(slot,q,o);
    }else if(op==CG_C1SP_READ){
        const c1spRead_t *q=va_arg(args,const c1spRead_t*);c1spObject_t *o=va_arg(args,c1spObject_t*);
        c1spRow_t *rows=va_arg(args,c1spRow_t*);unsigned cap=va_arg(args,unsigned);result=VisualRead(q,o,rows,cap);
    }
    else if(op==CG_C1SP_MODEL){
        (void)va_arg(args,const c1spRead_t*);*va_arg(args,c1spModels_t*)=visualModels;result=1;
    }else if(op==CG_COD1_TURRET_ACTOR_REGISTER)result=1;
    else if(op==CG_COD1_TURRET_ACTOR_ADD){
        const cod1TurretActorRenderState_t *state=va_arg(args,const cod1TurretActorRenderState_t*);
        result=1;
        if(directExpected){
            unsigned n=directCalls++;CHECK(n<2);directPayload[n]=*state;
            directSource[n]=(state==directExpected);
            if(directRejectOnce){CHECK(n==0&&directSource[n]);directRejectOnce=0;result=0;}
            directAcceptedFlag[n]=result;directAccepted+=(unsigned)result;
        }
        if(result){visualSubmitted=*state;++visualSubmissions;}
    }
    else if(op==CG_PRINT||op==CG_ERROR){fprintf(stderr,"%s",va_arg(args,const char*));CHECK(op!=CG_ERROR);}
    else {fprintf(stderr,"unexpected syscall %d\n",op);exit(2);}
    va_end(args);return result;
}
static void VisualWire(const visualWire_t *capture,entityState_t *s){
    memset(s,0,sizeof(*s));s->number=capture->h[0];s->cod1TurretActorGeneration=capture->h[1];
    s->cod1TurretActorTick=capture->h[2];s->cod1TurretActorVersion=capture->h[3];s->frame=capture->h[4];
    s->cod1TurretActorFlags=capture->h[5];s->effect1Time=capture->h[6];s->effect2Time=capture->h[7];s->effect3Time=capture->h[8];
    s->eType=ET_GENERAL;s->pos.trType=s->apos.trType=TR_STATIONARY;s->cod1TurretActorGun=-1;
    s->cod1TurretEpochLo=1;s->cod1TurretActorConfig=CS_COD1_TURRET_ACTORS;
    memcpy(s->pos.trBase,capture->origin,12);memcpy(s->apos.trBase,capture->angles,12);
    memcpy(s->cod1TurretActorGenericCurrent,capture->payload,98*4);
    memcpy(s->cod1TurretActorPhases,capture->payload+98,42*4);
    memcpy(s->cod1TurretActorCurrent,capture->payload+140,50*4);
}
static unsigned VisualRows(const entityState_t *s,c1spRow_t *rows,c1spObject_t *o){
    unsigned n,i;
    if(s->cod1TurretActorVersion==29){
        c1asp14Packet_t p;CHECK(C1SourcePoseWireRead(s,&p));
        memcpy(o->controller,p.controller,sizeof(p.controller));n=p.count;
        for(i=0;i<n;i++){
            unsigned j=i,ord=p.source[i];
            rows[i].ordinal=(uint16_t)ord;
            rows[i].firstChild=rows[i].parent=rows[i].nextSibling=C1SP_NONE;
            if(i){
                while(j && p.source[j-1]!=c1asp14Definition[ord].parent)--j;
                CHECK(j);rows[i].parent=(uint16_t)(j-1);rows[i].nextSibling=rows[j-1].firstChild;rows[j-1].firstChild=(uint16_t)i;
            }
            rows[i].server.currentWeight=p.weight[i];rows[i].server.phase=p.phase[i];
        }
    }else{
        n=s->cod1TurretActorVersion==COD1_FACE_UNMOUNTED_ACTOR_WIRE_VERSION?56:C1ASB14_NODES;
        for(i=0;i<n;i++){
            const c1afu14Definition_t *d=C1ASB14_Definition(i);
            unsigned slot;float weight,phase=0;
            if(i<C1ASB14_BASE_NODES){
                weight=s->cod1TurretActorGenericCurrent[i];
                if(d->phase>=0)phase=s->cod1TurretActorPhases[d->phase/21][d->phase%21];
            }else if(d->ordinal==131){
                weight=s->cod1TurretActorGenericCurrent[97];if(weight)memcpy(&phase,&s->effect2Time,4);
            }else if(i>=C1ASB14_STAND_FIRST){
                slot=C1ASB14_BASE_NODES+i-C1ASB14_STAND_FIRST;
                weight=s->cod1TurretActorGenericCurrent[slot];phase=s->cod1TurretActorGenericCurrent[slot+C1ASB14_STANDING];
            }else{
                slot=i-C1ASB14_BASE_NODES;weight=s->cod1TurretActorCurrent[0][slot];phase=s->cod1TurretActorCurrent[1][slot];
            }
            rows[i].ordinal=(uint16_t)d->ordinal;rows[i].server.currentWeight=weight;rows[i].server.phase=phase;
        }
    }
    for(i=0;i<n;i++)rows[i].client=rows[i].server;
    return n;
}
static cgfa4Resource_t *VisualEndpoint(snapshot_t *snap,const char *config,const char (*parts)[2][128],
                                       cod1TurretActorRenderState_t *wire,cod1TurretActorRenderState_t *shared){
    c1spObject_t obj={0};c1spRow_t rows[C1ASB14_NODES+C1ASP14_MAX]={0};
    entityState_t *s=snap->entities;cgfa4Lease_t lease={0};cgfa4Resource_t *resource;
    cgspEndpoint_t endpoint={0};unsigned j;
    snap->numEntities=1;snap->serverTime=s->cod1TurretActorTick;
    CHECK(strlen(config)<sizeof(lease.config));strcpy(lease.config,config);
    strcpy(cgs.gameState.stringData+1,config);cgs.gameState.stringOffsets[s->cod1TurretActorConfig]=1;
    lease.snapshot=snap;lease.actor=*s;lease.revision=cgfa4Revision;
    CHECK(CGFA4_Current(&lease));resource=CGFA4_Resource(&lease);CHECK(resource);
    visualModels.topology=endpoint.object.key.topology=2;
    visualModels.count=(unsigned)resource->definition.partCount;
    visualModels.bones=resource->resource->assembly->topology.boneCount;
    for(j=0;j<visualModels.count;j++){
        if(parts){
            strcpy(visualModels.models[j].model,parts[j][0]);
            strcpy(visualModels.models[j].tag,parts[j][1]);
        }else{
            snprintf(visualModels.models[j].model,C1SP_NAME_LIMIT,"xmodel/%s",resource->definition.model[j]);
            strcpy(visualModels.models[j].tag,resource->definition.tag[j]);
        }
    }
    CHECK(CGSP_ValidateModel(&endpoint.read,endpoint.object.key.topology,&resource->definition,resource->resource->assembly->topology.boneCount,0));
    strcpy(visualModels.models[0].model,resource->definition.model[0]);CHECK(!CGSP_ValidateModel(&endpoint.read,endpoint.object.key.topology,&resource->definition,resource->resource->assembly->topology.boneCount,0));
    strcpy(visualModels.models[0].model,"xmodel/unrelated");CHECK(!CGSP_ValidateModel(&endpoint.read,endpoint.object.key.topology,&resource->definition,resource->resource->assembly->topology.boneCount,0));
    CHECK(CGFA4_SamplePose(&lease,resource,NULL,NULL,NULL,wire));
    obj.key.slot=s->number;obj.key.generation=s->cod1TurretActorGeneration;
    obj.key.epoch=(uint32_t)s->cod1TurretEpochLo|((uint64_t)(uint32_t)s->cod1TurretEpochHi<<32);
    obj.actorTick=s->cod1TurretActorTick;obj.version=s->cod1TurretActorVersion;obj.frame=s->frame;obj.flags=s->cod1TurretActorFlags;
    obj.effect[0]=s->effect1Time;obj.effect[1]=s->effect2Time;obj.effect[2]=s->effect3Time;
    memcpy(obj.origin,s->pos.trBase,12);memcpy(obj.angles,s->apos.trBase,12);
    memcpy(obj.overlayPhase,s->cod1TurretActorPhases[1]+10,sizeof(obj.overlayPhase));
    obj.count=VisualRows(s,rows,&obj);
    CHECK(CGSP_Sample(&lease,resource,&obj,rows,0,shared));
    CHECK(!memcmp(wire,shared,sizeof(*wire)));
    for(j=0;j<obj.count;j++)memset(&rows[j].server,0,sizeof(rows[j].server));
    CHECK(CGSP_Sample(&lease,resource,&obj,rows,1,shared));
    CHECK(!memcmp(wire,shared,sizeof(*wire)));
    return resource;
}
/* The producer, retained native ENGINE replay and model table are paired by
 * actor, tick, selected leaf and every one of the 140 input floats. */
#include "shared_dobj_direct_render.inc"

static void VisualAvery(const char *wirePath,const char *tagPath,const char *goldenPath){
    FILE *wire=fopen(wirePath,"rb"),*tags=fopen(tagPath,"rb"),*golden=fopen(goldenPath,"rb");
    uint32_t h[7];
    unsigned i,j,k,nonzero=0,leafMask=0;
    double posMax=0,quatMax=0;
    CHECK(wire&&tags&&golden&&fread(h,sizeof(h),1,golden)==1);
    CHECK(h[0]==0x32334c47 && h[1]==4 && h[2]==56 && h[3]==47 && h[4]==98 && h[5]==150 && h[6]==sizeof(c1aw14Pose_t));
    for(i=0;i<150;i++){
        uint32_t wh[11],th[7];
        char config[8][1024],parts[3][2][128];
        float input[140],tagInput[140],transform[6],tagMatrix[16];
        entityState_t *s=cg.snap->entities;
        c1aw14Pose_t native;cod1TurretActorRenderState_t dense,pool;int slot;
        CHECK(fread(wh,sizeof(wh),1,wire)==1);
        CHECK(wh[0]==0x374a4657&&wh[1]==1&&wh[2]==sizeof(*s)&&wh[10]==8);
        CHECK(fread(s,sizeof(*s),1,wire)==1&&fread(config,sizeof(config),1,wire)==1);
        CHECK(C1FUAW_Valid(s,wh[3])&&s->cod1TurretActorTick==(int)wh[3]&&s->number==(int)wh[4]&&s->cod1TurretActorGeneration==(int)wh[5]);
        slot=s->cod1TurretActorConfig-CS_COD1_TURRET_ACTORS;CHECK(slot>=0&&slot<8);
        CHECK(fread(th,sizeof(th),1,tags)==1&&th[0]==0x37475446&&th[1]==3&&th[2]==wh[4]&&th[3]==wh[5]&&th[4]==wh[3]&&th[5]==wh[8]&&th[6]==wh[9]);
        CHECK(fread(parts,sizeof(parts),1,tags)==1&&fread(tagInput,sizeof(tagInput),1,tags)==1&&fread(transform,sizeof(transform),1,tags)==1&&fread(tagMatrix,sizeof(tagMatrix),1,tags)==1);
        CHECK(fread(input,sizeof(input),1,golden)==1&&fread(&native,sizeof(native),1,golden)==1);
        CHECK(!memcmp(tagInput,input,sizeof(input))&&!memcmp(input,s->cod1TurretActorGenericCurrent,98*4)&&!memcmp(input+98,s->cod1TurretActorPhases,42*4));
        CHECK(!memcmp(transform,s->pos.trBase,12)&&!memcmp(transform+3,s->apos.trBase,12));
        CHECK(native.bones==98&&wh[8]<5);
        if(s->cod1TurretActorPhases[0][wh[8]+2]>0){nonzero++;leafMask|=1u<<wh[8];}
        {
            cgfa4Resource_t *res=VisualEndpoint(cg.snap,config[slot],parts,&dense,&pool);
            CHECK(res->definition.partCount==3&&pool.boneCount==98);
        }
        for(j=0;j<native.bones;j++){
            double norm=0;
            for(k=0;k<4;k++)norm+=(double)native.q[j][k]*native.q[j][k];
            CHECK(norm>1e-15&&norm<1e15);norm=sqrt(norm);
            for(k=0;k<4;k++){
                double e=fabs((float)(native.q[j][k]/norm)-pool.q[j][k]);
                CHECK(e<=.00001);if(e>quatMax)quatMax=e;
            }
            for(k=0;k<3;k++){
                double e=fabs(native.matrix[j][12+k]-pool.p[j][k]);
                CHECK(e<=.0001);if(e>posMax)posMax=e;
            }
        }
    }
    CHECK(fgetc(wire)==EOF&&fgetc(tags)==EOF&&fgetc(golden)==EOF);
    fclose(wire);fclose(tags);fclose(golden);
    CHECK(nonzero&&leafMask==31);
    printf("avery_face_endpoints=150 identical_bone_rows=14700 activePhaseRows=%u expressionMask=%u nativePositionMax=%.9g nativeQuatMax=%.9g\n",nonzero,leafMask,posMax,quatMax);
}
#include "shared_dobj_mounted_visual.inc"
#include "shared_dobj_unmounted_visual.inc"
#include "shared_dobj_voice_visual.inc"
#include "shared_dobj_placement_visual.inc"

int main(int argc,char **argv){
    static const char *const body[]={"character_airborne_101","character_airborne","character_airborne_101slvup",
        "character_airborne_101slvup","character_airborne_101slvup","character_airborne"};
    static const char *const joint[]={"bip01 pelvis","bip01 head","bip01 spine","bip01 l foot","bip01 r foot","bip01 l calf","bip01 r calf","bip01 l thigh","bip01 r thigh"};
    FILE *archive;unsigned i,j,k,totalBones=0;float archivePos=0,archiveQuat=0;
    CHECK(argc==2||argc==5||argc==7);archive=fopen(argv[1],"rb");CHECK(archive);
    CHECK(sizeof(visualWire_t)==820&&sizeof(visualFrame_t)==184);dllEntry(VisualSystem);
    cgs.cod1MapEntities=qtrue;cg.snap=cg.activeSnapshots;cg.nextSnap=cg.activeSnapshots+1;
    for(i=0;i<6;i++){
        visualWire_t wire[2];visualFrame_t frame;cgfa4Resource_t *resource;
        cod1TurretActorRenderState_t dense[2],pool[2];
        CHECK(fread(wire,sizeof(wire),1,archive)==1&&fread(&frame,sizeof(frame),1,archive)==1);
        for(j=0;j<2;j++){
            char config[1024];
            snprintf(config,sizeof(config),"c1ta1|%s@|basehead_a_02@|gear_US_helmet_net@",body[i]);
            VisualWire(wire+j,cg.activeSnapshots[j].entities);
            resource=VisualEndpoint(cg.activeSnapshots+j,config,NULL,dense+j,pool+j);
            totalBones+=dense[j].boneCount;
        }
        VisualDirectRender(resource,dense,dense+1);
        CG_BlendActorPose(dense,dense+1,frame.data[0]);CG_BlendActorPose(pool,pool+1,frame.data[0]);
        CHECK(!memcmp(dense,pool,sizeof(*dense)));CHECK(frame.h[6]==511);
        for(j=0;j<9;j++){
            int bone=C1AT14_Find(resource->resource->assembly,joint[j]);CHECK(bone>=0);
            for(k=0;k<3;k++){
                float e=fabsf(dense->p[bone][k]-frame.data[7+3*j+k]);CHECK(C1ATL14_Finite(e));
                if(e>archivePos)archivePos=e;
            }
            if(!j)for(k=0;k<4;k++){
                float e=fabsf(dense->q[bone][k]-frame.data[34+k]);if(e>archiveQuat)archiveQuat=e;
            }
        }
        for(k=0;k<3;k++)CHECK(fabsf(pool->origin[k]-frame.data[1+k])<.001f && fabsf(AngleSubtract(pool->baseAngles[k],frame.data[4+k]))<.001f);
        printf("pair=%u version=%d frame=%d bones=%d fraction=%.8f\n",i,wire[0].h[3],wire[0].h[4],dense->boneCount,frame.data[0]);
    }
    CHECK(fgetc(archive)==EOF);fclose(archive);CHECK(archivePos==0&&archiveQuat==0);
    printf("paired_endpoints=12 compared_bones=%u identical_interpolations=6 archivePositionMax=%.8g archiveQuatMax=%.8g\n",totalBones,archivePos,archiveQuat);
    CHECK(directCaseCount==6&&directAttemptsTotal==30&&directAcceptedTotal==24);
    printf("direct_renderer_723i_pairs=6 accepted_shared=6 refused_shared=6 stale_generation=6 stale_epoch=6 accepted_legacy=18 attempts=30 accepted=24\n");
    if(argc>=5&&strcmp(argv[2],"-"))VisualAvery(argv[2],argv[3],argv[4]);
    if(argc>=6)VisualMounted(argv[5]);
    if(argc==7){VisualUnmounted(argv[6]);VisualVoicePose(argv[6]);}
    VisualPlacement();
    VisualPrerender();
    CGTA2_Reset();CGFA4_Reset();return 0;
}
