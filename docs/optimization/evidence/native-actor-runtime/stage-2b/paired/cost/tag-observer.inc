/* Include in the private x86 GAME only. Input callbacks and clocks are untouched. */
#include <stdio.h>
#include <stdlib.h>
#include "../../qcommon/cod1_actor_dobj_pose14.h"
#include "../../qcommon/cod1_actor_source_pose14.h"
typedef struct {
    uint64_t epoch;
    unsigned slot,generation;
    int tick,kind,phase,bone,sameOwner,sameTick,sameModel,sameWorld;
    char name[128];
} C1TagAuditEvent;
static C1TagAuditEvent tagAuditEvents[256];
static unsigned tagAuditUsed,tagAuditLost;
typedef struct {
    GscEntityRef entity;
    const void *resource;
    unsigned tagFamily,bones;
    int tick;
    float origin[3],angles[3];
    unsigned char pose[sizeof(c1aw14Pose_t)];
} C1TagAuditPrevious;
static C1TagAuditPrevious *tagAuditPrevious[COD1_ACTOR_CAPACITY];
typedef struct {
    unsigned magic,tick,slot,generation,kind,models,bone,bones;
    char name[128],model[8][128],parts[8][128],attachment[8][128];
    float origin[3],angles[3],world[16];
    c1ab14Accumulator_t accum[128];
    c1aw14Pose_t result;
    c1asp14Packet_t input;
    unsigned leaves;
    char clip[C1ASP14_MAX][128];
} C1TagAuditWitness;
static C1TagAuditWitness tagAuditWitness;
static int tagAuditCaptured,tagAuditWritten;
static GscEntityRef tagAuditInputOwner;
static int tagAuditInputTick;
static void TagAuditSourceInput(const GscEntityRef *actor,int now,const c1asp14Packet_t *input,
    const c1asp14Decoded_t *decoded) {
    unsigned i;
    if(tagAuditCaptured)return;
    tagAuditInputTick=-1;
    if(now<25000 || decoded->leaves<2)return;
    tagAuditWitness.input=*input;tagAuditWitness.leaves=decoded->leaves;
    for(i=0;i<decoded->leaves;i++)strcpy(tagAuditWitness.clip[i],c1asp14Name[decoded->resource[i]]);
    tagAuditInputOwner=*actor;tagAuditInputTick=now;
}
static C1TagAuditEvent *TagAuditEvent(const GscEntityRef *actor,const char *name,int tick,int kind,int phase) {
    C1TagAuditEvent *e;
    if(tagAuditUsed>=256){tagAuditLost++;return NULL;}
    e=&tagAuditEvents[tagAuditUsed++];
    memset(e,0,sizeof(*e));
    e->epoch=actor->epoch;e->slot=actor->slot;e->generation=actor->generation;
    e->tick=tick;e->kind=kind;e->phase=phase;e->bone=-1;
    strcpy(e->name,name);
    return e;
}
void C1TagAuditBoneQuery(const GscEntityRef *actor,const char *name,int now) {
    TagAuditEvent(actor,name,now,8,0);
}
static void TagAuditResult(const GscEntityRef *actor,const char *name,int now,unsigned index,int kind,int bone,
    const c1ad14Resource_t *resource,const c1aw14Pose_t *pose,const c1at14Frame_t *attached,
    const float *origin,const float *angles,const float *matrix,const c1ab14Accumulator_t *accum) {
    C1TagAuditEvent *event=TagAuditEvent(actor,name,now,kind,1);
    C1TagAuditPrevious *p;
    unsigned i,bones=pose?pose->bones:attached->bones;
    unsigned family=pose?1:2;
    size_t len=pose?bones*sizeof(pose->matrix[0]):bones*sizeof(attached->model[0]);
    size_t q=pose?bones*sizeof(pose->q[0]):0;
    const void *mat=pose?(const void *)pose->matrix:(const void *)attached->model;
    if(!event || index>=COD1_ACTOR_CAPACITY || !bones || bones>=128){tagAuditLost++;return;}
    event->bone=bone;
    p=tagAuditPrevious[index];
    if(!p)tagAuditPrevious[index]=p=calloc(1,sizeof(*p));
    if(!p){tagAuditLost++;return;}
    event->sameOwner=!memcmp(&p->entity,actor,sizeof(*actor));
    event->sameTick=event->sameOwner && p->tick==now;
    event->sameModel=event->sameOwner && p->resource==resource && p->bones==bones && p->tagFamily==family &&
        !memcmp(p->pose,mat,len) && (!q || !memcmp(p->pose+len,pose->q,q));
    event->sameWorld=event->sameModel && !memcmp(p->origin,origin,12) && !memcmp(p->angles,angles,12);
    if(!event->sameModel){memcpy(p->pose,mat,len);if(q)memcpy(p->pose+len,pose->q,q);}
    p->entity=*actor;p->resource=resource;p->bones=bones;p->tagFamily=family;p->tick=now;
    memcpy(p->origin,origin,12);memcpy(p->angles,angles,12);
    if(!tagAuditCaptured && kind==3 && tagAuditInputTick==now && !memcmp(&tagAuditInputOwner,actor,sizeof(*actor)) &&
       pose && accum && resource && resource->assembly) {
        unsigned active=0;
        for(i=0;i<bones;i++)if(accum[i].weight>0)active++;
        if(active){
            C1TagAuditWitness *w=&tagAuditWitness;
            w->magic=0x31574154;w->tick=now;w->slot=actor->slot;w->generation=actor->generation;
            w->kind=kind;w->models=resource->assembly->count;w->bone=bone;w->bones=bones;strcpy(w->name,name);
            for(i=0;i<w->models;i++){
                strcpy(w->model[i],resource->assembly->part[i].modelName);
                strcpy(w->parts[i],resource->assembly->part[i].partsName);
                strcpy(w->attachment[i],resource->assembly->tag[i]);
            }
            memcpy(w->origin,origin,12);memcpy(w->angles,angles,12);memcpy(w->world,matrix,64);
            memcpy(w->accum,accum,bones*sizeof(*accum));w->result=*pose;tagAuditCaptured=1;
        }
    }
}
/* Called after the independently timed actor interval; no GAME callbacks. */
void C1TagAuditFlush(void) {
    static FILE *events;
    const char *path;
    if(tagAuditUsed||tagAuditLost){
        if(!events&&(path=getenv("CODPORT_TAG_EVENTS"))!=NULL)events=fopen(path,"wb");
        if(events){
            C1TagAuditEvent lost={0};
            if(tagAuditLost){lost.kind=-1;lost.slot=tagAuditLost;fwrite(&lost,sizeof(lost),1,events);}
            fwrite(tagAuditEvents,sizeof(tagAuditEvents[0]),tagAuditUsed,events);fflush(events);
        }
        tagAuditUsed=tagAuditLost=0;
    }
    if(tagAuditCaptured && !tagAuditWritten && (path=getenv("CODPORT_TAG_WITNESS"))!=NULL){
        FILE *out=fopen(path,"wb");
        if(out){size_t n=fwrite(&tagAuditWitness,sizeof(tagAuditWitness),1,out);tagAuditWritten=(fclose(out)==0 && n==1);}
    }
}
