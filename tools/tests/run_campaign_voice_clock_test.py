"""Check GAME's script wait clock through real duration and stream-report commands."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
CHECK = r"""
#define _CRT_SECURE_NO_WARNINGS
#include <assert.h>
#include <stdio.h>
#include "g_cod1_script_sound_core.h"
#include "bg_cod1_voice_packet.h"
enum {MAX_GENTITIES=4,CON_CONNECTED=2};
typedef struct {uint64_t epoch;unsigned slot,generation;}GscEntityRef;
typedef struct {struct {int connected;}pers;}Client;
typedef struct {Client*client;int takedamage,health;}Entity;
static int gscTestSession=1,gscTestBusy,gscTestCompleted,gscTestStopRequested;
static int gscSoundStreamedSelected=COD1_SS_CAMPAIGN_VOICE_PROFILE;
static Entity g_entities[MAX_GENTITIES];
static Client client={{CON_CONNECTED}};
static const uint64_t gscTestId=31;
static struct {uint64_t epoch,sequence;}gscTestQuake={17,48};
static struct {int time;}level;
static unsigned generation,count,stops,native;
static char error[128],args[C1D_ARGC][32];
static int GscTestQuakeCurrent(const void*q){return q==&gscTestQuake;}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 return r&&r->slot==2&&r->epoch==7&&r->generation==generation;
}
static int trap_Argc(void){return C1D_ARGC;}
static void trap_Argv(int i,char*b,int n){assert(strlen(args[i])<(unsigned)n);strcpy(b,args[i]);}
static void trap_SendServerCommand(int n,const char*b){assert(n==0&&!strncmp(b,"c1x ",4));++stops;}
static void GscTestError(char*b,size_t n,const char*e){assert(n>strlen(e));strcpy(b,e);}
#define G_Printf(...) ((void)0)
static int (*during_delivery)(int *awakened);
static int deliver(int session,uint64_t id,const GscEntityRef*r,const char*event,int*awakened,char*b,size_t n){
 assert(session==1&&id==31&&G_Cod1EntitySameAllocation(r)&&!strcmp(event,"animscript facesound"));
 assert(awakened&&!*awakened&&b&&n);
 *awakened=1;count++;return during_delivery?during_delivery(awakened):1;
}
#define gsc_session_sound_notify_native(...) (++native,deliver(__VA_ARGS__))
#define gsc_session_notify_entity deliver
@OWNER@
static int GscVehicleSoundCurrent(const GscEntityRef*r){(void)r;return 0;}
static uint64_t GscSoundVehicleLease(const GscEntityRef*r){(void)r;return 0;}
@CLOCK@
typedef struct {
 struct {uint64_t epoch;}scene;
 GscEntityRef owner;int argc,unregisteredVoice;
 struct {char notify[128];}request;
 Cod1SSPlan plan;
} GscSoundCall;
static int GscSoundCurrent(GscSoundCall*c){
 return c&&c->scene.epoch==17&&G_Cod1EntitySameAllocation(&c->owner);
}
@PLAN@
static GscSoundOwner*s=gscSoundOwners+2;
static int frame(int now){
 level.time=now;error[0]=0;
 return GscSoundNotifyFlush(now,error,sizeof(error));
}
static void report(C1NIdentity id,int kind,int duration){
 C1DReport value={id,duration};char text[C1D_CAPACITY],*p;int n=0;
 assert(kind?C1V_ControlEncode(text,sizeof(text),&value,'f'):C1D_Encode(text,sizeof(text),&value));
 for(p=strtok(text," ");p;p=strtok(NULL," ")){
  assert(n<C1D_ARGC&&strlen(p)<sizeof(args[0]));strcpy(args[n++],p);
 }
 assert(n==C1D_ARGC);
 if(kind)G_Cod1GscVoiceReply(0);else G_Cod1GscSoundDurationReply(0);
}
static C1NIdentity setup(int stream,int mode,int start){
 C1NOps ops=GscSoundNotifyOps();
 count=stops=native=0;generation=25;level.time=start;
 memset(gscSoundOwners,0,sizeof(gscSoundOwners));
 g_entities[0].client=&client;g_entities[2].health=80;g_entities[2].takedamage=1;
 /* The map allocation and audio scene have independent epochs. */
 s->owner=(GscEntityRef){7,2,25};s->session=31;
 s->voiced=stream;s->loadedCaption=!stream;s->voiceActive=s->voiceHasNotify=1;
 s->voicePacket.sound.channel=3;s->voicePacket.session=31;s->voicePacket.generation=25;
 s->voicePacket.sound.entity=2;s->voicePacket.sound.epoch=17;s->voicePacket.sound.sequence=49;
 C1NIdentity id=C1N_PacketIdentity(&s->voicePacket);
 assert(C1N_Begin(&s->pending,&id,"animscript facesound",mode,start,&ops));
 return id;
}
static int mutation;
static int inside_notify(int *awakened){
 C1NIdentity id=C1N_PacketIdentity(&s->voicePacket);
 C1NOps ops=GscSoundNotifyOps();
 assert(!s->pending.pending&&s->voiceActive&&s->voiceHasNotify);
 switch(mutation){
 case 0:break;
 case 1:*awakened=0;break;
 case 2:return 0;
 case 3:
  gscTestBusy=1;report(id,1,0);gscTestBusy=0;
  assert(s->voiceActive&&s->voiceHasNotify&&!s->voiceFailed);
  break;
 case 4:s->voicePacket.sound.sequence++;break;
 case 5:
  ++id.sequence;s->voicePacket.sound.sequence=id.sequence;
  assert(C1N_Begin(&s->pending,&id,"animscript facesound",1,level.time,&ops));
  break;
 case 6:generation++;break;
 case 7:report(id,1,0);assert(s->voiceFailed&&!s->voiceActive);break;
 case 8:s->pending.identity.sequence++;break;
 case 9:s->voicePacket.generation++;break;
 case 10:s->voicePacket.session++;break;
 case 11:s->voicePacket.sound.epoch++;break;
 case 12:s->voicePacket.sound.entity++;break;
 case 13:s->pending.busy=1;break;
 case 14:s->pendingSeparate=1;break;
 case 15:s->pendingAuto=1;break;
 case 16:++s->owner.epoch;break;
 }
 return 1;
}
static void late_cancel(void){
 for(mutation=0;mutation<17;mutation++){
  C1NIdentity id=setup(1,1,182300);
  report(id,0,1550);
  assert(frame(183800)&&!count&&s->pending.pending);
  during_delivery=inside_notify;
  assert(frame(183850)==(mutation!=2));
  during_delivery=NULL;
  assert(count==1);
  if(mutation==0||mutation==1||mutation==3){
   assert(!s->voiceHasNotify&&s->voiceActive&&!s->voiceFailed);
   report(id,1,0);report(id,1,0);
   assert(frame(185950)&&count==1&&!s->voiceActive&&!s->voiceFailed&&!stops);
  }else if(mutation==2){
   assert(s->voiceHasNotify);
   report(id,1,0);assert(s->voiceFailed);
   gscSoundEventCount=0;
  }else if(mutation==5){
   C1NIdentity next=C1N_PacketIdentity(&s->voicePacket);
   report(id,1,0);assert(s->voiceHasNotify&&s->voiceActive&&s->pending.pending);
   report(next,1,0);assert(!frame(183900)&&s->voiceFailed&&count==1);
  }else if(mutation==7)assert(s->voiceFailed&&!frame(183900));
  else assert(s->voiceHasNotify);
 }
 for(int mode=0;mode<2;mode++){
  C1NIdentity id=setup(1,mode,500);
  report(id,0,700);assert(frame(1199)&&!count);
  report(id,1,0);assert(!frame(1200)&&!count&&s->voiceFailed);
  id=setup(1,mode,500);
  assert(frame(5500)&&count==1);
  report(id,1,0);assert(frame(6000)&&count==1&&!s->voiceFailed);
 }
 puts("PASS late voice cancellation after delivery, early failure, reentry and changed identities");
}
static void interval(int stream,int mode,int start){
 C1NIdentity id=setup(stream,mode,start);
 C1NIdentity stale=id;
 ++stale.sequence;report(stale,0,9);report(stale,1,0);assert(s->voiceActive&&!s->voiceFailed);
 assert(frame(start+4999)&&!count&&s->pending.duration==-1);
 assert(frame(start+5000)&&count==1&&!s->pending.pending&&!native&&s->voiceActive);
 report(id,0,7150);assert(frame(start+7200)&&count==1&&!stops);
 if(stream){report(id,1,7150);assert(!s->voiceActive);}
 id=setup(stream,mode,start);
 assert(frame(start+1)&&!count);
 report(id,0,4100);report(id,0,7234);report(id,0,1180);
 assert(frame(start+5000)&&!count&&s->pending.duration==7234);
 assert(frame(start+7233)&&!count&&s->voiceActive);
 assert(frame(start+7234)&&count==1&&!s->pending.pending&&s->voiceActive);
 assert(frame(start+8200)&&count==1&&!stops);
 if(stream){
  id=setup(stream,mode,start);report(id,0,715);
  report(id,1,810);assert(s->voiceActive);
  report(id,1,715);assert(!s->voiceActive);
  assert(frame(start+700)&&!count&&frame(start+750)&&count==1);
 }
 id=setup(stream,mode,start);report(id,1,0);
 assert(!frame(start+5000)&&!count&&*error&&s->voiceFailed&&!s->pending.pending);
 id=setup(stream,mode,start);report(id,0,0);
 assert(!frame(start+5000)&&!count&&*error&&stops==1&&!s->pending.pending);
 id=setup(stream,mode,start);generation++;
 assert(frame(start+5000)&&!count&&!s->pending.pending&&stops==1);
 id=setup(stream,mode,start);g_entities[2].health=0;
 assert(frame(start+5000)&&!count&&!s->pending.pending&&stops==1);
 id=setup(stream,mode,start);report(id,0,643);
 assert(frame(start+100)&&!frame(start+99)&&!count&&*error);
}
static void overlap(void){
 static GscSoundCall c;
 C1NIdentity id=setup(1,1,1000);
 c.scene.epoch=17;c.owner=s->owner;c.argc=1;c.plan.count=2;
 strcpy(c.request.notify,"animscript facesound");
 for(int k=0;k<2;k++){
  strcpy(c.plan.variants[k].channel,"voice");c.plan.variants[k].streamed=1;
 }
 C1NPending before=s->pending;
 assert(GscSoundIndependentVoice(&c)&&!memcmp(&before,&s->pending,sizeof(before)));
 s->voicePacket.session++;assert(!GscSoundIndependentVoice(&c));s->voicePacket.session--;
 s->voicePacket.generation++;assert(!GscSoundIndependentVoice(&c));s->voicePacket.generation--;
 s->voicePacket.sound.channel=1;assert(!GscSoundIndependentVoice(&c));s->voicePacket.sound.channel=3;
 c.owner.generation++;assert(!GscSoundIndependentVoice(&c));c.owner.generation--;
 c.scene.epoch++;assert(!GscSoundIndependentVoice(&c));c.scene.epoch--;
 c.plan.variants[1].streamed=0;
 strcpy(c.plan.variants[1].channel,"body");assert(!GscSoundIndependentVoice(&c));
 strcpy(c.plan.variants[1].channel,"voice");c.plan.variants[0].streamed=0;
 assert(GscSoundIndependentVoice(&c));
 gscSoundStreamedSelected=2;assert(!GscSoundIndependentVoice(&c));
 c.plan.variants[0].streamed=c.plan.variants[1].streamed=1;
 assert(GscSoundIndependentVoice(&c));
 gscSoundStreamedSelected=COD1_SS_CAMPAIGN_VOICE_PROFILE;
 s->pendingSeparate=1;s->voiceHasNotify=0;s->voicePacket.sound.sequence++;
 C1NIdentity next=C1N_PacketIdentity(&s->voicePacket);
 report(next,0,350);report(next,1,350);
 assert(!s->voiceActive&&!memcmp(&s->pending,&before,sizeof(before)));
 report(id,0,950);
 assert(frame(1949)&&!count&&frame(1950)&&count==1&&!native);
 for(int first=0;first<2;first++)for(int second=0;second<2;second++){
  id=setup(1,first,1000);c.argc=second?3:2;c.unregisteredVoice=0;
  assert(!GscSoundIndependentVoice(&c));
  gscTestQuake.sequence=49;gscSoundNativeCall=1;
  assert(GscSoundPending(&c,1,1,second));
  gscSoundNativeCall=0;
  assert(count==1&&native==1&&c.unregisteredVoice==!(first&&second));
  assert(s->pending.pending==(first&&second));
  report(id,0,725);
  assert(frame(1725)&&count==1);
  if(first&&second){
   ++id.sequence;report(id,0,826);
   assert(frame(1826)&&count==2&&native==1);
  }else assert(frame(6000)&&count==1);
 }
 puts("PASS independent streamed and loaded voice, delayed original report and 4 replacement mode pairs");
}
int main(void){
 late_cancel();
 overlap();
 int n=0;
 for(int stream=0;stream<2;stream++)for(int mode=0;mode<2;mode++)
  for(int start=0;start<750;start+=50){interval(stream,mode,start);n++;}
 printf("PASS %d GAME voice clocks, late/early drain, missing duration, changed duration, failure and stale owners\n",n);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    host = (ROOT / "src/game/gsc_host/g_cod1_script_sound_notify_host.inc").read_text(encoding="utf-8")
    owner = host[host.index("typedef struct {GscEntityRef owner;Cod1ScriptSoundState"):host.index("static char gscSoundIndices")]
    clock = host[host.index("typedef struct {C1NIdentity identity;"):host.index("static void GscSoundNotifyReset(")]
    clock += host[host.index("static int GscSoundNotifyFlush("):host.index("static int GscSoundMode(")]
    plan = host[host.index("static int GscSoundVoicePlan("):host.index("/* Event AC carries no completion.")]
    plan += host[host.index("static int GscSoundPending("):host.index("static int GscSoundInvokeSelected(")]
    code = CHECK.replace("@OWNER@", owner).replace("@CLOCK@", clock).replace("@PLAN@", plan)
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "voice.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "voice.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "voice.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
