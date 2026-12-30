"""Verify native declaration handoff and every live setting with real profile tables."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
CAMPAIGN = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
PRELUDE = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "g_cod1_campaign_lane47.h"
#define COD1_CAMPAIGN_PROGRAM_READER 1
#include "g_cod1_declaration_trees.h"
#define MAX_CVAR_VALUE_STRING 256
#define GSC_SESSION_COMPILED 1
#define GT_SINGLE_PLAYER 1
typedef struct {int state,busy,has_program,has_runtime;uint64_t session_id;} GscSessionSnapshot;
typedef int GscSession;
static GscSession pool[2],*gscTestSession;
static struct {int spawning,restarted,time,num_entities;} level;
static struct {int integer;} g_gametype;
static int gscTestPreparingEarly,gscTestStopRequested,valid,bsp,ready,mode,which,reads,counts[C1CP47_K_COUNT];
static uint64_t epoch,gscTestId;
static int legacyCapture,longNative;
static unsigned flipAt;
static void mutate_seal(void);
static c1cp47Owner gscCampaignOwner47;
static uint64_t G_Cod1EntityMapEpoch(void){return epoch;}
static unsigned laneReads;
static int GscCampaignLane47(void){
 ++laneReads;
 return C1CP47_Lane(&gscCampaignOwner47,epoch,g_gametype.integer==GT_SINGLE_PLAYER,bsp,level.restarted);
}
static int GscVehicleMapCurrent(uint64_t e){
 return epoch==e&&ready&&bsp&&g_gametype.integer==GT_SINGLE_PLAYER&&!level.spawning&&!level.restarted;
}
static int G_Cod1GscFeature47(c1cp47Feature feature);
static unsigned imageChecks,ownerChecks;
static unsigned char *delayed;
static int native(void*u,uint64_t e,uint64_t r){
 ++ownerChecks;
 if(delayed){*delayed^=1;delayed=NULL;}
 return !u&&e==epoch&&r==17&&valid;
}
static int custom(void*u,uint64_t e,uint64_t r){return ready&&native(u,e,r);}
int G_Cod1NativeProgramReader(int(*fn)(void*,uint64_t,uint64_t),void*u){
 return fn==native&&!u;
}
static int GscCampaignProgramCurrent(uint64_t);
static void config(const char*name,char*out,int cap){
 const char*value=!strcmp(name,"mapname")?"pathfinder":"1";
 if(legacyCapture){
  assert(cap==MAX_CVAR_VALUE_STRING||cap==C1DT45_READ_CAPACITY);
  if(!strcmp(name,"g_cod1GscFloat32RandomFloat")||!strcmp(name,"g_cod1GscDeclarationTrees")){
   out[0]='1';out[1]=0;
  }else{
   memset(out,'k',cap-1);out[cap-1]=0;
  }
  ++reads;return;
 }
 unsigned k;
 for(k=C1CP47_K_MAP;k<C1CP47_K_COUNT;k++)if(!strcmp(name,C1CP47_KeyName(k)))break;
 assert(k<C1CP47_K_COUNT);
 ++reads;++counts[k];
 if(which==(int)k){
  switch(mode){
  case 1:value="2";break;
  case 2:memset(out,65,cap);return;
  case 3:++level.time;break;
  case 4:++level.num_entities;break;
  case 5:valid=0;break;
  case 6:ready=0;break;
  case 7:gscTestSession=pool+1;break;
  case 8:gscTestId++;break;
  case 9:gscCampaignOwner47.native=0;break;
  case 10:level.restarted=1;break;
  case 11:gscTestStopRequested=1;break;
  case 12:gscTestPreparingEarly=1;break;
  case 13:assert(!GscCampaignProgramCurrent(epoch));break;
  case 14:epoch++;break;
  case 15:bsp=0;break;
  case 16:g_gametype.integer=0;break;
  case 17:level.spawning=1;break;
  case 18:gscCampaignOwner47.profile=(c1cp47Profile)0;break;
  case 19:mutate_seal();break;
  }
 }
 assert(strlen(value)<(size_t)cap);memcpy(out,value,strlen(value)+1);
}
static void GscConfigString47(unsigned key,char*out,int cap){
 if(longNative&&key==C1CP47_F_MODE){
  assert(cap==MAX_CVAR_VALUE_STRING);
  memcpy(out,"430",4);return;
 }
 C1CP47_LaneString(C1CP47_MapOwnedKey(key)?GscCampaignLane47():-1,gscCampaignOwner47.profile,key,out,cap,config);
}
/* The control import is selected separately from the native owner.
 * An older engine always returns -1 from its local GAME wrapper. */
#include "cod1_program_controls.h"
/* The negotiated path uses the real GAME dispatcher and ENGINE
 * comparison against a small lookup table. The callback provider below
 * has no such contract, even when it happens to reply 1. */
#include <stdarg.h>
#define QDECL __cdecl
static int (QDECL *syscall)(int arg,...);
typedef struct {const char *string;int integer;} cvar_t;
static int liveDeveloper=1,liveSave,replyFault,replyCalls,checkReply;
static int engineCalls,lookups,badSlot;
static cvar_t *Cvar_QueryRecord(const char *name,int program){
 static const char *names[]={"developer_script","savegame_loading","mapname",
                             "g_cod1GscFloat32RandomFloat","g_cod1GscDeclarationTrees"};
 static cvar_t values[]={{"1"},{"1"},{"pathfinder"},{"1"},{"1"}};
 assert(program==1);
 values[0].integer=liveDeveloper;values[1].integer=liveSave;
 assert(lookups<5&&!strcmp(names[lookups],name));++lookups;
 return lookups==badSlot?NULL:values+lookups-1;
}
#define CVAR_READ_INLINE
#include "native_import.inc"
static int server_dispatch(intptr_t *args){
 #define VMA(n) ((void *)args[n])
 switch(args[0]){
 #include "program_cases.inc"
 default:assert(0);return -1;
 }
 #undef VMA
}
static int QDECL dispatch(int arg,...){
 va_list ap;intptr_t args[8]={0};cod1ProgramValues_t *out=NULL;
 assert(arg==G_COD1_PROGRAM_CONTROLS||arg==G_COD1_PROGRAM_VALUES);
 args[0]=arg;va_start(ap,arg);
 for(int i=1;i<=5;i++)args[i]=(intptr_t)va_arg(ap,const char*);
 if(arg==G_COD1_PROGRAM_VALUES){
  ++replyCalls;
  out=va_arg(ap,cod1ProgramValues_t*);
  args[6]=(intptr_t)out;args[7]=va_arg(ap,int);
  assert(out&&args[7]==sizeof(*out));
 }
 va_end(ap);
 ++engineCalls;lookups=0;
 int ok=server_dispatch(args);
 if(out){
  if(replyFault==1)out->bytes=0;
  if(replyFault==2)dllEntry(dispatch);
  if(replyFault==3)level.num_entities++;
  if(replyFault==4){dllEntry(dispatch);mutate_seal();}
  if(replyFault==5)assert(!GscCampaignProgramCurrent(epoch));
  if(replyFault==6)return -1;
  if(replyFault==7)return 2;
 }
 return ok;
}
static int controlsMode,bulkReads;
int trap_Cod1ProgramControls(const char *developer,const char *save,const char *map,
                             const char *randomFloat,const char *trees){
 if(G_Cod1ProgramControlsActive()){
  assert(!controlsMode);
  return nativeControls(developer,save,map,randomFloat,trees);
 }
 if(!controlsMode)return -1;
 ++bulkReads;
 assert(!strcmp(developer,"1")&&!strcmp(save,"1")&&!strcmp(map,"pathfinder"));
 assert(!strcmp(randomFloat,"1")&&!strcmp(trees,"1"));
 switch(controlsMode){
 case 1:return 1;
 case 2:return 0;
 case 3:++level.time;return 1;
 case 4:++level.num_entities;return 1;
 case 5:valid=0;return 1;
 case 6:ready=0;return 1;
 case 7:gscTestStopRequested=1;return 1;
 case 8:gscTestSession=pool+1;return 1;
 case 9:mutate_seal();return 1;
 case 10:assert(!GscCampaignProgramCurrent(epoch));return 1;
 case 11:return 2;
 case 12:case 13:
  delayed=(unsigned char*)trees+C1DT45_READ_CAPACITY-1;
  return controlsMode==12?1:-1;
 case 14:((char*)randomFloat)[0]='x';return 1;
 case 15:return -1; /* Legacy fallback without a pending buffer change. */
 default:return -1;
 }
}
#include "handoff.inc"
static int moduleReads,settingReads;
static uint64_t gscTestMapEpoch=121;
static int gscTestEntityMode=43;
static int trap_Cvar_VariableIntegerValue(const char *name){
 if(!strcmp(name,"savegame_loading")){
  assert(checkReply||bulkReads==moduleReads+1);++moduleReads;return liveSave;
 }
 assert(!strcmp(name,"developer_script")&&(checkReply||moduleReads==settingReads+1));
 ++settingReads;return liveDeveloper;
}
static int G_Cod1GscFeature47(c1cp47Feature feature){
 return C1CP47_LaneInteger(GscCampaignLane47(),gscCampaignOwner47.profile,feature,trap_Cvar_VariableIntegerValue);
}
static int GscTestEntityModeValue(void){
 int mode=G_Cod1GscFeature47(C1CP47_F_MODE);
 return mode>=1&&mode<=47?mode:0;
}
#include "module_read.inc"
#define COD1_GSC_TEST_WIP 1
#define COD1_GSC_EVAL_SCOPE 1
#include "developer.inc"
static void mutate_seal(void){
 assert(flipAt<sizeof(gscNativeProgram.image));
 gscNativeProgram.image[flipAt]^=1;
}
static void compare_image(void){
 enum { wide=sizeof(GscProgramText)+sizeof(gscTestEarlyProgram)+MAX_CVAR_VALUE_STRING };
 unsigned char a[wide+33],b[sizeof(a)];
 _Static_assert(wide>=1300,"wide compare fixture");
 size_t offset,n,i,checks=0;
 memset(a,0x83,sizeof(a));memset(b,0x83,sizeof(b));
 for(offset=0;offset<32;offset++){
  unsigned char*p=a+offset,*q=b+31-offset;
  /* Exercise every alignment around the wide-reader threshold, with
   * full blocks, a short tail and a mismatch just outside the image. */
  for(n=0;n<=1300;n++){
   assert(GscProgramImageEqual(p,q,n));
   q[n]^=1;assert(GscProgramImageEqual(p,q,n));q[n]^=1;
   if(n){q[n-1]^=1;assert(!GscProgramImageEqual(p,q,n));q[n-1]^=1;}
   if(n>=1024){
    q[255]^=1;assert(!GscProgramImageEqual(p,q,n));q[255]^=1;
    q[256]^=1;assert(!GscProgramImageEqual(p,q,n));q[256]^=1;
   }
   ++checks;
  }
 }
 n=wide;
 for(i=0;i<n;++i){
  a[i]^=(unsigned char)(1u<<(i&7u));
  assert(!GscProgramImageEqual(a,b,n));
  a[i]=b[i];
 }
 /* Exercise SSE2 directly even on an AVX2 machine. Both addresses
  * must be aligned for the large image path. Include all tail lengths. */
 unsigned char *pa=a+((16u-((size_t)a&15u))&15u),*pb=b+((16u-((size_t)b&15u))&15u);
 for(i=0;i<n;i++){
  pb[i]^=(unsigned char)(1u<<(i&7u));
  assert(!R242ExactSSEBytesEqual(pa,pb,n));
  pb[i]=pa[i];
 }
 for(i=0;i<64;i++){
  size_t len=n-i;
  pb[len]^=1;assert(R242ExactSSEBytesEqual(pa,pb,len));pb[len]^=1;
  pa[len-1]^=1;assert(!R242ExactSSEBytesEqual(pa,pb,len));pa[len-1]^=1;
 }
 printf("PASS program bytes=%u offset/size pairs=%u\n",(unsigned)n,(unsigned)checks);
}
static void begin_declaration(int alt){
 mode=which=0;bsp=ready=valid=1;epoch=121;gscTestId=35;
 gscTestPreparingEarly=gscTestStopRequested=0;g_gametype.integer=GT_SINGLE_PLAYER;
 level.time=15700;level.num_entities=436;level.spawning=level.restarted=0;
 gscCampaignOwner47.epoch=epoch;gscCampaignOwner47.phase=C1CP47_O_ACTIVE;
 gscCampaignOwner47.native=1;gscCampaignOwner47.profile=C1CP47_PROFILE_PATHFINDER;
 gscTestSession=pool;
 memset(&gscTestEarlyProgram,0,sizeof(gscTestEarlyProgram));
 gscTestEarlyProgram.epoch=epoch;gscTestEarlyProgram.receipt=17;
 gscTestEarlyProgram.id=35;gscTestEarlyProgram.attempted=1;
 gscTestEarlyProgram.current=alt?custom:native;
}
static void reset(int alt){
 GscSessionSnapshot s={GSC_SESSION_COMPILED,0,1,1,35};
 begin_declaration(alt);
 assert(GscTestEarlyCapture());
 gscTestEarlyProgram.prepared=1;
 assert(GscTestEarlyConsume(&s,35,0,0));
 assert(alt?!gscNativeProgram.epoch:(gscNativeProgram.epoch==epoch&&gscNativeProgram.count==4));
 memset(counts,0,sizeof(counts));reads=0;
}
static int substitute(void *u,uint64_t e,uint64_t r){
 /* The first owner itself was a callback, even though the next selection
  * sees the native reader and the negotiated ENGINE comparison succeeds. */
 gscTestEarlyProgram.current=native;
 return native(u,e,r);
}
static int QDECL revoke(int arg,...){
 assert(arg==G_COD1_PROGRAM_CONTROLS);
 dllEntry(dispatch);mutate_seal();return 1;
}
static int QDECL unsupported(int arg,...){
 assert(arg==G_COD1_PROGRAM_CONTROLS);return -1;
}
/* Deliberately change scope while ENGINE is executing, and replace a
 * reader with an ordinary provider. None of these calls may use a lane
 * from the other side of the import or skip a callback's trailing gate. */
static unsigned laneEdge,changedOwners;
static int changed_owner(void*u,uint64_t e,uint64_t r){
 int result=native(u,e,r);
 ++changedOwners;
 gscCampaignOwner47.phase=0;
 return result;
}
static int QDECL edge_import(int arg,...){
 assert(arg==G_COD1_PROGRAM_CONTROLS);
 switch(laneEdge){
 case 1:gscCampaignOwner47.phase=0;break;
 case 2:gscCampaignOwner47.native=0;break;
 case 3:gscTestStopRequested=1;break;
 case 4:ready=0;break;
 case 5:valid=0;break;
 case 6:gscTestEarlyProgram.current=changed_owner;break;
 case 7:dllEntry(dispatch);mutate_seal();break;
 case 8:++epoch;break;
 case 9:gscTestEarlyProgram.cancelled=1;break;
 case 10:++level.time;break;
 case 11:++level.num_entities;break;
 case 12:gscTestSession=pool+1;break;
 case 13:++gscTestId;break;
 case 14:assert(!GscCampaignProgramCurrent(epoch));break;
 case 15:gscTestPreparingEarly=1;break;
 case 16:level.restarted=1;break;
 case 17:bsp=0;break;
 case 18:g_gametype.integer=0;break;
 case 19:level.spawning=1;break;
 case 20:gscCampaignOwner47.profile=(c1cp47Profile)0;break;
 default:assert(0);return 0;
 }
 return 1;
}
static void check_lane_edges(void){
 unsigned n;
 controlsMode=0;badSlot=0;dllEntry(dispatch);G_Cod1AcceptProgramControls(1);
 reset(0);engineCalls=0;imageChecks=ownerChecks=laneReads=0;
 assert(GscCampaignProgramCurrent(epoch)&&lookups==5);
 assert(laneReads==2&&engineCalls==1&&ownerChecks==2&&imageChecks==1);
 for(n=1;n<=20;++n){
  unsigned firstOnly=n==1||n==8||n==9||n==14||n==16||n==17||n==18||n==20;
  unsigned cancelled=firstOnly||n==5||n==6;
  laneEdge=n;flipAt=sizeof(gscNativeProgram.image)-1;
  dllEntry(edge_import);G_Cod1AcceptProgramControls(1);reset(0);
  changedOwners=imageChecks=ownerChecks=laneReads=0;
  assert(!GscCampaignProgramCurrent(epoch)&&!gscTestEarlyProgram.busy);
  assert(ownerChecks==(firstOnly?1:2)&&changedOwners==(n==6));
  assert(gscTestEarlyProgram.cancelled==(int)cancelled);
  assert(imageChecks==(n==7?2:1));
 }
 dllEntry(dispatch);G_Cod1AcceptProgramControls(1);
 reset(0);gscTestEarlyProgram.current=changed_owner;
 memcpy(gscNativeProgram.image,&gscTestEarlyProgram,sizeof(gscTestEarlyProgram));
 changedOwners=ownerChecks=laneReads=0;engineCalls=0;
 assert(!GscCampaignProgramCurrent(epoch)&&changedOwners==1&&ownerChecks==1);
 assert(!engineCalls&&!gscTestEarlyProgram.busy&&!gscTestEarlyProgram.cancelled);
 dllEntry(dispatch);reset(0);
 printf("PASS program lane boundaries, successful lanes=%u, import changes=20\n",2);
}

static void check_pure(void){
 unsigned i,n=(unsigned)sizeof(gscNativeProgram.image);
 controlsMode=0;dllEntry(dispatch);G_Cod1AcceptProgramControls(1);
 reset(0);engineCalls=0;imageChecks=ownerChecks=0;
 for(i=0;i<10;i++){
  assert(GscCampaignProgramCurrent(epoch)&&lookups==5);
  assert(!gscTestEarlyProgram.busy&&!gscTestEarlyProgram.cancelled);
 }
 assert(engineCalls==10&&!reads&&ownerChecks==20&&imageChecks==10);
 for(i=0;i<n;++i){
  flipAt=i;mutate_seal();assert(!GscCampaignProgramCurrent(epoch));mutate_seal();
 }
 assert(engineCalls==10&&ownerChecks==20&&imageChecks==10+n);
 for(badSlot=1;badSlot<=5;badSlot++){
  reset(0);imageChecks=ownerChecks=0;
  assert(!GscCampaignProgramCurrent(epoch)&&lookups==badSlot);
  assert(gscTestEarlyProgram.cancelled&&!gscTestEarlyProgram.busy);
  assert(imageChecks==1&&ownerChecks==1);
 }
 badSlot=0;reset(0);engineCalls=0;imageChecks=0;
 gscTestEarlyProgram.current=substitute;
 memcpy(gscNativeProgram.image,&gscTestEarlyProgram,n);
 assert(!GscCampaignProgramCurrent(epoch)&&engineCalls==1&&imageChecks==2);
 /* If a host revokes the contract during the call, a successful reply
  * still requires the second full comparison. */
 reset(0);flipAt=n-1;imageChecks=0;
 dllEntry(revoke);G_Cod1AcceptProgramControls(1);
 assert(!GscCampaignProgramCurrent(epoch)&&imageChecks==2);mutate_seal();
 assert(!G_Cod1ProgramControlsActive());
 /* A declined import or changed key order keeps all five legacy reads
  * even after a successful offer. The last callback changes the seal. */
 for(i=0;i<2;i++){
  unsigned temp;
  reset(0);dllEntry(i?dispatch:unsupported);G_Cod1AcceptProgramControls(1);
  if(i){
   temp=gscNativeProgram.live[0];
   gscNativeProgram.live[0]=gscNativeProgram.live[1];
   gscNativeProgram.live[1]=temp;
  }
  engineCalls=0;imageChecks=0;which=C1CP47_K_DECLARATION_TREES;mode=19;
  assert(!GscCampaignProgramCurrent(epoch)&&!engineCalls&&imageChecks==2&&reads==5);
  mutate_seal();
 }
 /* Rebinding revokes the negotiated contract. Reject changes made by a
  * callback returning success, including every padding and tail byte. */
 dllEntry(dispatch);assert(!G_Cod1ProgramControlsActive());
 reset(0);controlsMode=9;bulkReads=0;imageChecks=0;
 for(i=0;i<n;++i){
  flipAt=i;assert(!GscCampaignProgramCurrent(epoch));mutate_seal();
 }
 assert((unsigned)bulkReads==n&&imageChecks==2*n);
 controlsMode=0;imageChecks=0;
 assert(GscCampaignProgramCurrent(epoch)&&imageChecks==2&&reads==5);
 printf("PASS program read contract, %u entry and callback mutations per side\n",n);
}
static void check_layout(void){
 unsigned i;
 GscEarlySeal seal;
 GscProgramText copy,original;
 unsigned char previous[sizeof(gscNativeProgram)];
 reset(0);
 assert(GscEarlyTextCopy(&copy));
 assert(!gscTestEarlyProgram.legacy&&!strcmp(GscEarlyValue(&copy,1),"43"));
 for(i=0;i<sizeof(gscEarlyKeys)/sizeof(*gscEarlyKeys);++i){
  unsigned key=gscEarlyKeys[i];
  assert(GscEarlyCapacity(i)==(key<C1CP47_K_ROOT?3:MAX_CVAR_VALUE_STRING));
 }
 /* Flip every byte, including active padding and unused string tails.
  * Both sides of the reader must reject any changed declaration. */
 for(i=0;i<sizeof(gscTestEarlyProgram);i++){
  mode=0;which=0;flipAt=i;
  mutate_seal();assert(!GscCampaignProgramCurrent(epoch));mutate_seal();
  mode=19;which=C1CP47_K_DECLARATION_TREES;
  assert(!GscCampaignProgramCurrent(epoch));mutate_seal();
  mode=0;which=0;
  ((unsigned char*)&gscTestEarlyProgram)[i]^=1;
  assert(!GscNativeProgramSame(epoch));((unsigned char*)&gscTestEarlyProgram)[i]^=1;
 }
 assert(GscCampaignProgramCurrent(epoch));
 assert(!GscTestScriptRootsCurrent(&gscTestEarlyProgram,epoch,17));
 assert(!GscTestScriptRootsCurrent(&gscEarlyRootIdentity,epoch+1,17));
 assert(!GscTestScriptRootsCurrent(&gscEarlyRootIdentity,epoch,18));
 assert(GscTestScriptRootsCurrent(&gscEarlyRootIdentity,epoch,17));
 /* All externally accessible text is a transfer. Every altered byte
  * must fail its return check, without changing any future view. */
 assert(GscEarlyTextCopy(&original));
 for(i=0;i<sizeof(copy);++i){
  ((unsigned char*)&copy)[i]^=1;
  assert(!GscProgramTextAccess(GSC_TEXT_UNCHANGED,&copy));
  assert(GscEarlyTextCopy(&copy)&&!memcmp(&copy,&original,sizeof(copy)));
 }
 /* Even restoring both complete mutable receipts with the same map,
  * user, callbacks, session, id and strings cannot resurrect an owner. */
 GscEarlySealCapture(&seal);memcpy(previous,&gscNativeProgram,sizeof(previous));
 reset(0);assert(GscEarlyTextCopy(&copy)&&!memcmp(&copy,&original,sizeof(copy)));
 memcpy(&gscTestEarlyProgram,seal.program,sizeof(gscTestEarlyProgram));
 memcpy(&gscNativeProgram,previous,sizeof(previous));
 assert(!GscEarlySealed(&seal)&&!GscEarlyTextCopy(&copy)&&!GscCampaignProgramCurrent(epoch));
 reset(0);assert(!GscTestEarlyCapture()&&gscTestEarlyProgram.cancelled);
 begin_declaration(0);longNative=1;assert(!GscTestEarlyCapture()&&gscTestEarlyProgram.cancelled);longNative=0;
 begin_declaration(0);gscCampaignOwner47.native=0;legacyCapture=1;
 assert(GscTestEarlyCapture()&&gscTestEarlyProgram.legacy&&GscEarlyTextCopy(&copy));
 assert(GscEarlyCapacity(1)==MAX_CVAR_VALUE_STRING&&strlen(GscEarlyValue(&copy,1))==255);
 GscNativeProgramBind();assert(!gscNativeProgram.epoch);
 GscEarlySealCapture(&seal);assert(GscEarlySealed(&seal));
 GscEarlyValue(&copy,1)[254]^=1;
 assert(!GscEarlySealed(&seal)&&!GscTestEarlyCurrent());
 legacyCapture=0;reset(0);
 assert(!gscTestEarlyProgram.legacy&&GscCampaignProgramCurrent(epoch));
}
/* Every possible first terminator, missing terminators, unequal
 * prefixes and differing bytes on the unused side of that boundary. */
static void check_live_match(void){
 char live[C1DT45_READ_CAPACITY],owner[C1DT45_READ_CAPACITY];
 size_t cap,n;unsigned comparisons=0;
 for(cap=0;cap<=sizeof(live);cap++){
  memset(live,'x',sizeof(live));memset(owner,'x',sizeof(owner));
  if(cap<sizeof(live))live[cap]=owner[cap]=0;
  assert(!GscNativeTextEqual(live,owner,cap));comparisons++;
  for(n=0;n<cap;n++){
   live[n]=owner[n]=0;
   assert(GscNativeTextEqual(live,owner,cap));comparisons++;
   if(n+1<cap){
    owner[n+1]^=1;assert(GscNativeTextEqual(live,owner,cap));comparisons++;
    owner[n+1]^=1;
   }
   owner[n]='x';assert(!GscNativeTextEqual(live,owner,cap));comparisons++;
   owner[n]=0;live[n]='x';assert(!GscNativeTextEqual(live,owner,cap));comparisons++;
   owner[n]='x';
  }
 }
 printf("PASS program bounded live values %u comparisons\n",comparisons);
}
static void check_integer_reply(int activation){
 GscMapExecutionCertificate cert={19,GscMapDeveloperCurrent};
 int fault;
 checkReply=1;badSlot=0;controlsMode=0;
 for(fault=0;fault<=12;fault++){
  dllEntry(dispatch);G_Cod1AcceptProgramControls(1);
  assert(G_Cod1AcceptProgramValues(MAX_CVAR_VALUE_STRING,COD1_PROGRAM_CONTROLS_TREES,
                                  sizeof(cod1ProgramValues_t))==COD1_PROGRAM_VALUES_API);
  reset(0);
  gscMapDeveloper.token=19;gscMapDeveloper.session=gscTestSession;
  gscMapDeveloper.enabled=1;gscMapDeveloper.epoch=epoch;
  engineCalls=replyCalls=moduleReads=settingReads=imageChecks=ownerChecks=0;
  liveDeveloper=fault==8?-37:1;liveSave=fault==9?-8:0;
  replyFault=fault;
  if(fault==10)gscTestMapEpoch++;
  if(fault==11)badSlot=5;
  if(fault==12)G_Cod1AcceptProgramControls(1);
  int confirmed=1;
  int ok=activation?G_Cod1ProgramActivation(&cert,&confirmed):GscMapDeveloperCurrent(19);
  if(activation)assert(confirmed==(fault==0));
  if(fault==6)assert(reads==5);
  assert(ok==(fault==0||fault==1||fault==2||fault==6||fault==12));
  assert(engineCalls==1&&replyCalls==(fault!=12)&&lookups==5);
  assert(!gscTestEarlyProgram.busy);
  assert(!!gscTestEarlyProgram.cancelled==(fault==5||fault==7||fault==11));
  int separate=fault==1||fault==2||fault==6||fault==12;
  assert(moduleReads==separate&&settingReads==separate);
  if(fault==0||fault==8||fault==9||fault==10){
   assert(ownerChecks==2&&imageChecks==1);
   liveDeveloper=1;liveSave=0;gscTestMapEpoch=epoch;replyFault=0;
   assert(GscMapDeveloperCurrent(19)&&replyCalls==2&&!settingReads&&!moduleReads);
   liveDeveloper=0;
   assert(!GscMapDeveloperCurrent(19)&&replyCalls==3&&!gscTestEarlyProgram.cancelled);
   liveDeveloper=1;
   assert(GscCampaignProgramCurrent(epoch)&&replyCalls==3&&engineCalls==4);
  }
  gscTestMapEpoch=epoch;replyFault=0;badSlot=0;liveDeveloper=1;liveSave=0;
 }
 checkReply=0;GscMapDeveloperReset();dllEntry(dispatch);reset(0);
 puts("PASS 13 private integer reply cases, expiration, malformed size, reentry and V1 fallback");
}
/* Reuse all 13 negotiated-value controls, with a stale positive in the
 * destination. No direct or fallback path may run the gate twice. */
static int foreignCalls;
static int foreign(uint64_t token){
 ++foreignCalls;
 if(token==20)return -1;
 if(token==19)return GscMapDeveloperCurrent(token);
 return 0;
}
static void check_activation(void){
 GscMapExecutionCertificate cert={19,GscMapDeveloperCurrent};
 int confirmed;
 checkReply=1;controlsMode=0;
 dllEntry(dispatch);G_Cod1AcceptProgramControls(1);
 assert(G_Cod1AcceptProgramValues(MAX_CVAR_VALUE_STRING,COD1_PROGRAM_CONTROLS_TREES,
                                 sizeof(cod1ProgramValues_t))==COD1_PROGRAM_VALUES_API);
 reset(0);engineCalls=replyCalls=moduleReads=settingReads=0;confirmed=1;
 gscMapDeveloper.token=19;gscMapDeveloper.session=gscTestSession;
 gscMapDeveloper.enabled=1;gscMapDeveloper.epoch=epoch;
 assert(!G_Cod1ProgramActivation(NULL,&confirmed)&&!confirmed);
 cert.current=NULL;confirmed=1;
 assert(!G_Cod1ProgramActivation(&cert,&confirmed)&&!confirmed);
 cert.current=foreign;confirmed=1;
 assert(G_Cod1ProgramActivation(&cert,&confirmed)==1&&!confirmed&&foreignCalls==1&&replyCalls==1);
 cert.receipt=20;confirmed=1;
 assert(G_Cod1ProgramActivation(&cert,&confirmed)==-1&&!confirmed&&foreignCalls==2);
 cert.receipt=0;confirmed=1;
 assert(G_Cod1ProgramActivation(&cert,&confirmed)==0&&!confirmed&&foreignCalls==3);
 cert.current=GscMapDeveloperCurrent;cert.receipt=20;confirmed=1;
 assert(!G_Cod1ProgramActivation(&cert,&confirmed)&&!confirmed);
 cert.receipt=19;gscMapDeveloper.session=pool+1;confirmed=1;
 assert(!G_Cod1ProgramActivation(&cert,&confirmed)&&!confirmed);
 gscMapDeveloper.session=pool;gscMapDeveloper.epoch++;confirmed=1;
 assert(!G_Cod1ProgramActivation(&cert,&confirmed)&&!confirmed);
 --gscMapDeveloper.epoch;assert(engineCalls==1);
 assert(G_Cod1ProgramActivation(&cert,NULL)&&replyCalls==2);
 assert(G_Cod1ProgramActivation(&cert,&confirmed)&&confirmed&&replyCalls==3);
 liveDeveloper=0;
 assert(!G_Cod1ProgramActivation(&cert,&confirmed)&&!confirmed&&replyCalls==4);
 liveDeveloper=1;assert(G_Cod1ProgramActivation(&cert,&confirmed)&&confirmed&&replyCalls==5);
 liveSave=1;assert(!G_Cod1ProgramActivation(&cert,&confirmed)&&!confirmed&&replyCalls==6);
 liveSave=0;assert(!moduleReads&&!settingReads);
 /* A known developer with changed key order, or a program captured
  * under an arbitrary provider, may succeed only as an ordinary read. */
 unsigned tmp=gscNativeProgram.live[0];
 gscNativeProgram.live[0]=gscNativeProgram.live[1];gscNativeProgram.live[1]=tmp;confirmed=1;
 assert(G_Cod1ProgramActivation(&cert,&confirmed)&&!confirmed&&reads==5&&replyCalls==6);
 assert(settingReads==1&&moduleReads==1);
 reset(1);confirmed=1;
 assert(G_Cod1ProgramActivation(&cert,&confirmed)&&!confirmed&&replyCalls==6);
 assert(settingReads==2&&moduleReads==2);
 checkReply=0;GscMapDeveloperReset();dllEntry(dispatch);reset(0);
 puts("PASS activation, 13 private replies, foreign callbacks, refusal, reuse and fallback");
}
void check_map_owner(void);
int main(void){
 int n,m,cases=0;
 check_map_owner();
 check_pure();
 check_lane_edges();
 check_live_match();
 check_integer_reply(0);
 check_integer_reply(1);
 check_activation();
 /* Exercise the actual GAME developer callback that vouches for the
  * animation program. Check order, cancellation and repeated reads. */
 reset(0);controlsMode=1;bulkReads=moduleReads=settingReads=0;
 gscMapDeveloper.token=19;gscMapDeveloper.session=gscTestSession;
 gscMapDeveloper.enabled=1;gscMapDeveloper.epoch=epoch;
 for(n=0;n<10;n++)assert(GscMapDeveloperCurrent(19));
 assert(bulkReads==10&&moduleReads==10&&settingReads==10&&!reads);
 assert(!GscMapDeveloperCurrent(20)&&bulkReads==10);
 controlsMode=2;
 assert(!GscMapDeveloperCurrent(19)&&bulkReads==11&&moduleReads==10&&settingReads==10);
 controlsMode=0;GscMapDeveloperReset();
 /* Even a matching reply does not authorize an expired map or changed
  * declaration, and a legacy provider still sees every ordered callback. */
 controlsMode=1;bulkReads=0;reset(0);bulkReads=0;
 for(n=0;n<10;n++)assert(GscCampaignProgramCurrent(epoch));
 assert(bulkReads==10&&!reads);
 reset(1);bulkReads=0;
 assert(GscCampaignProgramCurrent(epoch)&&reads==10&&!bulkReads);
 controlsMode=0;
 for(n=2;n<=11;n++){
  reset(0);controlsMode=n;bulkReads=0;flipAt=7;
  assert(!GscCampaignProgramCurrent(epoch)&&!gscTestEarlyProgram.busy);
  assert(!reads&&bulkReads==1);
  controlsMode=0;
 }
 reset(0);controlsMode=15;bulkReads=0;
 assert(GscCampaignProgramCurrent(epoch)&&reads==5&&bulkReads==1);
 controlsMode=0;
 for(n=12;n<=13;n++){
  reset(0);controlsMode=n;
  assert(!GscCampaignProgramCurrent(epoch)&&!delayed&&!gscTestEarlyProgram.busy);
  controlsMode=0;
 }
 reset(0);controlsMode=14;
 assert(!GscCampaignProgramCurrent(epoch)&&gscTestEarlyProgram.cancelled);
 controlsMode=0;
 printf("PASS single native program import, complete owner fences and legacy dispatch\n");
 check_layout();
 compare_image();reset(0);
 for(n=0;n<10;n++){
  level.time+=50;level.num_entities++;
  assert(GscCampaignProgramCurrent(epoch));assert(reads==5*(n+1));
  for(m=C1CP47_K_MAP;m<C1CP47_K_COUNT;m++)assert(counts[m]==n+1);
 }
 for(n=C1CP47_K_MAP;n<C1CP47_K_COUNT;n++)for(m=1;m<=18;m++){
  reset(0);which=n;mode=m;
  assert(!GscCampaignProgramCurrent(epoch)&&!gscTestEarlyProgram.busy);cases++;
 }
 for(n=0;n<(int)(sizeof(gscEarlyKeys)/sizeof(*gscEarlyKeys));n++){
  GscProgramText proposed;
  reset(0);assert(GscEarlyTextCopy(&proposed));
  GscEarlyValue(&proposed,n)[0]^=1;
  assert(!GscProgramTextAccess(GSC_TEXT_UNCHANGED,&proposed));
  assert(!GscProgramTextAccess(GSC_TEXT_PUBLISH,&proposed));
  assert(gscTestEarlyProgram.cancelled&&!GscCampaignProgramCurrent(epoch));cases++;
 }
 reset(0);gscTestEarlyProgram.current=custom;assert(!GscCampaignProgramCurrent(epoch));cases++;
 reset(0);gscTestEarlyProgram.consumed=0;assert(!GscCampaignProgramCurrent(epoch));cases++;
 reset(0);gscTestEarlyProgram.receipt++;assert(!GscCampaignProgramCurrent(epoch));cases++;
 reset(0);assert(!GscCampaignProgramCurrent(epoch+1));cases++;
 reset(0);gscTestEarlyProgram.busy=1;assert(!GscCampaignProgramCurrent(epoch)&&gscTestEarlyProgram.cancelled);cases++;
 reset(1);assert(GscCampaignProgramCurrent(epoch)&&reads==10);
 reset(0);assert(GscCampaignProgramCurrent(epoch)&&reads==5);
 printf("PASS program handoff live=5 callback=10 invalid=%d\n",cases);
 return 0;
}
"""


def vehicle_probe():
    """Compare the live map predicate to the expanded guard in a separate TU."""
    def function(path, signature):
        source = path.read_text(encoding="utf-8")
        begin = source.index(signature)
        return source[begin:source.index("}", begin) + 1]

    host = CAMPAIGN / "g_cod1_entity_host.c"
    return "\n".join((
        """#include <assert.h>
#include <stdio.h>
#include <stdint.h>
enum { GT_SINGLE_PLAYER=1, MAX_GENTITIES=2048 };
typedef int qboolean;
static struct {int num_entities,spawning,restarted;} level;
static struct {int integer;} g_gametype;
static int cod1EntityCollectionReentered,cod1EntityReady,cod1EntityActive,g_cod1MapEntities;
static uint64_t cod1EntityEpoch;""",
        function(CAMPAIGN.parent / "g_spawn.c", "qboolean G_Cod1MapEntities("),
        function(host, "uint64_t G_Cod1EntityMapEpoch("),
        function(host, "static int EntityCollectionContext("),
        function(host, "int G_Cod1EntityCollectionReady("),
        function(CAMPAIGN / "g_cod1_gsc_test.c", "static int GscVehicleMapCurrent(uint64_t epoch){"),
        r"""void check_map_owner(void){
 const uint64_t epochs[]={0,7,9,UINT64_MAX};
 const int counts[]={-1,0,1,MAX_GENTITIES,MAX_GENTITIES+1};
 unsigned f,i,j,k,cases=0;
 for(f=0;f<128;f++){
  cod1EntityCollectionReentered=f&1;cod1EntityActive=f&2;cod1EntityReady=f&4;
  level.spawning=f&8;level.restarted=f&16;g_cod1MapEntities=f&32;
  g_gametype.integer=f&64?GT_SINGLE_PLAYER:0;
  for(i=0;i<4;i++)for(j=0;j<4;j++)for(k=0;k<5;k++){
   uint64_t request=epochs[i];
   cod1EntityEpoch=epochs[j];level.num_entities=counts[k];
   int expanded=request&&request==G_Cod1EntityMapEpoch()&&g_gametype.integer==GT_SINGLE_PLAYER&&
    !level.spawning&&!level.restarted&&G_Cod1MapEntities()&&
    G_Cod1EntityCollectionReady(request,level.num_entities);
   assert(GscVehicleMapCurrent(request)==expanded);cases++;
  }
 }
 printf("PASS map owner combinations %u\n",cases);
}"""))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    src = (HOST / "g_cod1_early_program_handoff.inc").read_text(encoding="utf-8")
    keep = (src[:src.index("static int GscTestEarlySelected(")] +
            src[src.index("static int GscTestEarlyOwner("):src.index("/* Native GAME")] +
            src[src.index("/* Native GAME"):src.index("uint64_t G_Cod1GscTestEarlyProgramIdentity(")] +
            src[src.index("static unsigned char gscEarlyRootIdentity;"):])
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        assert keep.count("return R242ExactATRBytesEqual(") == 1
        keep = keep.replace("return R242ExactATRBytesEqual(", "++imageChecks;return R242ExactATRBytesEqual(")
        (path / "handoff.inc").write_text(keep, encoding="utf-8")
        game = (CAMPAIGN.parent / "g_syscalls.c").read_text(encoding="utf-8")
        engine = (ROOT / "src/qcommon/cvar.c").read_text(encoding="utf-8")
        dispatch = game[game.index("static int cod1ProgramControls;"):game.index("int PASSFLOAT(")]
        start = engine.index("static CVAR_READ_INLINE int Cvar_ProgramTextMatches(")
        server = (CAMPAIGN.parent.parent / "server/sv_game.c").read_text(encoding="utf-8")
        cases = server[server.index("case G_COD1_PROGRAM_VALUES:"):server.index("case G_CVAR_VARIABLE_STRING_BUFFER:")]
        (path / "program_cases.inc").write_text(cases, encoding="utf-8")
        game_host = (CAMPAIGN / "g_cod1_gsc_test.c").read_text(encoding="utf-8")
        module = game_host[game_host.index("static int GscTestModuleReadSave("):game_host.index('#include "g_cod1_music_host.inc"')]
        (path / "module_read.inc").write_text(module, encoding="utf-8")
        stop = engine.index("\n}", engine.index("int Cvar_Cod1ProgramControls(", start)) + 2
        (path / "native_import.inc").write_text(
            dispatch.replace("trap_Cod1ProgramControls(", "nativeControls(") + engine[start:stop],
            encoding="utf-8")
        developer = (HOST / "g_cod1_map_developer.inc").read_text(encoding="utf-8")
        (path / "developer.inc").write_text(developer[:developer.index("static int GscMapDeveloperSelect(")],
                                             encoding="utf-8")
        (path / "program.c").write_text(PRELUDE, encoding="utf-8")
        (path / "map.c").write_text(vehicle_probe(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:strict",
                        "/I" + str(CAMPAIGN), "/I" + str(HOST), "/I" + str(ROOT / "src/qcommon"),
                        *flags, "program.c", "map.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "program.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
