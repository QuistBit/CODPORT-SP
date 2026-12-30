/* Real bounded resource DATA coverage. No VM execution or GAME authority. */
#include "gsc_fixture.h"
#include "move-delta-data.h"
#include "gsc_move_delta_resource_build.h"
#include <stdio.h>
#include <stdlib.h>
#include <stdarg.h>
#include <string.h>
#include <stdint.h>

static unsigned rows,accepted,refused,decodes,decode_refusals;
static const char *leaf_name="setup",*group_name="setup";
static void check(int ok,const char *why){if(!ok){fprintf(stderr,"DR_CHECK %s leaf=%s group=%s\n",why,leaf_name,group_name);exit(1);}}
void G_Printf(const char *format,...){(void)format;check(0,"unexpected standalone GAME console");}
static unsigned char *read_file(const char *folder,const char *name,size_t *size){
 char path[2048];FILE *f;long n;unsigned char *data;
 check(snprintf(path,sizeof(path),"%s/%s",folder,name)>0&&strlen(path)<sizeof(path)-1,"bounded private input path");
 f=fopen(path,"rb");check(f!=NULL&&!fseek(f,0,SEEK_END),"open private input");n=ftell(f);
 check(n>0&&n<=(long)C1AR14_CLIP_LIMIT&&!fseek(f,0,SEEK_SET),"bounded private input");
 data=malloc((size_t)n+1);check(data!=NULL&&fread(data,1,(size_t)n,f)==(size_t)n,"exact private input read");
 check(!fclose(f),"close private input");data[n]=0;*size=(size_t)n;return data;
}
static uint32_t bits(float v){uint32_t u;memcpy(&u,&v,4);return u;}
static float value(uint32_t u){float v;memcpy(&v,&u,4);return v;}
static uint32_t mix(uint32_t h,const float v[3]){unsigned i,j;for(i=0;i<3;i++){uint32_t u=bits(v[i]);for(j=0;j<4;j++){h^=(u>>(j*8))&255;h*=UINT32_C(16777619);}}return h;}
static void success(const c1ar14Root_t *r,unsigned argc,float start,float end,float out[3]){
 struct {uint32_t before[2];float v[3];uint32_t after[2];} box;
 memset(&box,0xa5,sizeof(box));check(R243MoveDeltaData(r,argc,start,end,box.v)==1,"DATA accepted finite declared domain");
 check(box.before[0]==UINT32_C(0xa5a5a5a5)&&box.before[1]==UINT32_C(0xa5a5a5a5)&&box.after[0]==UINT32_C(0xa5a5a5a5)&&box.after[1]==UINT32_C(0xa5a5a5a5),"DATA success output canaries");
 check(C1ARI14_Finite(box.v[0])&&C1ARI14_Finite(box.v[1])&&C1ARI14_Finite(box.v[2]),"finite DATA vector");memcpy(out,box.v,12);accepted++;
}
static void refusal(const c1ar14Root_t *r,unsigned argc,float start,float end){
 struct {uint32_t before[2];float v[3];uint32_t after[2];} box,copy;
 memset(&box,0xa5,sizeof(box));copy=box;check(R243MoveDeltaData(r,argc,start,end,box.v)==0&&!memcmp(&box,&copy,sizeof(box)),"DATA refused without output/canary write");refused++;
}
static void emit(unsigned leaf,unsigned group,const GscAnimationCatalogEntry *entry,const c1ar14Root_t *root,unsigned a,unsigned r,uint32_t digest){
 printf("DR_CASE {\"schema\":1,\"case\":%u,\"leaf_index\":%u,\"leaf\":\"%s\",\"group\":%u,\"name\":\"%s\",\"ordinal\":%u,\"parent\":%u,\"declaration_flags\":%u,\"source_offset\":%u,\"root_flags\":%u,\"frames\":%u,\"serialized_frames\":%u,\"fps\":%u,\"rotation_keys\":%u,\"translation_keys\":%u,\"notes\":%u,\"DATA_accepted\":%u,\"DATA_refused\":%u,\"vector_digest\":\"%08x\"}\n",rows++,leaf,leaf_name,group,group_name,entry->ordinal,entry->parent,entry->flags,(unsigned)entry->source_offset,root->flags,root->frames,root->serializedFrames,root->fps,root->rotationKeys,root->translationKeys,root->noteCount,a,r,(unsigned)digest);
}
static void run_leaf(const char *folder,GscAnimationCatalog *catalog,unsigned leaf){
 static const char *const groups[]={"catalog_unique_leaf","owned_double_decode","argc1_defaults","argc1_ignored_nonfinite","argc2_defaults","argc2_ignored_end","equal_phase_zero","forward_finite_repeat","reverse_finite_repeat","invalid_consumed_phase_atomic","invalid_call_atomic","decoder_exact_end"};
 GscAnimationCatalogEntry entry,e;c1ar14Root_t *root=NULL,*other=NULL,*snapshot,*bad=NULL;unsigned char *raw;size_t bytes,n,count=gsc_animation_catalog_count(catalog);unsigned found=0,g,i,a,r;float x[3],y[3],z[3],invalid[5];uint32_t digest;
 leaf_name=DR_LEAVES[leaf].name;memset(&entry,0,sizeof(entry));
 for(n=0;n<count;n++){check(gsc_animation_catalog_entry(catalog,n,&e),"public complete catalog entry access");if(!strcmp(e.name,leaf_name)){entry=e;found++;}}
 group_name=groups[0];check(found==1&&entry.ordinal==DR_LEAVES[leaf].ordinal&&entry.parent==DR_LEAVES[leaf].parent&&!entry.flags,"unique exact previously bound unflagged production catalog leaf");
 raw=read_file(folder,leaf_name,&bytes);check(bytes>9,"real nonempty clip");
 group_name=groups[1];check(C1AR14_Decode(raw,bytes,&root)&&C1AR14_Decode(raw,bytes,&other),"two owned real v14 root decodes");decodes+=2;
 check(root!=other&&!memcmp(root,other,sizeof(*root))&&(root->flags&2)&&root->magic==C1AR14_MAGIC,"independent equal owned root records with root track flag");
 snapshot=malloc(sizeof(*snapshot));check(snapshot!=NULL,"root immutability snapshot");memcpy(snapshot,root,sizeof(*root));
 group_name=groups[11];check(!C1AR14_Decode(raw,bytes-1,&bad)&&bad==NULL,"truncated private bytes refused atomically");decode_refusals++;
 check(!C1AR14_Decode(raw,bytes+1,&bad)&&bad==NULL,"trailing private byte refused atomically");decode_refusals++;
 free(raw);raw=NULL; /* DATA uses owned decoded records after borrowed bytes end. */
 for(g=0;g<12;g++){
  group_name=groups[g];a=accepted;r=refused;digest=UINT32_C(2166136261);
  switch(g){
  case 0:check(entry.source_offset<131072&&entry.ordinal>0&&count>=entry.ordinal,"bounded production source ordinal");break;
  case 1:break;
  case 2:success(root,1,2,-2,x);success(root,3,0,1,y);check(!memcmp(x,y,12),"argc1 exactly defaults both phases");digest=mix(digest,x);break;
  case 3:success(root,1,value(UINT32_C(0x7fc00001)),value(UINT32_C(0x7fc00001)),x);success(root,1,value(UINT32_C(0x7f800000)),value(UINT32_C(0xff800000)),z);check(!memcmp(x,y,12)&&!memcmp(x,z,12),"argc1 ignores both supplied nonfinite phases");digest=mix(digest,x);break;
  case 4:success(root,2,.25f,-2,x);success(root,3,.25f,1,y);check(!memcmp(x,y,12),"argc2 exactly defaults end phase");digest=mix(digest,x);break;
  case 5:success(root,2,.25f,value(UINT32_C(0x7fc00001)),x);success(root,2,.25f,value(UINT32_C(0x7f800000)),z);check(!memcmp(x,y,12)&&!memcmp(x,z,12),"argc2 ignores supplied nonfinite end");digest=mix(digest,x);break;
  case 6:for(i=0;i<3;i++){float phase=(float)i*.5f;success(root,3,phase,phase,x);check(!(bits(x[0])&UINT32_C(0x7fffffff))&&!(bits(x[1])&UINT32_C(0x7fffffff))&&!(bits(x[2])&UINT32_C(0x7fffffff)),"equal-phase translation has zero magnitude");digest=mix(digest,x);}break;
  case 7:success(root,3,.25f,.75f,x);success(root,3,.25f,.75f,y);success(other,3,.25f,.75f,z);check(!memcmp(x,y,12)&&!memcmp(x,z,12),"forward finite repeat and independent decode agree");digest=mix(digest,x);break;
  case 8:success(root,3,.75f,.25f,x);success(root,3,.75f,.25f,y);check(!memcmp(x,y,12),"reverse interval finite repeat only, no negation oracle");digest=mix(digest,x);break;
  case 9:invalid[0]=-.25f;invalid[1]=1.25f;invalid[2]=value(UINT32_C(0x7fc00001));invalid[3]=value(UINT32_C(0x7f800000));invalid[4]=value(UINT32_C(0xff800000));for(i=0;i<5;i++){refusal(root,2,invalid[i],1);refusal(root,3,.25f,invalid[i]);}break;
  case 10:refusal(root,0,0,1);refusal(root,4,0,1);refusal(NULL,3,0,1);check(R243MoveDeltaData(root,3,0,1,(float*)root)==0&&!memcmp(root,snapshot,sizeof(*root)),"root/output overlap refuses unchanged owned root");refused++;check(R243MoveDeltaData(root,3,0,1,NULL)==0,"null output refused");refused++;break;
  case 11:break; /* Exact-EOF probes preceded source-buffer release above. */
  }
  check(!memcmp(root,snapshot,sizeof(*root))&&!memcmp(root,other,sizeof(*root)),"DATA leaves both owned decoded roots unchanged");
  emit(leaf,g,&entry,root,accepted-a,refused-r,digest);
 }
 free(snapshot);C1AR14_Free(root);C1AR14_Free(other);
}
int main(int argc,char **argv){
 unsigned char *atr;size_t bytes;GscAnimationCatalog *catalog;char error[256];unsigned leaf;
 if(argc!=3||strcmp(argv[1],"run"))return 2;
 printf("DR_SOURCE {\"schema\":1,\"build_id\":\"%s\",\"configuration\":\"%s\",\"pointer_bytes\":%u,\"current_only\":true,\"whole_production_GSC_TUs\":3,\"VM_or_Session_execution\":false,\"GAME_or_Actor_authority\":false,\"original_private_inputs\":true,\"commercial_payload_output\":false}\n",DR_BUILD_ID,DR_CONFIGURATION,(unsigned)sizeof(void*));
 atr=read_file(argv[2],"generic_human.atr",&bytes);check(bytes<=131072,"bounded real generic_human ATR");catalog=gsc_animation_catalog_parse("generic_human",atr,bytes,error,sizeof(error));check(catalog!=NULL,"actual public production catalog parse");free(atr);
 for(leaf=0;leaf<DR_LEAF_COUNT;leaf++)run_leaf(argv[2],catalog,leaf);
 gsc_animation_catalog_free(catalog);
 check(rows==DR_LEAF_COUNT*12&&accepted==DR_LEAF_COUNT*16&&refused==DR_LEAF_COUNT*15&&decodes==DR_LEAF_COUNT*2&&decode_refusals==DR_LEAF_COUNT*2,"exact bounded DATA accounting");
 printf("DR_RESULT {\"schema\":1,\"status\":\"passed\",\"leaves\":%u,\"groups\":%u,\"decoded_owned_roots\":%u,\"decoder_refusals\":%u,\"DATA_accepted\":%u,\"DATA_refused\":%u,\"catalog_parser_calls\":1,\"successful_GAME_queries\":0,\"original_numeric_equivalence_claim\":false,\"full_GAME_tick_claim\":false,\"production_speed_claim\":false}\n",DR_LEAF_COUNT,rows,decodes,decode_refusals,accepted,refused);return 0;
}
