/* No writes to the original headers. Synthetic hidden rows only. */
#include <stdio.h>
#include <stdlib.h>
#include <fcntl.h>
#include <io.h>
#define C1AAW14_PRIVATE_TREE 1
#include "cod1_actor_aim_weight14.h"
#define CHECK(v) do { if(!(v)){printf("line %d\n",__LINE__);return 1;} } while(0)
enum {COUNT=2078};
static c1agt14Definition_t d[COUNT];
static c1atl14Node_t n[COUNT];
static unsigned row[96];
static float F(unsigned x){float y;memcpy(&y,&x,4);return y;}
static int same(unsigned start){
 for(unsigned i=0;i<5;i++){
  const c1atl14Node_t *p=n+row[i+20];const unsigned *q=row+start+4*((i+3)%5);
  if(memcmp(&p->currentWeight,q,4)||memcmp(&p->goalWeight,q+1,4)||
     memcmp(&p->phase,q+2,4)||p->cycle!=q[3])return 0;
 }
 return 1;
}
int main(void){
 static const unsigned path[]={254,5,4,0};
 unsigned observed[6]={0};
 CHECK(_setmode(_fileno(stdin),_O_BINARY)!=-1);
 CHECK(fread(d,sizeof(*d),COUNT,stdin)==COUNT);
 for(unsigned sample=0;sample<28;sample++){
  CHECK(fread(row,4,96,stdin)==96&&row[0]==sample+1);
  for(unsigned arm=0;arm<6;arm++)for(unsigned marker=0;marker<2;marker++){
   memset(n,0,sizeof(n));
   for(unsigned j=0;j<COUNT;j++)n[j].rate=1;
   for(unsigned i=0;i<5;i++){
    c1atl14Node_t *p=n+row[i+20];unsigned *q=row+35+4*((i+3)%5);
    p->currentWeight=F(q[0]);p->goalWeight=F(q[1]);p->phase=F(q[2]);p->cycle=q[3];
    if(marker){p->oldPhase=.25f;p->oldCycle=7;}
   }
   for(unsigned k=0;k<4;k++){
    n[path[k]].currentWeight=arm==k+1||arm==5?0:1;
    n[path[k]].goalWeight=arm==5?0:1;
   }
   CHECK(C1AGT14_Valid(d,n,COUNT)&&same(35));
   for(unsigned i=0;i<2;i++){
    unsigned leaf=row[20+i];
    CHECK(C1AGT14_SetAnim(d,n,COUNT,leaf,F(row[28]),F(row[29]),F(row[30]),0));
    int reset=!C1AGT14_Active(d,n,COUNT,leaf);
    CHECK(reset==(arm>=1&&arm<=4));
    if(!marker)observed[arm]+=reset;
    CHECK(n[leaf].oldPhase==(marker&&!reset?.25f:0)&&n[leaf].oldCycle==(marker&&!reset?7:0));
   }
   CHECK(same(55));
   for(unsigned j=0;j<3;j++){
    unsigned target=row[22+j];
    CHECK(d[target].children);
    CHECK(C1AAW14_SetWeight(d,n,COUNT,target,F(row[25+j]),.05f,1));
    CHECK(n[target].oldPhase==(marker?.25f:0)&&n[target].oldCycle==(marker?7:0));
   }
   CHECK(same(75)&&C1AGT14_Valid(d,n,COUNT));
  }
 }
 CHECK(fgetc(stdin)==EOF);
 printf("28 isolated inputs x 6 ancestor states x 2 old-time markers. Inactive leaf decisions");
 for(unsigned i=0;i<6;i++)printf(" %u",observed[i]);
 puts(". Identical recorded fields.");return 0;
}
