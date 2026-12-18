/* No GAME callbacks. Test real weight headers and measured vs CRT-level transfers. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <assert.h>
#include "cod1_actor_generic_tree14.h"
static int A27Slot(unsigned s){return s==141?0:s>=220&&s<=225?(int)(s-219):-1;}
#define G_Printf printf
#include "ledger46.inc"
static unsigned allocs,requests,failAt,freed,traffic;
static void *take(size_t n){
 requests++;assert(n==66496);
 if(requests==failAt)return NULL;
 allocs++;return malloc(n);
}
static void give(void*p){assert(p);freed++;free(p);}
static void *moved(void*d,const void*s,size_t n){traffic+=n;return memcpy(d,s,n);}
#define malloc take
#define free give
#define memcpy moved
#include "cod1_actor_weight46.h"
#undef malloc
#undef free
#undef memcpy
static c1agt14Definition_t def[2078];
static c1atl14Node_t nodes[2078],live[2078];

static int run(unsigned mode){
 unsigned i;
 if(mode==3)return 0;
 if(mode==4)assert(!A46_CALL(0,141,1,run(3)));
 memcpy(nodes,live,sizeof nodes);
 for(i=0;i<3;i++){
  unsigned t=mode==5&&i==1?2078:1+i;
  if(!C1AAW14_SetWeight(def,nodes,2078,t,mode==6&&i==1?-1.f:.25f,.05f,1))return 0;
 }
 if(mode==2)return 0;
 memcpy(live,nodes,sizeof live);
 return 1;
}
int main(int argc,char**argv){
 unsigned i,mode;
 uint64_t bytes=0,successful=0,allocated=0;
 _set_error_mode(_OUT_TO_STDERR);
 assert(argc==2);mode=atoi(argv[1]);
 for(i=0;i<2078;i++){live[i].rate=1;if(i){def[i].parent=(i-1)/2;def[def[i].parent].children++;}}
 def[1].flags=4;
 A46Begin(1);
 if(mode==1){A46Flush();return 0;}
 assert(A46_CALL(0,141,1,run(4)));
 assert(A46_CALL(1,220,1,run(0)));
 assert(A46_CALL(2,221,1,run(0)));
 assert(A46_CALL(3,222,1,1));
 assert(A46_CALL(4,223,1,1));
 assert(!A46_CALL(0,224,1,run(2)));
 failAt=requests+2;
 assert(!A46_CALL(1,225,1,run(0)));
 assert(!A46_CALL(2,225,1,run(5)));
 assert(!A46_CALL(0,999,1,run(6)));
 assert(requests==freed+1&&allocs==freed);
 for(i=0;i<A46_GROUPS;i++){
  bytes+=a46.row[i].x[4]+a46.row[i].x[8];
  successful+=a46.row[i].x[7];allocated+=a46.row[i].x[3];
 }
 assert(bytes==traffic&&successful==15&&allocated==allocs);
 if(mode==2)assert(!A46_CALL(0,141,2,run(3)));
 if(mode==3)A46Open(1,220,1);
 if(mode==4)A46Begin(2);
 if(mode==5)for(i=0;i<=A46_DEPTH;i++)A46Open(0,141,1);
 if(mode==6)assert(run(0));
 if(mode==7){a46.row[0].x[0]=UINT64_MAX;assert(!A46_CALL(0,141,1,run(3)));}
 A46Flush();
 return 0;
}
