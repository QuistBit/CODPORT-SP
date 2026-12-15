/* Project the original two-row control onto independently owned dense and
 * sparse records. An actual packet count, never a payload byte, is the bound. */
#include <stdio.h>
#include <io.h>
#include <fcntl.h>
#include <assert.h>
#include "cod1_xanim_clock.h"
static const c1agt14Definition_t d[2]={{.children=1},{.parent=0}};
static const unsigned order[2]={0,1};
static c1agf14Topology_t top;
static c1agc14Step_t dense,sparse;
static c1anm14Metadata_t meta,bad;
static unsigned bits(float x){unsigned y;memcpy(&y,&x,4);return y;}
static void negative(c1ar14Root_t*r){
 c1ar14Note_t saved=r->notes[0];unsigned i;
 assert(r->noteCount);
 memset(r->notes[0].name,42,128);
 memset(&bad,0xa5,sizeof(bad));assert(!C1AGM14_Build(r,&bad));
 for(i=0;i<sizeof(bad);i++)assert(((const unsigned char*)&bad)[i]==0xa5);
 r->notes[0]=saved;r->notes[0].frame=(uint16_t)(r->intervals+1);assert(!C1AGM14_Build(r,&bad));r->notes[0]=saved;
 bad=meta;bad.notes[0].token=0;assert(!C1AGM14_Valid(&bad));
 bad=meta;bad.payload[bad.count-1][0]=0;assert(!C1AGM14_Valid(&bad));
 bad=meta;memset(bad.payload[0],42,128);assert(!C1AGM14_Valid(&bad));
 if(!r->intervals){
  bad=meta;bad.notes[0].phase=.5f;assert(!C1AGM14_Valid(&bad));
  bad=meta;bad.loop=1;assert(!C1AGM14_Valid(&bad));
 }
}
static unsigned handle(const c1agc14Event_t*e){
 unsigned i;
 assert(e->node==1&&e->notify==42);
 if(!e->leaf){assert(!e->payload);return 64;}
 assert(e->leaf==1&&e->payload&&e->payload<=meta.count);
 if(!strcmp(meta.payload[e->payload-1],"end"))return 64;
 for(i=0;i<e->payload;i++)if(!strcmp(meta.payload[e->payload-1],meta.payload[i]))return 80+i;
 abort();
}
static void play(c1ar14Root_t*r){
 c1atl14Node_t nodes[2]={0};
 c1afl14State_t flags[2]={0};
 const c1anm14Metadata_t *resources[2]={NULL,&meta};
 float rates[2]={0,0};
 c1XAnimTxn_t tx;c1XAnimTree_t tree={0};
 unsigned limit,tick,i,attempt;
 assert(C1AGM14_Build(r,&meta));negative(r);
 rates[1]=meta.frequency;
 assert(C1XAnimInit(&tree,d,&top));
 assert(C1XAnimStart(&tx,&tree));
 for(i=0;i<2;i++){
  c1XAnimRow_t*p=C1XAnimEnsure(&tx,i,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS);
  assert(p);
  nodes[i].currentWeight=nodes[i].goalWeight=nodes[i].rate=1;
  flags[i].token=i?42:0;
  flags[i].cursor=i?0:-1;
  p->server=nodes[i];p->flag=flags[i];
 }
 assert(C1XAnimCommit(&tx));
 limit=r->intervals?(r->intervals*20+r->fps-1)/r->fps:3;
 for(tick=1;tick<=limit;tick++){
  assert(C1XAnimStart(&tx,&tree));
  for(i=0;i<2;i++){
   c1XAnimRow_t*p=C1XAnimEdit(&tx,i);assert(p);
   nodes[i].oldPhase=nodes[i].phase;nodes[i].oldCycle=nodes[i].cycle;
   p->server.oldPhase=p->server.phase;p->server.oldCycle=p->server.cycle;
   assert(C1ATL14_AdvanceWeight(&nodes[i],.05f)&&C1ATL14_AdvanceWeight(&p->server,.05f));
  }
  assert(C1XAnimCommit(&tx));
  for(attempt=0;attempt<16;attempt++){
   const c1XAnimRow_t*p;
   assert(C1AGC14_Advance(d,nodes,flags,&top,resources,rates,.05f,1,1,&dense));
   assert(C1XAnimStart(&tx,&tree));
   assert(C1XAnimStep(&tx,resources,rates,.05f,1,1,&sparse));
   assert(C1XAnimCommit(&tx));
   p=C1XAnimGet(&tree,1);
   assert(p&&bits(p->server.phase)==bits(nodes[1].phase)&&bits(p->server.oldPhase)==bits(nodes[1].oldPhase));
   assert(p->flag.cursor==flags[1].cursor&&p->flag.token==flags[1].token);
   assert(dense.count==sparse.count&&dense.resume==sparse.resume&&bits(dense.usedDt)==bits(sparse.usedDt));
   printf("%u %u %u %u %u %u %u",tick,attempt,dense.resume,bits(dense.usedDt),(unsigned)(uint16_t)flags[1].cursor,
          bits(nodes[1].phase),bits(nodes[1].oldPhase));
   for(i=0;i<dense.count;i++){
    assert(!memcmp(&dense.event[i],&sparse.event[i],sizeof(dense.event[i])));
    printf(" %u",handle(dense.event+i));
   }
   puts("");
   if(!dense.resume)break;
  }
  assert(attempt<16);
 }
 C1XAnimDestroy(&tree);
}
int main(void){
 unsigned len;
 assert(_setmode(_fileno(stdin),_O_BINARY)>=0&&C1AGF14_Build(d,2,order,&top));
 while(fread(&len,1,4,stdin)==4){
  unsigned char*data;c1ar14Root_t*r=NULL;
  if(!len)return 0;
  assert(len<C1AR14_CLIP_LIMIT&&(data=malloc(len))!=NULL);
  assert(fread(data,1,len,stdin)==len&&C1AR14_Decode(data,len,&r));
  free(data);play(r);C1AR14_Free(r);
 }
 return 1;
}
