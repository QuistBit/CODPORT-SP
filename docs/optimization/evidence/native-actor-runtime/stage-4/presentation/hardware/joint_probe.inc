/* Measurements confined to the private diagnostic CGAME. */
#include <stdio.h>
typedef struct { int source; const char *clip; float phase,weight; } djLeaf_t;
static djLeaf_t djChoice[MAX_GENTITIES];
static int djActive=-1;
static int djSlot(int slot){return slot==199||slot==141||(slot>=220&&slot<=225);}
static int djPreferred(const char *s){return !strncmp(s,"ladder_climb",12)||!strcmp(s,"unarmed_run_officer");}
static void djLeaf(int source,const char *name,float phase,float weight){
    djLeaf_t *v;
    if(djActive<0||!(weight>0)||!name)return;
    v=djChoice+djActive;
    if(v->clip && (djPreferred(v->clip)>djPreferred(name)||(djPreferred(v->clip)==djPreferred(name)&&v->weight>=weight)))return;
    v->source=source;v->clip=name;v->phase=phase;v->weight=weight;
}
#pragma pack(push,1)
typedef struct {
  LONGLONG qpc;DWORD tid;int actor,generation,tick,renderTime,wire,handle,bones,source,aTime,bTime;
  float fraction,phase,weight,origin[3],angles[3],joints[9];
  char clip[64];
} djRow_t;
#pragma pack(pop)
static void djAccept(cgfa4Resource_t *r,const cod1TurretActorRenderState_t *p,int wire){
    static FILE *fp;static int opened;
    static const char *jointNames[]={"bip01 l foot","bip01 r foot","bip01 head"};
    djRow_t row={0};LARGE_INTEGER now;unsigned j;djLeaf_t *v;
    if(!djSlot(p->ownerNum))return;
    if(p->ownerNum==199){if(p->origin[1]>-4720||p->origin[1]<-5120)return;}
    else if(p->origin[1]>-5400||p->origin[1]<-5735)return;
    QueryPerformanceCounter(&now);row.qpc=now.QuadPart;row.tid=GetCurrentThreadId();
    if(!opened){char path[MAX_PATH];opened=1;if(GetEnvironmentVariableA("CODPORT_JOINT_TRACE",path,sizeof(path)))fp=fopen(path,"wb");}
    if(!fp)return;
    v=djChoice+p->ownerNum;
    row.actor=p->ownerNum;row.generation=p->generation;row.tick=p->sampleTick;row.renderTime=cg.time;row.wire=wire;row.handle=p->hModel;row.bones=p->boneCount;
    row.aTime=cg.snap?cg.snap->serverTime:0;row.bTime=cg.nextSnap?cg.nextSnap->serverTime:0;row.fraction=cg.frameInterpolation;row.source=v->source;row.phase=v->phase;row.weight=v->weight;
    if(v->clip)snprintf(row.clip,sizeof(row.clip),"%s",v->clip);
    memcpy(row.origin,p->origin,12);memcpy(row.angles,p->baseAngles,12);
    for(j=0;j<3;j++){int b=C1AT14_Find(r->resource->assembly,jointNames[j]);if(b<0||b>=p->boneCount)return;memcpy(row.joints+3*j,p->p[b],12);}
    fwrite(&row,sizeof(row),1,fp);
}

