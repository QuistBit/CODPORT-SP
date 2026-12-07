/* SPDX-License-Identifier: GPL-3.0-or-later
 * Authored outer world/trap/cache fixture. The entire production cg_event.c
 * is included unchanged; all other cgame objects remain production objects.
 * No real engine, PCM registration, GPU, input or campaign acceptance. */
#include "cg_event.c"
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>

void dllEntry(intptr_t (QDECL *)(intptr_t,...));
void C1ImpactFixture(void);
static snapshot_t probeSnapshot;
static animModelInfo_t probeModel;
static centity_t *probeCent;
static entityState_t probeBefore;
static int handles[32],channels[32],entities[32],soundCount,checks,cases;
static int sourceChanges,strictSource,callbackMode,callbackDone,trapFailures;
static int packetTrapChanges,packetEndChanges;
static unsigned long long effectDigest=1469598103934665603ull;
static void check(int ok,const char *label) {
 ++checks;if(!ok){fprintf(stderr,"FAIL case=%d %s\n",cases,label);++trapFailures;}
}
static void digest(int n) {effectDigest^=(unsigned)n;effectDigest*=1099511628211ull;}
static intptr_t QDECL probeTrap(intptr_t code,...) {
 va_list ap;va_start(ap,code);
 if(code==CG_ERROR){fprintf(stderr,"CG_ERROR %s\n",va_arg(ap,const char*));exit(90);}
 if(code==CG_PRINT) {
  const char *text=va_arg(ap,const char*);
  if(callbackMode==1&&!callbackDone&&strstr(text,"ent:")) {
   callbackDone=1;probeCent->currentState.event=EV_NONE;probeCent->currentState.eventParm=7;
  }
 }
 if(code==CG_S_STARTSOUND||code==CG_COD1_STARTALIASESOUND) {
  const void *origin=va_arg(ap,const void*);int e=va_arg(ap,int),c=va_arg(ap,int),h=va_arg(ap,int);
  (void)origin;
  if(soundCount<32){handles[soundCount]=h;channels[soundCount]=c;entities[soundCount]=e;}
  ++soundCount;
  if(memcmp(&probeBefore,&probeCent->currentState,sizeof(probeBefore))) {
   ++sourceChanges;++packetTrapChanges;if(strictSource)check(0,"source packet changed during real effect trap");
  }
  if(callbackMode==2&&!callbackDone) {
   /* Reenter the existing public playerstate entry on a different real centity. */
   centity_t *nested=&cg_entities[81];callbackDone=1;
   nested->currentState.number=81;nested->currentState.clientNum=0;
   nested->currentState.event=EV_GLOBAL_SOUND;nested->currentState.eventParm=4;
   CG_EntityEvent(nested,nested->lerpOrigin);
  }
  if(callbackMode==3&&!callbackDone) {
   callbackDone=1;memset(probeCent,0,sizeof(*probeCent));
   probeCent->currentState.number=80;probeCent->currentState.event=EV_GLOBAL_SOUND;
   probeCent->currentState.eventParm=7;
  }
 }
 va_end(ap);return 0;
}
static void begin(void) {
 int i;memset(&cg,0,sizeof(cg));memset(&cgs,0,sizeof(cgs));
 memset(&probeSnapshot,0,sizeof(probeSnapshot));memset(&probeModel,0,sizeof(probeModel));
 memset(&cg_entities[80],0,sizeof(cg_entities[80]));memset(&cg_entities[81],0,sizeof(cg_entities[81]));
 cg.snap=&probeSnapshot;cg.time=1234;probeSnapshot.serverTime=1200;probeSnapshot.ps.clientNum=0;
 cgs.clientinfo[0].modelInfo=&probeModel;cgs.gametype=GT_SINGLE_PLAYER;
 strcpy(cgs.mapname,"maps/generic_component.bsp");cgs.gameState.dataCount=1;
 for(i=1;i<16;++i){int at=cgs.gameState.dataCount;cgs.gameState.stringOffsets[CS_SOUNDS+i]=at;
  strcpy(cgs.gameState.stringData+at,"fixture.wav");cgs.gameState.dataCount+=(int)strlen("fixture.wav")+1;cgs.gameSounds[i]=1000+i;}
 probeCent=&cg_entities[80];probeCent->currentValid=qtrue;probeCent->currentState.number=80;
 probeCent->currentState.clientNum=0;probeCent->currentState.pos.trType=TR_STATIONARY;
 probeCent->currentState.event=EV_NONE;probeCent->currentState.eventParm=77;
 probeCent->currentState.pos.trBase[0]=1;probeCent->currentState.pos.trBase[1]=2;
 soundCount=0;sourceChanges=0;callbackMode=callbackDone=0;cg_debugEvents.integer=0;
 cg_footsteps.integer=1;cg_brassTime.integer=0;CG_Cod1FootstepsReset();++cases;
}
static void before(void){probeBefore=probeCent->currentState;}
static void invoke(int event,int parameter) {
#ifdef C1_EXPLICIT_ARGS
 CG_EntityEventArgs(probeCent,probeCent->lerpOrigin,event,parameter);
#else
 /* Control adapter exactly supplies the old dispatcher's public inputs.
  * Ring cases below call the real old CG_CheckEvents without this adapter. */
 probeCent->currentState.event=event;probeCent->currentState.eventParm=parameter;
 CG_EntityEvent(probeCent,probeCent->lerpOrigin);
#endif
}
static void sounds(int count,int h,int channel,int entity) {
 int i;check(soundCount==count,"effect count");
 for(i=0;i<soundCount&&i<32;++i){check(handles[i]==h,"effect handle");check(channels[i]==channel,"effect channel");check(entities[i]==entity,"effect entity");digest(handles[i]);digest(channels[i]);digest(entities[i]);}
}
static void packet(void) {
 if(memcmp(&probeBefore,&probeCent->currentState,sizeof(probeBefore)))++packetEndChanges;
#ifdef C1_EXPLICIT_ARGS
 check(!memcmp(&probeBefore,&probeCent->currentState,sizeof(probeBefore)),"full currentState unchanged");
#endif
}
__declspec(dllexport) int C1EventProbe(void) {
 int i,j;static const int pairs[][2]={{0,0},{0,1},{0,2},{0,4},{0,5},{1,4},{2,7},{250,254},{251,255},{254,1},{255,2},{7,0}};
 dllEntry(probeTrap);
#ifdef C1_EXPLICIT_ARGS
 strictSource=1;
#endif
 for(i=0;i<sizeof(pairs)/sizeof(pairs[0]);++i) {
  int prev=pairs[i][0],seq=pairs[i][1],start,n;
  begin();probeCent->previousEventSequence=prev;probeCent->currentState.eventSequence=seq;
  for(j=0;j<MAX_EVENTS;++j){probeCent->currentState.events[j]=EV_GENERAL_SOUND;probeCent->currentState.eventParms[j]=j+1;}
  before();CG_CheckEvents(probeCent);
  start=seq?prev:0;if(seq<start)start-=256;if(seq-start>MAX_EVENTS)start=seq-MAX_EVENTS;n=seq-start;
  check(soundCount==n,"ring prefix/count");
  for(j=0;j<n;++j){check(handles[j]==1001+((start+j)&3),"ring slot order/parameter");check(channels[j]==CHAN_VOICE&&entities[j]==80,"ring destination");digest(handles[j]);digest(channels[j]);digest(entities[j]);}
  check(probeCent->previousEventSequence==seq,"existing 8bit cursor completion");packet();
  soundCount=0;CG_CheckEvents(probeCent);check(!soundCount,"ring exactly once stable source");packet();
 }
 begin();probeCent->currentState.eType=ET_EVENTS+EV_GLOBAL_SOUND;probeCent->currentState.eventParm=3;before();
 CG_CheckEvents(probeCent);sounds(1,1003,CHAN_AUTO,0);packet();soundCount=0;
 CG_CheckEvents(probeCent);check(!soundCount&&probeCent->previousEvent==1,"event-only exactly once");packet();
 begin();before();invoke(EV_GENERAL_SOUND|EV_EVENT_BIT1,2);sounds(1,1002,CHAN_VOICE,80);packet();
 begin();probeCent->currentState.event=EV_GLOBAL_SOUND|EV_EVENT_BIT1;probeCent->currentState.eventParm=3;before();
 CG_EntityEvent(probeCent,probeCent->lerpOrigin);sounds(1,1003,CHAN_AUTO,0);packet();
 for(i=0;i<2;++i) {
  begin();probeCent->currentState.weapon=WP_LUGER;probeCent->currentState.aiChar=1;
  memset(&cg_weapons[WP_LUGER],0,sizeof(cg_weapons[WP_LUGER]));
  cg_weapons[WP_LUGER].flashSound[0]=1101;cg_weapons[WP_LUGER].lastShotSound[0]=1102;
  before();invoke(i?EV_FIRE_WEAPON_LASTSHOT:EV_FIRE_WEAPON,0);sounds(1,i?1102:1101,CHAN_WEAPON,80);packet();
 }
 begin();cgs.media.bookSound=1201;before();invoke(EV_USE_ITEM0+HI_BOOK1,0);sounds(1,1201,CHAN_BODY,80);packet();
 for(i=0;i<C1F_MODES;++i)for(j=1;j<C1F_MATERIALS;++j) {
  C1FootstepCache *cache;int parameter=C1F_TAG|(i<<5)|j;
  begin();cache=&cgFootsteps[i][j];cache->state=1;cache->plan.count=1;cache->sounds[0]=1301;
  cache->plan.variants[0].probability=1;cache->plan.variants[0].volume_min=cache->plan.variants[0].volume_max=1;
  cache->plan.variants[0].pitch_min=cache->plan.variants[0].pitch_max=1;
  before();invoke(EV_COD1_FOOTSTEP,parameter);sounds(1,1301,CHAN_BODY,80);packet();
 }
 for(i=0;i<3;++i) {
  begin();C1ImpactFixture();probeCent->currentState.time2=COD1_IMPACT_TAG|CI_KNOWN;
  probeCent->currentState.frame=0;probeCent->currentState.eventParm=-1;
  if(i==2){probeCent->currentState.eType=ET_EVENTS+EV_COD1_TURRET_IMPACT;probeCent->currentState.weapon=C1TS_WEAPON_CLASS;}
  before();invoke(i==2?EV_COD1_TURRET_IMPACT:EV_BULLET_HIT_WALL,i?NUMVERTEXNORMALS-1:0);
  sounds(1,1401,CHAN_AUTO,ENTITYNUM_WORLD);packet();
 }
 begin();before();invoke(EV_EFFECT,0);sounds(0,0,0,0);packet();
 begin();cgs.clientinfo[0].modelInfo=NULL;before();invoke(EV_GENERAL_SOUND,1);sounds(0,0,0,0);packet();
#ifdef C1_EXPLICIT_ARGS
 check(!packetTrapChanges&&!packetEndChanges,"common calls leave packet exact at every observed boundary");
#else
 check(packetTrapChanges>0&&packetEndChanges>0,"control reproduces transient and retained packet mutation");
#endif
 printf("COMMON cases=%d checks=%d digest=%016llx trap_packet_changes=%d end_packet_changes=%d\n",cases,checks,effectDigest,packetTrapChanges,packetEndChanges);
#ifdef C1_EXPLICIT_ARGS
 /* These callback cases target local arguments, not ring owner/cursor lifetime. */
 begin();before();callbackMode=2;invoke(EV_GENERAL_SOUND,1);
 check(soundCount==2&&handles[0]==1001&&handles[1]==1004&&channels[1]==CHAN_AUTO,"nested public entry has independent arguments");packet();
 begin();before();strictSource=0;callbackMode=1;cg_debugEvents.integer=1;
 invoke(EV_GENERAL_SOUND,1);check(callbackDone&&soundCount==1&&handles[0]==1001,"entry arguments survive callback edit");
 check(probeCent->currentState.event==EV_NONE&&probeCent->currentState.eventParm==7,"callback edits not restored over");
 begin();before();callbackMode=3;invoke(EV_GENERAL_SOUND,1);
 check(callbackDone&&soundCount==1&&probeCent->currentState.event==EV_GLOBAL_SOUND&&probeCent->currentState.eventParm==7,"direct dispatch never restores retired source event fields");
 check(CG_Cod1BulletImpactEvent(&probeBefore,1)==qfalse,"untagged impact refusal preserved");
#endif
 printf("RESULT cases=%d checks=%d failures=%d\n",cases,checks,trapFailures);
 return trapFailures?1:0;
}
