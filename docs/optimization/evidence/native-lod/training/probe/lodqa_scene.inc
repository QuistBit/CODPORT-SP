/* Private observation of the primary Training world. No GAME/CGAME state is changed. */
#include "tr_cod1_turret_actor.h"
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
static const int qaSlots[7]={141,220,221,222,223,224,225};
typedef struct {
    unsigned magic,bytes;
    refdef_t fd;
    cod1TurretActorRenderState_t state[7];
    cod1TurretActorResourceState_t resource[7];
} qaFrozenScene_t;
typedef struct {
    long long begin, end, submit, front, skin, lighting, copy, prepare, materials;
    int count, admitted, submitted, vertices, indexes, influences, surfaces, levelParts[4];
} qaWorldRow_t;
static qaFrozenScene_t qaScene;
static qhandle_t qaHandle[7];
static qaWorldRow_t qaRows[12000],*qaRow;
static unsigned qaMask,qaN;
static int qaRead,qaSaved,qaBypass,qaInit,qaDump,qaSuppressed;
static cvar_t *qaCapture,*qaCount,*qaFlush,*qaDistance;
static const char *qaScenePath,*qaMetricsPath;
static long long QA_Now(void){ LARGE_INTEGER q;QueryPerformanceCounter(&q);return q.QuadPart; }
static void QA_Init(void){
    if(qaInit)return;
    qaInit=1;qaScenePath=getenv("CODPORT_LOD_SCENE");qaMetricsPath=getenv("CODPORT_LOD_WORLD");
    if(!qaScenePath)return;
    qaCapture=ri.Cvar_Get("r_privateLodCapture","0",0);qaCount=ri.Cvar_Get("r_privateLodCount","-1",0);
    qaDistance=ri.Cvar_Get("r_privateLodDistance","0",0);qaFlush=ri.Cvar_Get("r_privateLodFlush","0",0);
}
static void QA_WriteRows(void){
    FILE *f; LARGE_INTEGER freq;unsigned i;
    if(qaDump||!qaMetricsPath||!qaN)return;
    f=fopen(qaMetricsPath,"wb");if(!f)return;QueryPerformanceFrequency(&freq);
    fprintf(f,"frequency,begin,end,count,admitted,submitted,submit,front,skin,lighting,copy,prepare,materials,surfaces,vertices,indexes,influences,lod0,lod1,lod2,lod3\n");
    for(i=0;i<qaN;i++){qaWorldRow_t *r=qaRows+i;fprintf(f,"%lld,%lld,%lld,%d,%d,%d,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%d,%d,%d,%d,%d,%d,%d,%d\n",freq.QuadPart,r->begin,r->end,r->count,r->admitted,r->submitted,r->submit,r->front,r->skin,r->lighting,r->copy,r->prepare,r->materials,r->surfaces,r->vertices,r->indexes,r->influences,r->levelParts[0],r->levelParts[1],r->levelParts[2],r->levelParts[3]);}
    fclose(f);qaDump=1;ri.Printf(PRINT_ALL,"[LOD QA] wrote %u world frames\n",qaN);
}
static int QA_Read(void){
    FILE *f;
    if(qaRead)return qaRead>0;
    qaRead=-1;
    if(!(f=fopen(qaScenePath,"rb")))return 0;
    if(fread(&qaScene,1,sizeof(qaScene),f)==sizeof(qaScene)&&fgetc(f)==EOF&&qaScene.magic==0x31444f4cU&&qaScene.bytes==sizeof(qaScene))qaRead=1;
    fclose(f);
    if(qaRead>0){
        int i;const refdef_t *fd=&qaScene.fd;
        ri.Printf(PRINT_ALL,"[LOD QA reloaded] t=%d origin=%.9g,%.9g,%.9g forward=%.9g,%.9g,%.9g fov=%.9g,%.9g viewport=%dx%d\\n",fd->time,fd->vieworg[0],fd->vieworg[1],fd->vieworg[2],fd->viewaxis[0][0],fd->viewaxis[0][1],fd->viewaxis[0][2],fd->fov_x,fd->fov_y,fd->width,fd->height);
        for(i=0;i<7;i++)ri.Printf(PRINT_ALL,"[LOD QA actor] owner=%d tick=%d modelParts=%d bones=%d origin=%.9g,%.9g,%.9g\\n",qaScene.state[i].ownerNum,qaScene.state[i].sampleTick,qaScene.resource[i].partCount,qaScene.state[i].boneCount,qaScene.state[i].origin[0],qaScene.state[i].origin[1],qaScene.state[i].origin[2]);
    }
    return qaRead>0;
}
static int QA_Actor(const cod1TurretActorRenderState_t *s){
    int i;model_t *m;
    QA_Init();
    if(!qaCount||qaBypass||!s)return 0;
    if(qaCount->integer>=0&&qaCount->integer<=7&&QA_Read())return 1;
    if(!qaCapture->integer||qaSaved||s->hModel<1||s->hModel>=tr.numModels)return 0;
    for(i=0;i<7;i++)if(s->ownerNum==qaSlots[i]){
        m=R_GetModelByHandle(s->hModel);
        if(m&&m->type==MOD_COD1_TURRET_ACTOR&&m->cod1TurretActor){
            qaScene.state[i]=*s;qaScene.resource[i]=m->cod1TurretActor->definition;qaMask|=1u<<i;
        }
        break;
    }
    return 0;
}
static void QA_TrySave(const refdef_t *fd){
    int i,ladder=0;FILE *f;
    if(qaSaved||qaMask!=127)return;
    for(i=0;i<7;i++){
        const float *p=qaScene.state[i].origin;vec3_t d;float depth;
        VectorSubtract(p,fd->vieworg,d);d[2]+=35;
        depth=DotProduct(d,fd->viewaxis[0]);
        if(depth<=0||fabs(DotProduct(d,fd->viewaxis[1]))>depth*tan(fd->fov_x*0.00872664626)||
           fabs(DotProduct(d,fd->viewaxis[2]))>depth*tan(fd->fov_y*0.00872664626))return;
        if(p[1]<-5480&&p[1]>-5535&&p[2]>-65&&p[2]<83)ladder++;
    }
    if(!ladder)return;
    qaScene.fd=*fd;qaScene.bytes=sizeof(qaScene);qaScene.magic=0x31444f4cU;
    f=fopen(qaScenePath,"wb");if(!f)return;
    qaSaved=fwrite(&qaScene,1,sizeof(qaScene),f)==sizeof(qaScene);fclose(f);
    if(qaSaved)ri.Printf(PRINT_ALL,"[LOD QA] captured real world t=%d ladder=%d size=%u\n",fd->time,ladder,qaScene.bytes);
}
static const refdef_t *QA_Begin(const refdef_t *fd){
    int i,m,n;long long t; QA_Init();qaRow=NULL;
    if(!qaCount||fd->rdflags&(RDF_NOWORLDMODEL|RDF_SKYBOXPORTAL))return fd;
    if(qaFlush->integer)QA_WriteRows();
    if(qaCapture->integer&&!qaSaved){QA_TrySave(fd);qaMask=0;}
    n=qaCount->integer;if(n<0||n>7||!QA_Read())return fd;
    if(qaN>=sizeof(qaRows)/sizeof(*qaRows))return fd;
    qaRow=qaRows+qaN++;memset(qaRow,0,sizeof(*qaRow));qaRow->begin=QA_Now();qaRow->count=n;
    RE_ClearScene();qaBypass=1;t=QA_Now();
    for(i=0;i<n;i++){
        cod1TurretActorRenderState_t s=qaScene.state[i];
        if(!qaHandle[i])qaHandle[i]=RE_RegisterCod1TurretActor(&qaScene.resource[i]);
        m=qaHandle[i];if(m>0&&m<tr.numModels){
            s.hModel=m;qaRow->admitted+=RE_AddCod1TurretActorToScene(&s)==1;
        }
    }
    qaRow->submit+=QA_Now()-t;qaBypass=0;return &qaScene.fd;
}
void LODQA_Add(int code,long long value){
    if(!qaRow)return;
    switch(code){case 1:qaRow->front+=value;break;case 2:qaRow->skin+=value;break;case 3:qaRow->lighting+=value;break;case 4:qaRow->copy+=value;break;case 5:qaRow->prepare+=value;break;case 6:qaRow->materials+=value;break;case 7:qaRow->submitted++;break;case 8:qaRow->surfaces+=(int)value;break;case 9:qaRow->vertices+=(int)value;break;case 10:qaRow->indexes+=(int)value;break;case 11:qaRow->influences+=(int)value;break;case 12:case 13:case 14:case 15:qaRow->levelParts[code-12]+=(int)value;break;}
}
int LODQA_Override(void){return qaRow&&qaDistance?qaDistance->integer:0;}
int LODQA_On(void){return qaRow!=NULL;}
long long LODQA_Time(void){return QA_Now();}
static void QA_End(void){if(qaRow){qaRow->end=QA_Now();qaRow=NULL;}}

