/* Data adapter for full-phase root displacement and the GAME range gate.
 * Stop on the first geometry request; never substitute a hit or a clear path. */
#include <stdio.h>
#include <stdlib.h>
#include <assert.h>
#include <io.h>
#include <fcntl.h>
#include "move-delta-data.h"
#include "cod1_actor_may_move14.h"
static int stop_query(void*ctx,int capsule,const float*a,const float*b,const float*c,const float*d,int pass,uint32_t mask,c1mmp14Trace_t*out){
 int*called=(int*)ctx;
 assert(!capsule&&a&&b&&c&&d&&out&&pass==141&&mask==0x6000u);
 assert(!*called);
 ++*called;
 return 0;
}
static void take(void*p,size_t n){assert(fread(p,1,n,stdin)==n);}
int main(void){
 c1ar14Root_t*root=NULL;
 float delta[3],g[3],v[3],radius2;
 unsigned n,rows,i;
 char clip[16384];
 assert(_setmode(_fileno(stdin),_O_BINARY)>=0);
 take(&n,4);assert(n==9353);take(clip,n);
 assert(C1AR14_Decode(clip,n,&root));
 assert(root->frames==45&&root->intervals==44&&root->noteCount==1&&root->fps==30);
 assert(R243MoveDeltaData(root,3,0,1,delta));
 C1AR14_Free(root);
 printf("delta %.9g %.9g %.9g\n",delta[0],delta[1],delta[2]);
 take(&rows,4);
 for(i=0;i<rows;i++){
    int result=-1,called=0,ok;
    take(g,12);take(v,12);take(&radius2,4);
    ok=C1MMP14_Apply(g,g,radius2,v,141,0,stop_query,&called,&result);
    assert(called?(!ok&&result==-1):(ok&&result==0));
    printf("gate %u %d\n",i,called);
 }
 assert(fgetc(stdin)==EOF);
 return 0;
}
