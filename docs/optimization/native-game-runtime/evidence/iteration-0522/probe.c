/* Production vehicle factory, owner and typed command methods. Map state,
 * definition, physical service outputs and out-of-factory health are controls. */
#define G_Cod1MapEntities ProbeMapEntities
#include "gsc_host/g_cod1_gsc_test.c"
#include <assert.h>
#include <stdarg.h>
#include "samples.inc"
void begin_world(int);
void change_gen(int,int);
void dllEntry(int (QDECL *)(int,...));
static const Sample *sample;
extern int current_id(const GscEntityRef*);
extern int exposed_id(const GscEntityRef*);
extern void G_InitGentity(gentity_t *);
static int built,linked,models,unlinked,released;
static unsigned later_slot(void){return 146+!!(sample->mask&1)+!!(sample->mask&2);}
static int QDECL services(int op,...){
    va_list ap;int result=0;
    va_start(ap,op);
    if(op==G_GET_CONFIGSTRING){
        int i=va_arg(ap,int);char *text=va_arg(ap,char*);int cap=va_arg(ap,int);
        assert(i==CS_MODELS+1&&cap>=11);strcpy(text,"xmodel/c47");models++;
    }else if(op==G_COD1_DOBJ_BUILD){
        const cod1DObjBuild_t *q=va_arg(ap,const cod1DObjBuild_t*);
        cod1DObjSummary_t *out=va_arg(ap,cod1DObjSummary_t*);
        assert(q->key.slot==(built?later_slot():144)&&q->key.epoch==77&&q->key.generation==3&&q->key.lease&&
            q->modelCount==1&&!strcmp(q->models[0].model,"xmodel/c47"));
        out->modelCount=1;out->boneCount=12;out->topologySerial=700;
        for(int k=0;k<3;k++){
            out->firstModelBounds.mins[k]=(float)(-3-k);out->firstModelBounds.maxs[k]=(float)(4+k);
        }
        built++;result=COD1_DOBJ_OK;
    }else if(op==G_LINKENTITY){
        gentity_t *e=va_arg(ap,gentity_t*);e->r.linked=qtrue;e->r.linkcount++;e->s.solid=0;linked++;
        for(int k=0;k<3;k++){
            e->r.absmin[k]=(e->r.currentOrigin[k]+e->r.mins[k])-1;
            e->r.absmax[k]=(e->r.currentOrigin[k]+e->r.maxs[k])+1;
        }
        if(e==g_entities+146){
            assert(!e->s.loopSound&&!g_entities[144].health);
            if(sample->fault==4)change_gen(146,1);
            if(sample->fault==9)gscVehicles->treeRevision=91;
            if(sample->fault==10)assert(!G_Cod1VehicleMapCleanup());
        }
        if(e==g_entities+147&&sample->fault==6)++level.time;
    }else if(op==G_UNLINKENTITY){
        gentity_t *e=va_arg(ap,gentity_t*);e->r.linked=qfalse;unlinked++;
        if(sample->fault==5&&e==g_entities+146)change_gen(144,1);
    }else if(op==G_COD1_DOBJ_FREE){
        const cod1DObjFree_t *q=va_arg(ap,const cod1DObjFree_t*);
        assert((q->key.slot==144||q->key.slot==later_slot())&&q->key.epoch==77&&q->key.generation==3&&q->key.lease);
        if(q->key.slot==144&&!sample->fault)assert(gscVehicleBodies[144].serial==q->key.lease);
        else assert(gscVehicles[0].serial==q->key.lease);
        ++released;result=COD1_DOBJ_OK;
    }else if(op==G_PRINT||op==G_ERROR){
        printf("message %s\n",va_arg(ap,char*));assert(op!=G_ERROR);
    }else{printf("unknown op %d\n",op);abort();}
    va_end(ap);return result;
}
#include "observer.inc"
void begin(int part){
    dllEntry(services);
    sample=samples+part;begin_world(151);
    memset(gscVehicleBodies,0,sizeof(gscVehicleBodies));
    for(int k=148;k<151;k++)g_entities[k].inuse=qfalse;
    built=linked=models=delivered=unlinked=released=0;
    memset(gscVehicles,0,sizeof(gscVehicles));
    memset(&gscVehicleBank,0,sizeof(gscVehicleBank));
    gscVehicleBankEpoch=77;gscVehicleBank.count=1;
    C1V14Definition *d=gscVehicleBank.definitions;
    d->type=2;strcpy(d->name,"C47");
    for(int i=0;i<4;i++)if(sample->mask&(1<<(i/2)))d->soundIndexes[i]=(uint8_t)(11+i);
}
