/* Aggregate diagnostic only. Never print the samples or write any clip data. */
#include <stdio.h>
#include <stdlib.h>
#include <io.h>
#include <fcntl.h>
#include "cod1_actor_bone14.h"
#define CHECK(c) do{if(!(c)){fprintf(stderr,"failed at line %d\n",__LINE__);return 1;}}while(0)
int main(void){
 _setmode(_fileno(stdin),_O_BINARY);
 for(int k=0;k<3;++k){
  unsigned n,found=0,q=0,t=0,dq=0,dt=0;
  CHECK(fread(&n,4,1,stdin)==1&&n&&n<=C1AR14_CLIP_LIMIT);
  unsigned char *data=malloc(n);
  CHECK(data&&fread(data,1,n,stdin)==n);
  c1ar14Root_t *root=NULL;
  c1ab14Clip_t *body=NULL;
  CHECK(C1AB14_DecodePair(data,n,&root,&body));
  free(data);
  CHECK(body->intervals&&root->intervals==body->intervals);
  for(unsigned j=0;j<body->bones;j++){
   const c1ab14Bone_t *b=body->bone+j;
   if(_stricmp(b->name,"tag_player"))continue;
   found++;q=b->nq;t=b->nt;
   c1ab14Accumulator_t previous={0};
   for(unsigned f=0;f<=body->intervals;f++){
    c1ab14Accumulator_t out[C1AB14_BONES]={0};
    CHECK(C1AB14_Accumulate(body,(float)f/body->intervals,1,out,C1AB14_BONES));
    const c1ab14Accumulator_t *r=out+j;
    if(f){
     double a=0,both=0,opposite=0;
     for(unsigned i=0;i<3;i++)a+=fabs((double)r->t[i]-previous.t[i]);
     for(unsigned i=0;i<4;i++){
      both+=fabs((double)r->q[i]-previous.q[i]);
      opposite+=fabs((double)r->q[i]+previous.q[i]);
     }
     dt+=a>1.e-5;dq+=both>1.e-5&&opposite>1.e-5;
    }
    previous=*r;
   }
  }
  printf("%d %u %u %u %u %u %u %u\n",k,root->intervals,body->bones,found,q,t,dq,dt);
  C1AB14_Free(body);C1AR14_Free(root);
 }
 return 0;
}
