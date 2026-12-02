/* Replay one admitted Training tag request at the accumulated DObj boundary. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "qcommon/cod1_actor_dobj_pose14.h"
#include "qcommon/cod1_actor_prone_pose_apply14.h"
#include "game/gsc_host/g_cod1_actor_tag_matrix584.h"
typedef struct {
    unsigned magic,tick,slot,generation,kind,models,bone,bones;
    char name[128],model[8][128],parts[8][128],attachment[8][128];
    float origin[3],angles[3],world[16];
    c1ab14Accumulator_t accum[128];
    c1aw14Pose_t result;
    c1asp14Packet_t input;
    unsigned leaves;
    char clip[C1ASP14_MAX][128];
} Witness;
static Witness saved;
static void *asset(unsigned index,const char *suffix,size_t *count) {
    char name[32];FILE *f;long n;void *data;
    snprintf(name,sizeof(name),"%u.%s",index,suffix);
    f=fopen(name,"rb");if(!f)return NULL;
    if(fseek(f,0,SEEK_END)||(n=ftell(f))<=0||fseek(f,0,SEEK_SET)){fclose(f);return NULL;}
    *count=(size_t)n;data=malloc(*count);
    if(!data||fread(data,1,*count,f)!=*count){free(data);data=NULL;}
    fclose(f);return data;
}
int main(int argc,char **argv) {
    c1ad14Resource_t *resource=NULL;c1at14Input_t input[8]={0};
    c1asp14Decoded_t decoded;c1ast14Bank_t bank={0};c1ab14Clip_t *owned[C1ASP14_MAX]={0};
    c1ab14Accumulator_t actual[128];
    c1aw14Pose_t output;float world[16];unsigned i,active=0;int index,ok=0;
    FILE *f=fopen("witness.bin","rb");(void)argc;(void)argv;
    if(!f)return 2;
    if(fread(&saved,sizeof(saved),1,f)!=1||fgetc(f)!=EOF){fclose(f);return 3;}
    fclose(f);
    if(saved.magic!=0x31574154||saved.models==0||saved.models>8||saved.bones>=128)return 4;
    for(i=0;i<saved.models;i++){
        input[i].modelName=saved.model[i];input[i].partsName=saved.parts[i];input[i].tag=saved.attachment[i];
        input[i].model=asset(i,"model",&input[i].modelBytes);input[i].parts=asset(i,"parts",&input[i].partsBytes);
        if(!input[i].model||!input[i].parts)goto done;
    }
    if(!C1AD14_Create(input,saved.models,&resource))goto done;
    index=C1AT14_Find(resource->assembly,saved.name);
    if(index<0||(unsigned)index!=saved.bone||!C1ASP14_Decode(&saved.input,&decoded)||
       decoded.leaves!=saved.leaves||saved.leaves<2||saved.leaves>C1ASP14_MAX)goto done;
    bank.bones=saved.bones;bank.count=decoded.leaves;
    for(i=0;i<bank.count;i++){
        size_t size;void *data=asset(i,"xanim",&size);
        if(!data || strcmp(saved.clip[i],c1asp14Name[decoded.resource[i]]) || !C1AB14_Decode(data,size,&owned[i])){free(data);goto done;}
        free(data);bank.clip[i]=owned[i];if(!C1AD14_Map(resource,owned[i],bank.map[i]))goto done;
    }
    if(!C1AST14_Sample(&bank,decoded.node,decoded.count,actual,128)||
       !C1APP14_Apply(resource,saved.input.controller,actual,bank.bones)||
       memcmp(actual,saved.accum,bank.bones*sizeof(*actual))||!C1AD14_Build(resource,actual,saved.bones,&output))goto done;
    if(saved.bones!=output.bones||memcmp(output.q,saved.result.q,output.bones*sizeof(output.q[0]))||
       memcmp(output.matrix,saved.result.matrix,output.bones*sizeof(output.matrix[0])))goto done;
    if(!C1AW584_TagMatrix(&output,saved.origin,saved.angles,(unsigned)index,world)||memcmp(world,saved.world,sizeof(world)))goto done;
    for(i=0;i<saved.bones;i++)if(saved.accum[i].weight>0)active++;
    if(!active)goto done;
    printf("tick=%u owner=%u/%u kind=%u tag=%s index=%d models=%u bones=%u active_accumulators=%u source_nodes=%u leaves=%u: channels, model_q, model_matrices, tag_world bit-exact\n",
        saved.tick,saved.slot,saved.generation,saved.kind,saved.name,index,saved.models,saved.bones,active,decoded.count,decoded.leaves);
    ok=1;
done:
    C1AD14_Free(resource);
    for(i=0;i<C1ASP14_MAX;i++)C1AB14_Free(owned[i]);
    for(i=0;i<saved.models;i++){free((void *)input[i].model);free((void *)input[i].parts);}
    return ok?0:1;
}
