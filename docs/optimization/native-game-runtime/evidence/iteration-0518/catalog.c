/* Read the owner's private clips from stdin. Never write resource bytes to disk. */
#include <stdio.h>
#include <fcntl.h>
#include <io.h>
#include "cod1_actor_bone14.h"
#include "cod1_actor_generic_metadata14.h"
static uint32_t bits(float f){
 uint32_t b;memcpy(&b,&f,sizeof(b));return b;
}
static void one(const unsigned char *data,unsigned len){
 c1ar14Root_t*r=NULL;
 c1ab14Clip_t*b=NULL;
 c1anm14Metadata_t*m=calloc(1,sizeof(*m));
 int decoded=C1AR14_Decode(data,len,&r);
 int body=decoded&&C1AB14_DecodeBody(data,len,r,&b);
 int built=decoded&&m&&C1AGM14_Build(r,m);
 unsigned i;
 printf("%d %d %d",decoded,body,built);
 if(decoded){
  printf(" %u %u %u %u %u %u",r->frames,r->intervals,r->flags,r->fps,r->bones,r->noteCount);
  for(i=0;i<r->noteCount;i++){
   printf(" %u %u",r->notes[i].frame,(unsigned)strlen(r->notes[i].name));
  }
  if(built){
   if(m->count!=r->noteCount+1||!C1AGM14_Valid(m))exit(4);
   printf(" %u",bits(m->frequency));
   for(i=0;i<m->count;i++){
    if(m->notes[i].token!=i+1||strcmp(m->payload[i],i<r->noteCount?r->notes[i].name:"end"))exit(5);
    printf(" %u",bits(m->notes[i].phase));
   }
  }
 }
 puts("");
 C1AR14_Free(r);C1AB14_Free(b);free(m);
}
int main(void){
 uint32_t len;
 if(_setmode(_fileno(stdin),_O_BINARY)<0)return 9;
 while(fread(&len,1,4,stdin)==4){
  unsigned char *data;
  if(!len)return 0;
  if(len>C1AR14_CLIP_LIMIT||!(data=malloc(len)))return 7;
  if(fread(data,1,len,stdin)!=len)return 6;
  one(data,len);free(data);
 }
 return 3;
}
