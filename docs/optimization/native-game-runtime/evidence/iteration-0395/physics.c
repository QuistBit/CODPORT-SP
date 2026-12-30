#include <stdio.h>
#include <assert.h>
#include "bg_cod1_actor_move_api.h"
typedef struct {FILE *in;unsigned count;} Witness;
static int query(void *ctx,const float *s,const float *e,const float *lo,const float *hi,int slot,uint32_t mask,C1APTrace *out){
 Witness *w=ctx;unsigned char check[48];
 assert(slot==19&&mask==0x02820011&&w->count);
 assert(fread(check,1,48,w->in)==48);
 assert(!memcmp(check,s,12)&&!memcmp(check+12,e,12)&&!memcmp(check+24,lo,12)&&!memcmp(check+36,hi,12));
 --w->count;
 memset(out,0,sizeof(*out));out->fraction=1;memcpy(out->end,e,12);out->entity=2047;return 1;
}
int main(void){
 Witness w;unsigned char input[264],want[264],local[92]={0};unsigned h[3],i,j,total=0;C1APMovement got;
 w.in=fopen("physics.local","rb");assert(w.in);
 for(i=0;i<9;++i){
  assert(fread(input,1,264,w.in)==264&&fread(want,1,264,w.in)==264&&fread(h,4,3,w.in)==3);
  w.count=h[2];total+=w.count;
  assert(C1APMove(&got,input,local,0,query,&w));
  assert(!w.count&&got.result==(int)h[0]&&got.counter==h[1]);
  for(j=0;j<264;++j)if(got.physics[j]!=want[j])fprintf(stderr,"%u +%x expected %02x got %02x\n",i,j,want[j],got.physics[j]);
  assert(!memcmp(got.physics,want,264));
  printf("%u physicsMode=%u ground=%u result=%d counter=%u queries=%u exact=264\n",i,C1APU(input,0x40),C1APS(input,0x18),got.result,got.counter,h[2]);
 }
 assert(fgetc(w.in)==EOF&&feof(w.in));fclose(w.in);
 printf("matched=%u traces=%u bytes=%u\n",i,total,i*264);return 0;
}
