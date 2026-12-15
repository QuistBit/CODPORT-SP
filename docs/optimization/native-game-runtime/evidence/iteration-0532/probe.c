/* Production vehicle factory, owner and typed queries. Map state,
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
    built=linked=models=0;settings();
    memset(gscVehicles,0,sizeof(gscVehicles));
    memset(&gscVehicleBank,0,sizeof(gscVehicleBank));
    gscVehicleBankEpoch=77;gscVehicleBank.count=1;
    C1V14Definition *d=gscVehicleBank.definitions;
    d->type=2;strcpy(d->name,"C47");
    for(int i=0;i<6;i++)d->soundIndexes[i]=(uint8_t)(11+i);
}
void retirement(void){
 for(unsigned m=0;m<32;m++){
  unsigned flags=(m<<20)|0xce0fffffu;
  assert(!strcmp(C1BT14_Surface(flags),expected_materials[m<23?m:0]));
  assert(!strcmp(C1V14_WheelName(m),m?C1BT14_Surface(flags):"none"));
 }
 unsigned word=99;
 assert(!C1V14_Mph(fl(0x7f800000u),&word)&&!C1V14_Mph(fl(0x7fc00000u),&word)&&word==99);
 int surface=77;
 assert(!C1V14_WheelContact(0,4,.5f,77,&surface)&&!C1V14_WheelContact(2,0,.5f,77,&surface));
 assert(!C1V14_WheelContact(1,6,.5f,77,&surface)&&!C1V14_WheelContact(1,1,1.1f,77,&surface));
 assert(!C1V14_WheelContact(0,0,-1,77,&surface)&&!C1V14_WheelContact(1,1,fl(0x7fc00000),77,&surface)&&surface==77);
 printf("calls=%d accepts=%d transported=%d paths=%d contacts=%d copies=%d replay=%d expired=%d callbacks=%d edits=%d width=%d sample=%u row=%u\n",
  total,success,sinks,paths,contacts,copies,replays,expired,seen,edits,reference,(unsigned)sizeof(GscVehicleSample),(unsigned)sizeof(GscVehicleRow));
}
