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
static int built,linked,models;
static int QDECL services(int op,...){
    va_list ap;int result=0;
    va_start(ap,op);
    if(op==G_GET_CONFIGSTRING){
        int i=va_arg(ap,int);char *text=va_arg(ap,char*);int cap=va_arg(ap,int);
        assert(i==CS_MODELS+1&&cap>=11);strcpy(text,"xmodel/c47");models++;
    }else if(op==G_COD1_DOBJ_BUILD){
        const cod1DObjBuild_t *q=va_arg(ap,const cod1DObjBuild_t*);
        cod1DObjSummary_t *out=va_arg(ap,cod1DObjSummary_t*);
        assert(q->key.slot==144&&q->key.epoch==77&&q->key.generation==3&&q->key.lease&&
            q->modelCount==1&&!strcmp(q->models[0].model,"xmodel/c47"));
        out->modelCount=1;out->boneCount=12;out->topologySerial=700;
        for(int k=0;k<3;k++){
            out->firstModelBounds.mins[k]=(float)(-3-k);out->firstModelBounds.maxs[k]=(float)(4+k);
        }
        built++;result=COD1_DOBJ_OK;
    }else if(op==G_LINKENTITY){
        gentity_t *e=va_arg(ap,gentity_t*);e->r.linked=qtrue;e->r.linkcount++;linked++;
    }else if(op==G_PRINT||op==G_ERROR){
        printf("message %s\n",va_arg(ap,char*));assert(op!=G_ERROR);
    }else{printf("unknown op %d\n",op);abort();}
    va_end(ap);return result;
}
#include "observer.inc"
void begin(int part){
    dllEntry(services);
    sample=samples+part;begin_world(sample->target);
    built=linked=models=delivered=0;
    memset(gscVehicles,0,sizeof(gscVehicles));
    memset(&gscVehicleBank,0,sizeof(gscVehicleBank));
    gscVehicleBankEpoch=77;gscVehicleBank.count=1;
    C1V14Definition *d=gscVehicleBank.definitions;
    d->type=2;strcpy(d->name,"C47");
    for(int i=0;i<6;i++)d->soundIndexes[i]=(uint8_t)(11+i);
}
void retirement(void){
    printf("copied=%d replay=%d row=%u request=%u\n",copied,repeated,(unsigned)sizeof(GscVehicleRow),(unsigned)sizeof(GscVehicleMethodRequest));
    unsigned changes=0,all=0;
    for(int v=0;v<3;v++)for(int j=0;j<4;j++){
        unsigned slot=(unsigned[]){0,145,1021,147}[j];
        GscEntityRef ref={77,slot,4},old={77,slot,3};
        unsigned changed=0,cleared=0;
        memset(gscVehicles,0,sizeof(gscVehicles));
        for(int i=0;i<32;i++){
            GscVehicleRow *r=gscVehicles+i;
            r->present=(v==0||v==1&&i%2);r->owner=(GscEntityRef){77,165+i,3};
            r->record.targetActive=1;
            r->record.values190[5]=6;
            if(i%2)r->target=ref;
            else r->target=(GscEntityRef){77,1,1};
            r->record.targetEntity=r->target.slot;
            for(int k=0;k<2;k++){
                if(i%(k?5:3))r->children[k]=ref;
                else r->children[k]=(GscEntityRef){77,2+k,1};
                r->record.soundEntities[k]=r->children[k].slot;
            }
        }
        assert(G_Cod1VehicleBeforeFree(&old));
        for(int i=0;i<32;i++)assert(gscVehicles[i].target.epoch&&gscVehicles[i].children[0].epoch&&gscVehicles[i].children[1].epoch);
        assert(G_Cod1VehicleBeforeFree(&ref));
        for(int i=0;i<32;i++){
            GscVehicleRow *r=gscVehicles+i;
            assert(r->record.targetActive&&r->record.values190[5]==6);
            if(r->present&&i%2){assert(!r->target.epoch&&r->record.targetEntity==2047);changed++;cleared++;}
            else assert(r->target.epoch&&r->record.targetEntity==(int)r->target.slot);
            for(int k=0;k<2;k++){
                if(r->present&&i%(k?5:3)){assert(!r->children[k].epoch&&r->record.soundEntities[k]==2047);cleared++;}
                else assert(r->children[k].epoch&&r->record.soundEntities[k]==(int)r->children[k].slot);
            }
        }
        printf("vacancy=%d row=%d changes=%u targets=%u\n",v,j,cleared,changed);
        changes+=changed;all+=cleared;
    }
    printf("retired=%u targets=%u\n",all,changes);
}
