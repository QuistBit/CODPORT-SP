/* GAME-private canonical selection syntax; no resource or execution grant. */
#ifndef COD1_DECLARATION_TREES_H
#define COD1_DECLARATION_TREES_H
#include "../cod1_gsc/gsc_fixture.h"
#include <stddef.h>
#include <stdint.h>
#include <string.h>
enum {C1DT45_MAX_RAW=GSC_MAP_ANIMATION_CATALOGS*64-1,C1DT45_READ_CAPACITY=C1DT45_MAX_RAW+3};
/* Reserved opt-in for the retained compiled graph. Explicit CSV syntax and
 * ordinary names (including "auto") keep their previous meaning. */
static inline int C1DT45_Automatic(const char*raw,size_t capacity){
 return raw&&capacity>=2&&capacity<=C1DT45_READ_CAPACITY&&raw[0]=='*'&&!raw[1];
}
/* A valid empty setting produces count0. Invalid input leaves output intact.
 * raw and output must be separate; capacity includes the required NUL. */
static inline int C1DT45_Parse(const char*raw,size_t capacity,GscMapAnimationNames*out){
 GscMapAnimationNames copy;size_t length,at=0,start,n;unsigned i;uintptr_t a=(uintptr_t)raw,b=(uintptr_t)out;
 if(!raw||!out||!capacity||capacity>C1DT45_READ_CAPACITY||
    (a<=b?b-a<capacity:a-b<sizeof(*out)))return 0;
 for(length=0;length<capacity&&length<=C1DT45_MAX_RAW&&raw[length];length++){}
 if(length==capacity||length>C1DT45_MAX_RAW)return 0;
 memset(&copy,0,sizeof(copy));
 while(at<length){
  if(copy.count==GSC_MAP_ANIMATION_CATALOGS)return 0;
  start=at;
  while(at<length&&raw[at]!=','){
   unsigned char c=(unsigned char)raw[at++];
   if(!((c>='a'&&c<='z')||(c>='0'&&c<='9')||c=='_'))return 0;
  }
  n=at-start;if(!n||n>=sizeof(copy.names[0]))return 0;
  memcpy(copy.names[copy.count],raw+start,n);
  for(i=0;i<copy.count;i++)if(!strcmp(copy.names[i],copy.names[copy.count]))return 0;
  copy.count++;
  if(at<length&&++at==length)return 0;
 }
 *out=copy;return 1;
}
#endif
