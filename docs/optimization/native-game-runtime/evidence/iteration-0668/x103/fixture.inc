#include <stdio.h>
#include <stdlib.h>
#include <emmintrin.h>
#define C1GA_COUNT 2078
#define N C1GA_COUNT
#define C1AGO14_PREPARED_CAPACITY N
#include "cod1_actor_flagged_leaf14.h"
#include "cod1_actor_prepared_order14.h"
#define CHECK(c) do{if(!(c)){fprintf(stderr,"%d %s\n",__LINE__,#c);exit(1);}}while(0)
/*TYPES*/
typedef struct {c1atl14Node_t*nodes;C1GANotifyState*notify;C1GANameEntry*names;} C1GARecord;
typedef struct {c1atl14Node_t nodes[N];C1GANotifyState notify;C1GANameEntry names[N];} Image;
static Image input,output[2];
static c1agt14Definition_t cod1GenericDefinitions[N];
static c1ago14Prepared_t cod1GenericSourceOrder;
static int cod1EntityActive=1;
static uint64_t cod1EntityEpoch=UINT64_MAX,cod1GenericEpoch=UINT64_MAX,cod1GenericReceipt=1,cod1TurretAnimationReceipt=1;
static void G_Printf(const char*fmt,...){(void)fmt;abort();}
/*HELPERS*/
static unsigned char mask[N],current[N];
static unsigned side,order[2][N],used[2],passes,events;
static int traced(C1GARecord*r,unsigned i,const char*t,size_t len){
 CHECK(!t&&!len&&i<N&&used[side]<N);
 order[side][used[side]++]=i;
 return ActorGenericNameSet(r,i,t,len);
}
/*CLEAR*/
static void test(unsigned root,int dense,int expectedPrepared){
 unsigned i,j,seen=0;
 c1agt14Definition_t*d=cod1GenericDefinitions;
 CHECK(!!ActorCurrentRootPrepared()==expectedPrepared);
 memset(&input,0,sizeof(input));
 for(i=0;i<N;i++){
  c1atl14Node_t*n=input.nodes+i;
  n->currentWeight=(i%11==7)?0.f:1.f;
  if(i==5){uint32_t small=1;memcpy(&n->currentWeight,&small,4);}
  n->phase=.75f;n->oldPhase=.5f;n->rate=1;n->cycle=65535;
  n->goalWeight=(i%3)?1:-0.f;n->remaining=(i%2)?.375f:-0.f;
  input.notify.flags[i].cursor=-1;
  if(i&&(dense||i==root||i==N-1||i%5==2||i%7==3)){
   C1GANameEntry*e=input.names+input.notify.nameCount++;
   e->ordinal=i;memset(e->text,'A'+(i%26),63);e->text[63]=0;
   input.notify.generation[i]=++input.notify.serial;
   input.notify.flags[i].token=(uint16_t)(i+1);
   input.notify.flags[i].cursor=0;
  }
 }
 CHECK(C1AGT14_Valid(d,input.nodes,N));
 C1AGT37_ActivePaths(d,input.nodes,N,mask);
 for(side=0;side<2;side++){
  Image*v=output+side;C1GARecord r={v->nodes,&v->notify,v->names};
  *v=input;used[side]=0;
  if(side)CHECK(ActorNormalClearChildren(&r,root));
  else CHECK(reference(&r,root));
 }
 CHECK(!memcmp(output,output+1,sizeof(Image)));
 CHECK(used[0]==used[1]&&!memcmp(order[0],order[1],used[0]*sizeof(unsigned)));
 /* Independently repeat only the row algebra, re-evaluating the path
    predicate after every direct child and checking the expected order. */
 for(i=1;i<N;i++)if(d[i].parent==root){
  for(j=1;j<N;j++)if(C1AGT14_Descendant(d,j,i)){
   CHECK(seen<used[0]&&order[0][seen++]==j);
   CHECK(C1ATL14_ClearGoal(input.nodes+j,.2f,mask[j]));
  }
  C1AGT37_ActivePaths(d,input.nodes,N,current);
  CHECK(!memcmp(mask,current,N));passes++;
 }
 CHECK(seen==used[0]&&!memcmp(input.nodes,output->nodes,sizeof(input.nodes)));
 events+=seen;
 printf("root=%u dense=%d prepared=%d cancelled=%u names=%u\n",root,dense,expectedPrepared,seen,output->notify.nameCount);
}
static int prepare(unsigned shape){
 unsigned i;c1agt14Definition_t*d=cod1GenericDefinitions;
 memset(d,0,sizeof(cod1GenericDefinitions));
 for(i=1;i<N;i++){
  unsigned parent=0;
  if(shape==0)parent=i==1?0:1; /* maximal width */
  if(shape==1)parent=i<=64?i-1:i==N-1?63:0;
  if(shape==2)parent=i==N-1?N-2:0;
  if(shape==3)parent=i==1?0:i<6?1:i<12?i-4:i%7?6+(i%6):0;
  if(shape==4)parent=i==1?2:i==3?1:0; /* valid, not preparable */
  if(shape==5)parent=i<=65?i-1:0;
  d[i].parent=parent;d[parent].children++;
 }
 return C1AGO14_Prepare(&cod1GenericSourceOrder,d,N,cod1GenericEpoch,cod1GenericReceipt);
}
int main(void){
 CHECK(prepare(0));test(1,1,1);
 CHECK(prepare(1));test(1,0,1);test(63,1,1);
 CHECK(prepare(2));test(N-2,1,1);
 CHECK(prepare(3));test(1,0,1);test(1,1,1);
 cod1TurretAnimationReceipt=2;test(1,0,0);cod1TurretAnimationReceipt=1;
 cod1EntityEpoch=0;test(1,0,0);cod1EntityEpoch=UINT64_MAX;
 CHECK(!prepare(4));test(2,1,0);
 CHECK(!prepare(5)&&!ActorCurrentRootPrepared());
 CHECK(prepare(2));
 CHECK(!C1AGO14_Prepare(&cod1GenericSourceOrder,cod1GenericDefinitions,N,0,1));
 CHECK(!C1AGO14_Prepare(&cod1GenericSourceOrder,cod1GenericDefinitions,N,1,0));
 printf("masks=%u identical removals=%u\n",passes,events);
 return 0;
}
