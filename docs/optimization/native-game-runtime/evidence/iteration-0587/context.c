/* Synthetic five-node graph. The production late owner pass, live methods,
 * target sight adapter, record rings and map guards run in g_spawn.c.
 * Only outer Session authorizations and the two ENGINE providers use
 * controlled values. The actual composed Session is exercised separately. */
#define gsc_session_postcohort_native_scope testScope
#define gsc_session_postcohort_graph_current testCurrent
#define gsc_session_postcohort_graph_map_matches testMap
#define gsc_session_postcohort_graph_script_current testScript
#define gsc_session_running_path_graph testRunning
#include "g_spawn.c"
#include <assert.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
void dllEntry(int(QDECL*)(int,...));
void beginEntities(unsigned);
void replaceEntity(unsigned);
static unsigned groups,graphs,sights,edges,scans;
static int guard,phase,permit,mode,mutation,ncalls,hits,reads,states,bad;
static unsigned char sessionTag,trace[60][4];
static GscSession*owner=(GscSession*)&sessionTag;
static GscEntityRef refs[6];
static FILE *expected,*calls;
static int exact(const GscSession*s,uint64_t id,uint64_t receipt){
 return s==owner&&id==41&&receipt==917;
}
int testScope(GscSession*s,uint64_t id,uint64_t receipt,const void*token,int step){
 return exact(s,id,receipt)&&token==&guard&&step==phase;
}
int testCurrent(GscSession*s,uint64_t id,uint64_t receipt){
 return permit&&exact(s,id,receipt)&&(phase==1||phase==2);
}
int testRunning(const GscSession*s,uint64_t id,uint64_t receipt){
 return permit&&exact(s,id,receipt)&&phase==4;
}
int testMap(GscSession*s,uint64_t id,uint64_t receipt,const GscMapExecutionCertificate*c){
 return testCurrent(s,id,receipt)&&c&&c->receipt==cod1NodeEpoch&&c->current(c->receipt)==1;
}
int testScript(GscSession*s,uint64_t id,uint64_t receipt,GscNodeScriptRef ref){
 return testCurrent(s,id,receipt)&&ref.cache==8;
}
static int methodCurrent(void*p){return permit&&p==&guard;}
static int selected(int i,int j,int slot){
 if(!mode)return 0;
 if(mode==1)return i==0&&j==1&&slot==145;
 if(mode==2)return 1;
 if(mode==3)return (i+j)%3==1;
 return (3*i+7*j+5*slot)%8<3;
}
static int point(const float*v){
 int i=(int)v[0]-10;
 assert(0<=i&&i<5&&v[0]==i+10&&v[1]==10*i+1&&v[2]==3*i+2);
 return i;
}
static int QDECL service(int command,...){
 va_list args;int rc=0;va_start(args,command);
 if(command==G_COD1_NAVIGATION_RESOURCE){
  const cod1NavigationRequest_t*q=va_arg(args,const cod1NavigationRequest_t*);
  cod1NavigationResource_t*out=va_arg(args,cod1NavigationResource_t*);
  assert(q->version==1&&q->bytes==sizeof(*q)&&q->operation==COD1_NAV_CURRENT);
  assert(q->incarnation==cod1NodeResource.incarnation&&q->length==cod1NodeResource.length);
  assert(!va_arg(args,void*)&&!va_arg(args,unsigned));
  *out=cod1NodeResource;reads++;rc=1;
  if(mutation==13&&ncalls==13)out->incarnation++;
 }else if(command==G_COD1_PATH_SIGHT){
  const cod1PathSightQuery_t*q=va_arg(args,const cod1PathSightQuery_t*);
  int *out=va_arg(args,int*),i=point(q->start),j=point(q->end),hit=selected(i,j,q->slot);
  assert(q->version==COD1_SPATIAL_VERSION&&q->bytes==sizeof(*q)&&q->expectedContents==CONTENTS_SOLID);
  assert(!q->actor.epoch&&!q->actor.generation&&!q->actor.slot&&!q->actor.lease);
  assert(ncalls>=0&&ncalls<60&&q->slot==(unsigned)(ncalls<45?145+ncalls/15:145));
  trace[ncalls][0]=(unsigned char)q->slot;trace[ncalls][1]=(unsigned char)i;
  trace[ncalls][2]=(unsigned char)j;trace[ncalls][3]=(unsigned char)hit;
  *out=hit?-1:0;rc=COD1_SPATIAL_OK;hits+=hit;ncalls++;
  if(ncalls==13)switch(mutation){
   case 1:replaceEntity(145);break;
   case 2:replaceEntity(147);break;
   case 3:g_entities[146].r.currentOrigin[1]++;break;
   case 4:g_entities[146].s.modelindex++;break;
   case 5:level.time++;break;
   case 6:level.num_entities--;break;
   case 7:level.spawning=1;break;
   case 8:level.restarted=1;break;
   case 9:cod1PathEntities[149].flags=0;break;
   case 10:permit=0;break;
   case 11:G_Cod1NodeGraphStageClear();break;
   case 12:cod1NodeEpoch++;break;
   case 14:*out=1;break;
   case 15:rc=COD1_SPATIAL_UNAVAILABLE;break;
   case 16:g_entities[146].r.linked=0;break;
   case 17:g_entities[146].r.contents=0;break;
   case 18:g_entities[147].spawnflags=0;break;
   case 19:cod1PathEntities[146].projected=1;break;
   case 20:cod1PathEntities[147].kind=1;break;
   case 21:g_entities[145].s.eType=ET_GENERAL;break;
   case 22:g_entities[149].inuse=0;break;
   case 23:cod1PathWorldPhase=C1_NODE_PLACING;break;
   case 24:cod1PlacementReceipt=4;break;
   case 25:cod1NodeWorldReceipt=5;break;
  }
 }else if(command==G_PRINT){
  const char*line=va_arg(args,const char*);
  if(!strncmp(line,"[E0589 ",7)){
   if(strstr(line,"[E0589 group]")){assert(!ncalls);groups++;}
   else if(strstr(line,"[E0589 graph]")){assert(mutation>0&&mutation<=33);graphs++;}
   else if(strstr(line,"[E0589 sight]")){
    assert(ncalls==13&&mutation==15&&strstr(line,"slot=145 ")&&strstr(line,"model=26 "));
    assert(strstr(line," s=")&&strstr(line," e=")&&strstr(line," o=")&&strstr(line," a="));sights++;
   }
   else if(strstr(line,"[E0589 edge]")){
    assert(strstr(line,"after slot=145 ")&&ncalls==13&&strstr(line,"done=12 ")&&mutation<=25);
    edges++;
   }
   else if(strstr(line,"[E0589 scan]")){
    assert(ncalls==13&&mutation<=25&&strstr(line,"phase=2 status=-4 ")&&strstr(line,"done=12 "));scans++;
   }
   else abort();
  }else{
   assert(!strncmp(line,"[Campaign] late owners=",23)||!strncmp(line,"[late path]",11));
   if(mutation==26)g_entities[147].r.currentAngles[0]++;
  }
 }else {printf("unknown service %d\n",command);abort();}
 va_end(args);return rc;
}
static void init(int id){
 static char names[6][8];C1DPGraphCandidate*g;int i,k;
 assert(!cod1GraphStaged&&!cod1GraphReceipt&&!cod1GraphBusy&&!cod1GraphLatePin.active);
 cod1PathWorldPhase=0;cod1PlacementReceipt=cod1NodeWorldReceipt=0;
 memset(&level,0,sizeof(level));memset(g_entities,0,sizeof(g_entities));Cod1PathEntitiesReset();
 level.num_entities=151;level.time=17050;g_cod1MapEntities=qtrue;g_gametype.integer=GT_SINGLE_PLAYER;
 beginEntities(77+id);
 cod1NodeEpoch=id+800;cod1NodeOwnerEpoch=G_Cod1EntityMapEpoch();cod1NodeCount=5;
 cod1NodeReady=1;cod1NodeInvalid=cod1NodeCancelled=0;
 cod1NodeResource=(cod1NavigationResource_t){1,sizeof(cod1NodeResource),900+id,128,0};
 assert(Cod1NodeAvailable());cod1GraphResource=cod1NodeResource;
 cod1GraphPrepared=calloc(1,sizeof(*cod1GraphPrepared));assert(cod1GraphPrepared);
 cod1GraphPrepared->count=5;cod1GraphPrepared->sessionId=41;cod1GraphPrepared->registryEpoch=cod1NodeEpoch;
 cod1GraphPrepared->scripts=calloc(5,sizeof(*cod1GraphPrepared->scripts));assert(cod1GraphPrepared->scripts);
 cod1GraphPrepared->scripts[3].cache=8;
 g=cod1GraphStaged=calloc(1,sizeof(*g));assert(g);g->count=5;g->linkCount=15;
 g->nodes=calloc(5,sizeof(*g->nodes));g->links=calloc(15,sizeof(*g->links));
 g->blockRecords=calloc(C1NS_POOL_COUNT,sizeof(*g->blockRecords));
 assert(g->nodes&&g->links&&g->blockRecords&&C1NS_PoolInit(g->blockRecords,C1NS_POOL_COUNT));
 for(i=0;i<5;i++){
  C1DPNode*n=&g->nodes[i];n->first=3*i;n->count=n->active=3;
  VectorSet(n->origin,10+i,10*i+1,3*i+2);
  for(k=0;k<3;k++){
   C1DPLink*l=&g->links[3*i+k];l->target=(uint16_t)((i+k+1)%5);
   l->flags=(uint8_t)(9+k);l->payload[0]=0x871000+i;l->payload[1]=0xa10000+k;
  }
 }
 for(i=0;i<6;i++){
  int slot=145+i;gentity_t*e=g_entities+slot;
  e->s.number=slot;e->inuse=1;e->r.linked=e->r.bmodel=qtrue;e->r.contents=CONTENTS_SOLID;
  e->s.eType=ET_MOVER;e->s.modelindex=26+i;e->classname="script_brushmodel";
  sprintf(names[i],"*%d",e->s.modelindex);e->model=names[i];e->spawnflags=1;
  assert(G_Cod1EntityCapture(e,&refs[i])&&Cod1PathEntityBrushBorn(e,&refs[i],1));
 }
 /* The two one-bit control rows check only the scan filter. */
 cod1PathEntities[148].flags=0x1000;cod1PathEntities[149].flags=0x2000;g_entities[150].inuse=0;
 cod1GraphPublished=1;cod1GraphReceipt=917;cod1GraphTopologyRevision=1;
 phase=1;permit=1;ncalls=hits=reads=0;
}
static void compare(const void*memory,size_t count){
 unsigned char bytes[16384];
 assert(count<=sizeof(bytes)&&fread(bytes,1,count,expected)==count);
 if(memcmp(memory,bytes,count)){
  size_t i=0;while(i<count&&bytes[i]==((const unsigned char*)memory)[i])i++;
  printf("state=%d length=%u offset=%u native=%u candidate=%u\n",states,(unsigned)count,
    (unsigned)i,bytes[i],((const unsigned char*)memory)[i]);abort();
 }
}
static void sample(void){
 C1DPGraphCandidate*g=cod1GraphStaged;int i;
 assert(g&&g->owners&&g->ownerCount==151&&sizeof(C1DPOwner)==12);
 for(i=0;i<5;i++)compare(&g->nodes[i].active,2);
 compare(g->links,180);compare(g->blockRecords,16384);compare(g->owners+145,60);states++;
}
static void run(int id){
 const int event[6]={146,146,145,-145,147,145};const int counts[5]={0,1,45,15,17};
 int ok,k;uint64_t token;char err[256]={0};
 init(id);assert(!G_Cod1NodeGraphPostCohortInitialOwners(owner,42,917,&guard));
 assert(!G_Cod1NodeGraphPostCohortInitialOwners(owner,41,917,&bad));
 if(mutation==27)g_entities[146].spawnflags=0;
 if(mutation==28)g_entities[149].classname=NULL,cod1PathEntities[149].flags=0x3000;
 if(mutation==29)cod1PathEntities[146].present=0;
 if(mutation==30)g_entities[146].model="*9";
 if(mutation==31)g_entities[147].r.bmodel=0;
 if(mutation==32)cod1PathEntities[147].flags=0xb000;
 if(mutation==33)level.restarted=1;
 ok=G_Cod1NodeGraphPostCohortInitialOwners(owner,41,917,&guard);
 assert(cod1GraphBusy&&cod1GraphLatePin.active);
 token=cod1GraphLatePin.world;
 if(mutation==34)replaceEntity(147);
 if(mutation==35)permit=0;
 if(mutation==36)level.time++;
 phase=2;
 if(ok)ok=G_Cod1NodeGraphPostCohortCurrent(owner,41,917,&guard);
 if(mutation==37)cod1NodeEpoch++;
 if(mutation==38)G_Cod1NodeGraphStageClear();
 if(mutation==39)ok=0;
 phase=3;
 assert(!G_Cod1NodeGraphPostCohortEnd(owner,41,917,&bad,1));
 ok=G_Cod1NodeGraphPostCohortEnd(owner,41,917,&guard,ok);
 assert(!cod1GraphBusy&&!cod1GraphLatePin.active&&!G_Cod1LateDisconnectHeld(token));
 assert(!G_Cod1NodeGraphPostCohortEnd(owner,41,917,&guard,1));
 if(mutation){
  if(ok||cod1GraphPublished||cod1GraphReceipt||cod1GraphStaged||cod1GraphPrepared){
   printf("published after mutation=%d\n",mutation);abort();
  }
  if(mutation<=25)assert(ncalls==13);
  if(mutation>=27&&mutation<=33)assert(!ncalls);
  bad++;return;
 }
 assert(ok&&ncalls==45&&hits==counts[mode]&&reads>90&&cod1GraphTopologyRevision==2);
 phase=4;sample();
 for(k=0;k<6;k++){
  int slot=abs(event[k]);GscEntityRef*ref=refs+slot-145;
  level.time=17100+50*k;
  assert(event[k]<0?G_Cod1NodeGraphDisconnectPaths(owner,41,ref,level.time,err,sizeof(err),methodCurrent,&guard):
             G_Cod1NodeGraphConnectPaths(owner,41,ref,err,sizeof(err),methodCurrent,&guard));
  sample();
 }
 assert(ncalls==60&&fwrite(trace,1,sizeof(trace),calls)==sizeof(trace));
 printf("mode=%d hits=%d calls=%d reads=%d states=%d\n",mode,counts[mode],ncalls,reads,states);
 replaceEntity(145);
 assert(!G_Cod1NodeGraphConnectPaths(owner,41,&refs[0],err,sizeof(err),methodCurrent,&guard));
 assert(G_Cod1EntityCapture(g_entities+145,&refs[0]));
 assert(!G_Cod1NodeGraphConnectPaths(owner,41,&refs[0],err,sizeof(err),methodCurrent,&guard));
 G_Cod1NodeGraphStageClear();
}
/* Exercise the exact pair and order check in the native bridge. Both
 * map paths are genuine function identities. These are not live BSP rows. */
static GscSessionActorBootstrapHost accepted;
static void checkPair(unsigned n,int bits,int change){
 GscSessionActorBootstrapHost*selected=&cod1ActorPrefixHost;
 GscSessionActorBootstrapHost*host=&accepted;
 unsigned i,rows=n;int ok;
 memset(&cod1ActorPrefix,0,sizeof(cod1ActorPrefix));
 memset(selected,0,sizeof(*selected));memset(&accepted,0,sizeof(accepted));
 cod1ActorPrefix.selected=cod1ActorPrefix.constructionComplete=1;
 cod1ActorPrefix.receipt=UINT64_C(0x100000005);
 cod1ActorPrefix.placedRows=n;selected->placed_count=host->placed_count=n;
 selected->construct=(bits&1)?Cod1ActorPrefixConstruct:Cod1ActorPrefixAdoptBsp;
 host->construct=(bits&2)?Cod1ActorPrefixConstruct:Cod1ActorPrefixAdoptBsp;
 selected->map_certificate.current=(bits&4)?Cod1ActorPrefixCurrent:Cod1ActorBspCohortCurrent;
 host->map_certificate.current=(bits&8)?Cod1ActorPrefixCurrent:Cod1ActorBspCohortCurrent;
 selected->map_certificate.receipt=host->map_certificate.receipt=cod1ActorPrefix.receipt;
 selected->run=(bits&16)?NULL:Cod1ActorPrefixRun;host->run=(bits&32)?NULL:Cod1ActorPrefixRun;
 for(i=0;i<n;i++){
  GscEntityRef*ref=&cod1ActorPrefix.rows[i].entity;
  ref->epoch=UINT64_C(0x200000013);ref->slot=512+3*i;ref->generation=101+i;
  selected->placed[i]=host->placed[i]=*ref;
 }
 switch(change){
 case 1:cod1ActorPrefix.selected=0;break;
 case 2:cod1ActorPrefix.constructionComplete=0;break;
 case 3:cod1ActorPrefix.receipt=0;break;
 case 4:cod1ActorPrefix.placedRows--;break;
 case 5:selected->placed_count--;break;
 case 6:host->placed_count--;break;
 case 7:selected->placed_cohort=1;break;
 case 8:host->placed_cohort=1;break;
 case 9:selected->map_certificate.receipt=5;break;
 case 10:host->map_certificate.receipt=5;break;
 case 11:selected->placed[n-1].epoch=19;break;
 case 12:selected->placed[n-1].slot++;break;
 case 13:selected->placed[n-1].generation++;break;
 case 14:host->placed[n-1].epoch=19;break;
 case 15:host->placed[n-1].slot++;break;
 case 16:host->placed[n-1].generation++;break;
 case 17:cod1ActorPrefix.rows[n-1].entity.generation++;break;
 case 18:rows=0;break;
 case 19:rows=UINT32_MAX;break;
 case 20:host=NULL;break;
 case 21:host->map_certificate.current=NULL;break;
 case 22:selected->map_certificate.current=NULL;break;
 case 23:host->construct=NULL;break;
 case 24:selected->construct=NULL;break;
 case 25:if(n>1){GscEntityRef tmp=host->placed[0];host->placed[0]=host->placed[n-1];host->placed[n-1]=tmp;}else return;break;
 case 26:if(n>1){GscEntityRef tmp=selected->placed[0];selected->placed[0]=selected->placed[n-1];selected->placed[n-1]=tmp;}else return;break;
 }
 ok=Cod1ComposedOwnerIdentity(host,rows);
 assert(ok==(!change&&!bits));
 if(ok){
  /* A correct pair alone still cannot reach the pass or arm the graph. */
  phase=1;
  assert(!G_Cod1ComposedOwnerStep(owner,41,917,&guard,host,rows,1,0));
  assert(!cod1GraphBusy&&!cod1GraphLatePin.active);
  cod1ActorPrefix.runComplete=1;cod1AiDomain.complete=1;cod1ActorPrefix.returnedRows=n;
  assert(!G_Cod1ComposedOwnerStep(owner,41,917,&guard,host,rows,1,0));
  assert(!cod1GraphBusy&&!cod1GraphLatePin.active);
  cod1AiDomain.complete=0;
 }
}
static void pairs(void){
 unsigned k;int bits,j;
 unsigned counts[3]={1,2,COD1_ACTOR_CAPACITY};
 assert(COD1_ACTOR_CAPACITY>2&&COD1_ACTOR_CAPACITY<=GSC_AI_ARRAY_CAPACITY);
 for(k=0;k<3;k++){
  for(bits=0;bits<64;bits++)checkPair(counts[k],bits,0);
  for(j=1;j<=26;j++)checkPair(counts[k],0,j);
 }
 memset(&cod1ActorPrefix,0,sizeof(cod1ActorPrefix));memset(&cod1ActorPrefixHost,0,sizeof(cod1ActorPrefixHost));
 puts("BSP identity admitted=3 mixed=189 drift=76 missing_live=6");
}
int main(int argc,char**argv){
 _set_error_mode(_OUT_TO_STDERR);setbuf(stdout,NULL);dllEntry(service);pairs();
 assert(argc==2);expected=fopen("../iteration-0585/expected.bin","rb");calls=fopen(argv[1],"wb");assert(expected&&calls);
 for(mode=0;mode<5;mode++)run(mode);
 assert(fgetc(expected)==EOF&&!ferror(expected));fclose(expected);fclose(calls);
 mode=2;for(mutation=1;mutation<=39;mutation++)run(4+mutation);
 printf("observers groups=%u graphs=%u sights=%u edges=%u scans=%u\n",groups,graphs,sights,edges,scans);
 assert(groups==6&&graphs==33&&sights==1&&edges==25&&scans==25);
 assert(states==35&&bad==39);puts("PASS states=35 calls=300 rejected=39 stale=10");return 0;
}
