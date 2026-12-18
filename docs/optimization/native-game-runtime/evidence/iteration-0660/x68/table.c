/* Private console test, all input bytes and table records arrive via stdin. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <io.h>
#include <fcntl.h>
#include "game/cod1_gsc/gsc_fixture.h"
#define C1AAW14_PRIVATE_TREE 1
#include "qcommon/cod1_actor_aim_weight14.h"
#define GSC_RUNTIME_CALLOC calloc
#define GSC_RUNTIME_FREE free
#define str_copy(out,n,text) snprintf(out,n,"%s",text)
static int Cod1ModelStringOverlap(const void *p,size_t a,const void*q,size_t b){
 uintptr_t x=(uintptr_t)p,y=(uintptr_t)q;
 return x<=y?y-x<a:x-y<b;
}
#include "game/cod1_gsc/gsc_animation_catalog.inc"
#define C1GA_COUNT 2078u
static unsigned char raw[82787];
static c1agt14Definition_t d[C1GA_COUNT];
static GscAnimationCatalogEntry names[C1GA_COUNT];
static c1atl14Node_t nodes[C1GA_COUNT];
static int compareBuild(void){
 GscAnimationCatalog *catalog=NULL;GscAnimationCatalogEntry e;
 char why[256];size_t i;unsigned p,depth,mode;
 catalog=gsc_animation_catalog_parse("generic_human",raw,sizeof(raw),why,sizeof(why));
#include "build-rows.inc"
 if(!C1AGT14_Valid(d,nodes,C1GA_COUNT))goto done;
 gsc_animation_catalog_free(catalog);return 1;
done:gsc_animation_catalog_free(catalog);return 0;
}
static int effects(unsigned t){
 unsigned i,p=d[t].parent;
 if(!C1AGT14_SetAnim(d,nodes,C1GA_COUNT,t,1,0,1,0))return 0;
 if(nodes[p].goalWeight!=1||nodes[255].goalWeight!=0)return 0;
 if(!C1AAW14_SetWeight(d,nodes,C1GA_COUNT,t,0,0,1)||nodes[p].goalWeight!=1)return 0;
 if(!C1AAW14_SetWeight(d,nodes,C1GA_COUNT,p,0,0,1)||nodes[p].goalWeight!=0)return 0;
 memset(nodes,0,sizeof(nodes));for(i=0;i<C1GA_COUNT;i++)nodes[i].rate=1;
 return 1;
}
int main(void){
 unsigned i,v[4];
 if(_setmode(_fileno(stdin),_O_BINARY)<0||fread(raw,1,sizeof(raw),stdin)!=sizeof(raw)||!compareBuild())return 2;
 for(i=0;i<C1GA_COUNT;i++){
  if(fread(v,4,4,stdin)!=4||v[0]!=d[i].parent||v[1]!=names[i].flags||v[2]!=d[i].children||v[3]!=d[i].flags)return 3;
 }
 if(fgetc(stdin)!=EOF||ferror(stdin))return 4;
 puts("C numeric comparison: 2078/2078 with catalog flags and GAME flags");
 if(!effects(282)||!effects(284))return 5;
 puts("Synthetic goals: parent raised by SetAnim, retained by child SetWeight, zeroed by parent SetWeight");
 return 0;
}
