"""Exercise streamed one-shots through GAME dispatch, duration, cancellation and reset."""
from pathlib import Path
import argparse
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"

CHECK = r"""
#define _CRT_SECURE_NO_WARNINGS
#include <stdio.h>
#include <assert.h>
#include "bg_cod1_script_sound.h"
#include "bg_cod1_voice_packet.h"
enum {MAX_GENTITIES=4,CON_CONNECTED=2,C1CP47_F_CAPTIONS=1,
      FS_READ=0,MAX_STRING_CHARS=1024,CS_COD1_SCRIPT_EFFECTS=33};
typedef int fileHandle_t;
typedef struct {uint64_t epoch;unsigned slot,generation;}GscEntityRef;
typedef struct {uint64_t epoch,sequence;int marker_ready;}GscTestQuakeScene;
typedef struct {GscEntityRef owner;const char *alias,*notify;int argc,notify_valid,mode_valid,mode;}GscSoundNotifyRequest;
typedef struct {struct {int connected;}pers;}Client;
typedef struct {Client*client;int takedamage,health;struct{float currentOrigin[3];}r;}Entity;
static int gscTestSession=1,gscTestBusy,gscTestCompleted,gscTestStopRequested;
static Entity g_entities[MAX_GENTITIES];
static Client client={{CON_CONNECTED}};
static const uint64_t gscTestId=31;
static GscTestQuakeScene gscTestQuake={17,48,1};
static struct {int time;}level;
static struct {int integer;}g_debugMove;
static unsigned generation=25,count,stops,native,sent;
static unsigned loadedCount;
static Cod1SoundPacket loaded;
static C1NPacket notified;
static char error[256],args[C1D_ARGC][32];
static C1NIdentity stopped[128];
static C1VPacket packet[256];
static int GscTestQuakeCurrent(const GscTestQuakeScene*q){return q->epoch==17;}
static int GscTestQuakeAdmission(const GscTestQuakeScene*q){return q->epoch==17;}
static int GscTestQuakePlayerCurrent(const GscEntityRef*r){return r->slot==0;}
static int G_Cod1GscFeature47(int f){return 0;}
static int G_Cod1EntityCapture(Entity*e,GscEntityRef*r){
 assert(e==g_entities);*r=(GscEntityRef){17,0,1};return 1;
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*r){
 return r&&r->slot==2&&r->epoch==17&&r->generation==generation;
}
static int trap_Argc(void){return C1D_ARGC;}
static void trap_Argv(int i,char*b,int n){assert(strlen(args[i])<(unsigned)n);strcpy(b,args[i]);}
static void trap_SendServerCommand(int n,const char*b){
 char line[C1V_CAPACITY];const char*a[C1V_ARGC];int k=0;
 assert(!n&&strlen(b)<sizeof(line));strcpy(line,b);
 for(char*t=strtok(line," ");t;t=strtok(NULL," ")){assert(k<C1V_ARGC);a[k++]=t;}
 if(!strcmp(a[0],"c1x")){
  C1DReport r;
  assert(stops<128&&C1V_ControlDecode(k,a,&r,'x')&&!r.duration);
  stopped[stops++]=r.identity;
 }else if(!strcmp(a[0],"c1s")){
  assert(C1S_Decode(k,a,&loaded));loadedCount++;
 }else if(!strcmp(a[0],"c1n")){
  assert(C1N_DecodePacket(k,a,&notified));loadedCount++;
 }else{
  assert(sent<256&&C1V_DecodePacket(k,a,packet+sent));sent++;
 }
}
static void trap_GetConfigstring(int i,char*b,int n){
 assert(i==CS_COD1_SCRIPT_EFFECTS&&CQ_EncodeMetadata(b,n,17));
}
static void trap_Cvar_VariableStringBuffer(const char*name,char*b,int n){
 assert(!strcmp(name,"mapname")&&n>8);strcpy(b,"map");
}
static int trap_FS_GetFileList(const char*dir,const char*ext,char*b,int n){
 assert(!strcmp(dir,"soundaliases")&&!strcmp(ext,".csv")&&n>12);strcpy(b,"test.csv");return 1;
}
#define SKID(n) "dirt_skid,fx/skid0" #n ".wav,auto,,,1.07,1.2,2500,,.9,1.1," #n "\n"
static const char table[]="name,file,channel,type,masterslave,vol_min,vol_max,dist_min,dist_max,pitch_min,pitch_max,sequence\n"
 SKID(1) SKID(2) SKID(3) SKID(4) SKID(5)
 "pair,fx/one.wav,auto,,,,,,,,,1\n"
 "pair,fx/two.wav,item,,,,,,,,,2\n"
 "implicit,fx/one.wav,,streamed\n"
 "effect,fx/two.wav,auto,streamed\n"
 "spoken,fx/three.wav,voice,streamed\n"
 "weapon,fx/four.wav,weapon,loaded\n"
 "heavy,fx/blast.wav,auto,,master,1.5,1.5,5000\n"
 "cool,fx/cool.wav,weapon,loaded,master,1.25,1.25,1250,5000,.9,1.1\n"
 "pump,fx/pump.wav,,,slave,1.25,,800,2500\n"
 "invalid,fx/error.wav,auto,,other,1,1,100\n"
 "fly,fx/fly.wav,announcer,,,1.5,,100000,,.9,1.05\n"
 "bad,fx/missing.wav,item,streamed\n";
static int trap_FS_FOpenFile(const char*s,int*f,int mode){
 assert(mode==FS_READ);
 if(!strcmp(s,"soundaliases/test.csv")){*f=1;return sizeof(table)-1;}
 assert(!strncmp(s,"sound/fx/",9));*f=2;return 80;
}
static int trap_FS_ReadCount(char*p,int n,int f){
 assert(f==1&&n==sizeof(table)-1);memcpy(p,table,n);return n;
}
static void trap_FS_FCloseFile(int f){assert(f==1||f==2);}
static void GscTestError(char*b,size_t n,const char*e){assert(n>strlen(e));strcpy(b,e);}
#define G_Printf(...) ((void)0)
#define G_DPrintf(...) ((void)0)
static uint64_t vehicleSerial;
static int changeOnDelivery;
static const char *eventName;
static int deliver(int session,uint64_t id,const GscEntityRef*r,const char*event,int*awakened,char*b,size_t n){
 assert(session==1&&id==31&&G_Cod1EntitySameAllocation(r)&&!strcmp(event,eventName));
 assert(awakened&&!*awakened&&b&&n);
 if(changeOnDelivery)vehicleSerial++;
 *awakened=1;count++;return 1;
}
#define gsc_session_sound_notify_native(...) (++native,deliver(__VA_ARGS__))
#define gsc_session_notify_entity deliver
static int hull;
static int GscVehicleSoundCurrent(const GscEntityRef*r){
 return hull&&r->slot==2&&r->generation==25&&r->epoch==17;
}
#define G_COD1_VEHICLE_H
typedef struct {struct {uint64_t epoch,lease;unsigned slot,generation;}key;uint64_t topology;}GscTreeModel;
static int G_Cod1VehicleScriptSnapshot(const GscEntityRef*r,GscTreeModel*out,float*speed){
 assert(!speed&&out&&G_Cod1EntitySameAllocation(r));
 if(!vehicleSerial)return 0;
 out->key.epoch=r->epoch;out->key.slot=r->slot;out->key.generation=25;
 out->key.lease=vehicleSerial;out->topology=3;return 1;
}
#include "gsc_host/g_cod1_script_sound_notify_host.inc"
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
static GscEntityRef owner={17,2,25};
static void reset(void){
 GscSoundNotifyReset();
 assert(!gscSoundAuto.used&&!s->voiceActive&&!s->pending.pending);
 gscSoundStreamedSelected=COD1_SS_CAMPAIGN_VOICE_PROFILE;
 generation=owner.generation=25;level.time=1000;
 hull=changeOnDelivery=0;vehicleSerial=0;eventName="finished";
 g_entities[0].client=&client;g_entities[2].takedamage=1;g_entities[2].health=80;
 stops=sent=native=count=loadedCount=0;
}
static C1NIdentity play(const char*alias,int mode){
 int before=sent;
 if(mode<0)assert(GscSoundInvoke(NULL,&owner,alias,1,error,sizeof(error)));
 else{
  GscSoundNotifyRequest r={owner,alias,"finished",mode?3:2,1,1,mode};
  assert(GscSoundNotifyInvoke(NULL,&r,error,sizeof(error)));
 }
 assert(sent==before+1);
 assert(packet[before].sound.sound.channel==(!strcmp(alias,"spoken")?3:0));
 C1NIdentity id=C1N_PacketIdentity(&packet[before].sound);
 assert(id.sequence==gscTestQuake.sequence&&id.generation==generation&&id.epoch==17);
 return id;
}
static void vehicle_effect(void){
 reset();vehicleSerial=93;eventName="skidsound";g_entities[2].health=-400;
 GscSoundNotifyRequest r={owner,"Dirt_skid",eventName,3,1,1,1};
 unsigned mask=0;
 for(unsigned i=0;i<64;i++){
  int now=level.time;
  g_entities[2].r.currentOrigin[1]=(float)i;
  assert(GscSoundNotifyInvoke(NULL,&r,error,sizeof(error))&&loadedCount==i+1);
  C1NIdentity id=C1N_PacketIdentity(&notified);
  assert(id.sequence==gscTestQuake.sequence&&id.entity==owner.slot&&id.generation==generation);
  assert(!notified.sound.channel&&notified.sound.origin[1]==(float)i);
  assert(notified.sound.gain>=1.07f*C1S_ALIAS_GAIN&&notified.sound.gain<=1.2f*C1S_ALIAS_GAIN);
  assert(notified.sound.pitch>=.9f&&notified.sound.pitch<=1.1f);
  assert(notified.sound.dist_min==2500&&!notified.sound.dist_max);
  unsigned j;
  for(j=0;j<5;j++){
   char path[40];snprintf(path,sizeof(path),"sound/fx/skid0%u.wav",j+1);
   if(!strcmp(notified.sound.path,path))break;
  }
  assert(j<5);mask|=1u<<j;
  report(id,0,350);assert(frame(now+349)&&count==i&&s->pending.pending);
  assert(frame(now+350)&&count==i+1&&!s->pending.pending);
  assert(frame(now+400)&&count==i+1&&!native&&!sent);
 }
 assert(mask==31);
 for(int i=0;i<5;i++){
  reset();eventName=r.notify;vehicleSerial=93;
  if(i!=0)g_entities[2].health=-1;
  assert(GscSoundNotifyInvoke(NULL,&r,error,sizeof(error)));
  C1NIdentity id=C1N_PacketIdentity(&notified);
  if(i==0)g_entities[2].health=-1; /* destroyed while the effect plays */
  if(i==1)vehicleSerial=0;
  if(i==2)vehicleSerial++;
  if(i==3)generation++;
  if(i==4){vehicleSerial++;g_entities[2].health=80;}
  report(id,0,300);
  assert(frame(1300)&&!s->pending.pending&&count==(i==0));
 }
 for(int change=0;change<=1;change++){
  reset();eventName=r.notify;vehicleSerial=93;g_entities[2].health=-2;
  assert(GscSoundNotifyInvoke(NULL,&r,error,sizeof(error)));
  changeOnDelivery=change;
  assert(GscSoundNotifyInvoke(NULL,&r,error,sizeof(error))==!change);
  assert(native==1&&count==1&&s->pending.pending==!change&&loadedCount==2-change);
 }
 /* The frame collects all completions before delivering them. An
  * earlier callback may start another sound for this same entity. */
 for(int replace=0;replace<=1;replace++){
  C1NOps ops=GscSoundNotifyOps();
  reset();eventName=r.notify;vehicleSerial=93;g_entities[2].health=-2;
  assert(GscSoundNotifyInvoke(NULL,&r,error,sizeof(error)));
  C1NIdentity first=C1N_PacketIdentity(&notified);
  report(first,0,300);level.time=1300;
  assert(C1N_Frame(&s->pending,level.time,&ops)&&gscSoundEventCount==1&&!s->pending.pending);
  if(replace){vehicleSerial++;g_entities[2].health=80;}
  assert(GscSoundNotifyInvoke(NULL,&r,error,sizeof(error)));
  C1NIdentity second=C1N_PacketIdentity(&notified);
  assert(second.sequence>first.sequence&&C1N_SameOwner(&first,&second));
  report(second,0,350);
  assert(frame(1300)&&count==!replace&&s->pending.pending&&!native);
  assert(frame(1650)&&count==2-replace&&!s->pending.pending);
  assert(frame(1700)&&count==2-replace&&!gscSoundEventCount);
 }
 const char *refused[]={"Dirt_skid","Dirt_skid","spoken","effect","weapon","heavy","pair"};
 for(int i=0;i<7;i++){
  reset();g_entities[2].health=-1;vehicleSerial=i?93:0;
  r.alias=refused[i];r.mode=i!=1;
  assert(!GscSoundNotifyInvoke(NULL,&r,error,sizeof(error))&&strstr(error,"core=9"));
  assert(!loadedCount&&!sent&&!count&&!s->pending.pending);
 }
 puts("PASS all five loaded skid variants, moving hull death, queued replacement, retirement and channel guards");
}
static void no_mixer_reply(void){
 reset();
 /* Without a mixer reset CGAME accepts no streams. Leave the script
  * timer to deliver its own notification even when the pool fills. */
 C1NIdentity first=play("implicit",1),longRun=play("effect",-1);
 report(longRun,0,29000);
 for(int i=2;i<C1V_AUTO_TRACKS;i++)play("effect",-1);
 assert(gscSoundAuto.used==C1V_AUTO_TRACKS&&!stops&&!count);
 assert(frame(1000+C1N_FALLBACK_MS-1)&&!count&&!stops);
 assert(C1V_AutoFind(&gscSoundAuto,&first)==0);
 assert(frame(1000+C1N_FALLBACK_MS)&&count==1&&!stops&&!s->pending.pending);
 assert(C1V_AutoFind(&gscSoundAuto,&first)<0&&C1V_AutoFind(&gscSoundAuto,&longRun)==1);
 C1NIdentity next=play("implicit",1);
 assert(C1V_AutoFind(&gscSoundAuto,&next)==0);
 report(first,0,19000);report(first,1,0);
 assert(!s->voiceFailed&&s->pending.duration==-1);
 assert(frame(1000+2*C1N_FALLBACK_MS)&&count==2&&!stops);
 assert(C1V_AutoFind(&gscSoundAuto,&next)<0&&C1V_AutoFind(&gscSoundAuto,&longRun)==1);
 report(longRun,1,29000);
 assert(!gscSoundAuto.used&&frame(31000)&&count==2&&!stops);
 /* An acknowledged dialog can outlast the fallback and drain after
  * the script resumes. It retains its stream until the matching reply. */
 reset();first=play("effect",1);
 report(first,0,11500);
 assert(frame(6000)&&!count&&frame(12499)&&!count&&C1V_AutoFind(&gscSoundAuto,&first)==0);
 assert(frame(12500)&&count==1&&frame(31000)&&count==1&&gscSoundAuto.used==1);
 report(first,1,11500);assert(!gscSoundAuto.used&&!stops);
 reset();
 puts("PASS unacknowledged auto stream expiry, 129 starts, reused slots and long acknowledged streams");
}
int main(void){
 no_mixer_reply();
 vehicle_effect();
 reset();
 g_debugMove.integer=1;
 g_entities[2].r.currentOrigin[1]=80;
 uint64_t before=gscTestQuake.sequence;
 assert(GscSoundInvoke(NULL,&owner,"heavy",1,error,sizeof(error)));
 assert(loadedCount==1&&loaded.entity==owner.slot&&loaded.origin[1]==80&&loaded.sequence==before+1);
 assert(!strcmp(loaded.path,"sound/fx/blast.wav")&&!loaded.channel&&loaded.gain==1.5f*C1S_ALIAS_GAIN);
 assert(loaded.pitch==1&&loaded.dist_min==5000&&!loaded.dist_max);
 assert(GscSoundInvoke(NULL,&owner,"cool",1,error,sizeof(error)));
 assert(loadedCount==2&&loaded.sequence==before+2&&loaded.channel==2&&loaded.gain==1);
 assert(loaded.pitch>=.9f&&loaded.pitch<=1.1f&&loaded.dist_min==1250&&loaded.dist_max==5000);
 assert(GscSoundInvoke(NULL,&owner,"pump",1,error,sizeof(error)));
 assert(loadedCount==3&&loaded.sequence==before+3&&!loaded.channel&&loaded.gain==1);
 assert(loaded.pitch==1&&loaded.dist_min==800&&loaded.dist_max==2500);
 assert(!GscSoundInvoke(NULL,&owner,"invalid",1,error,sizeof(error))&&strstr(error,"alias=invalid"));
 assert(loadedCount==3&&gscTestQuake.sequence==before+3&&!sent&&!stops&&!s->pending.pending);
 GscSoundNotifyRequest r={owner,"heavy","finished",2,1,1,0};
 assert(GscSoundNotifyInvoke(NULL,&r,error,sizeof(error))&&loadedCount==4&&s->pending.pending);
 assert(notified.sound.sequence==before+4&&!notified.sound.channel&&notified.sound.dist_min==5000);
 report(C1N_PacketIdentity(&notified),0,350);
 assert(frame(1349)&&!count&&frame(1350)&&count==1&&frame(1500)&&count==1);
 g_debugMove.integer=0;
 g_entities[2].r.currentOrigin[1]=0;
 puts("PASS loaded C1S parameters and one C1N completion at the reported sample deadline");
 reset();
 C1NIdentity speech=play("spoken",1);
 assert(GscSoundInvoke(NULL,&owner,"fly",1,error,sizeof(error)));
 assert(loadedCount==1&&loaded.entity==owner.slot&&loaded.channel==C1S_ANNOUNCER);
 assert(!strcmp(loaded.path,"sound/fx/fly.wav")&&loaded.gain==1.5f*C1S_ALIAS_GAIN);
 assert(loaded.pitch>=.9f&&loaded.pitch<=1.05f&&loaded.dist_min==100000&&!loaded.dist_max);
 assert(!stops&&s->voiceActive&&s->pending.pending&&s->pending.identity.sequence==speech.sequence);
 report(speech,0,350);report(speech,1,350);
 assert(frame(1349)&&!count&&frame(1350)&&count==1);
 reset();
 r.alias="fly";
 assert(GscSoundNotifyInvoke(NULL,&r,error,sizeof(error))&&loadedCount==1&&s->pending.pending);
 assert(notified.sound.channel==C1S_ANNOUNCER&&notified.sound.entity==owner.slot);
 report(C1N_PacketIdentity(&notified),0,650);
 assert(frame(1649)&&!count&&frame(1650)&&count==1);
 puts("PASS announcer one-shot preserves pending speech and reports its own C1N duration");
 const char*fx[]={"implicit","effect","spoken"};
 for(int a=0;a<3;a++)for(int b=0;b<3;b++){
  reset();
  C1NIdentity id=play(fx[a],1),ac=play(fx[b],-1);
  assert(!stops&&s->pending.identity.sequence==id.sequence);
  report(ac,0,350);report(ac,1,0);assert(!s->voiceFailed&&s->pending.duration==-1);
  report(id,0,808);report(id,1,808);
  assert(!gscSoundAuto.used&&frame(1807)&&!count&&frame(1808)&&count==1);
  assert(frame(5000)&&count==1&&!native);
 }
 puts("PASS 9 pending/optional stream pairs with independent deadlines and failed optional starts");
 for(int a=0;a<3;a++)for(int b=0;b<3;b++)
 for(int x=0;x<2;x++)for(int y=0;y<2;y++){
  reset();
  C1NIdentity old=play(fx[a],x),next=play(fx[b],y);
  assert(count==1&&native==1&&s->pending.pending==(x&&y));
  report(old,0,70);report(old,1,0);
  if(s->voiceFailed)fprintf(stderr,"previous=%s next=%s flags=%d/%d\n",fx[a],fx[b],x,y);
  assert(!s->voiceFailed);
  report(next,0,630);report(next,1,630);
  assert(frame(1629)&&count==1&&frame(1630)&&count==1+(x&&y));
  assert(frame(5000)&&count==1+(x&&y)&&!gscSoundAuto.used);
 }
 puts("PASS 36 replacement combinations, synchronous waiter delivery and late old failures");
 reset();
 C1NIdentity voice=play("spoken",-1),ad=play("implicit",1),ac=play("effect",-1);
 assert(GscSoundInvoke(NULL,&owner,"weapon",1,error,sizeof(error)));
 assert(!stops&&s->voiceActive&&gscSoundAuto.used==2);
 report(ad,0,400);report(ac,1,100);report(ad,1,400);
 assert(!gscSoundAuto.used&&s->voiceActive&&frame(1400)&&count==1);
 report(voice,1,550);assert(!s->voiceActive);
 reset();ad=play("implicit",1);report(ad,1,0);
 assert(!frame(2000)&&!count&&*error&&!s->pending.pending&&!gscSoundAuto.used);
 reset();voice=play("spoken",-1);ad=play("effect",1);report(ad,0,0);
 assert(!frame(5000)&&!count&&*error&&stops==1&&stopped[0].sequence==ad.sequence&&s->voiceActive);
 reset();ad=play("implicit",1);ac=play("effect",-1);generation++;
 assert(frame(1100)&&stops==2&&!gscSoundAuto.used&&!s->pending.pending);
 owner.generation=generation;voice=play("effect",1);
 report(ad,1,0);report(ac,0,55);
 assert(s->pending.pending&&!s->voiceFailed&&s->pending.duration==-1);
 report(voice,0,800);assert(frame(1900)&&count==1);
 g_entities[2].health=0;assert(frame(2000)&&stops==3&&stopped[2].sequence==voice.sequence);
 reset();hull=1;g_entities[2].health=0;
 ad=play("effect",1);report(ad,0,800);
 assert(frame(1799)&&!count&&s->pending.pending);
 assert(frame(1800)&&count==1&&!s->pending.pending);
 assert(frame(1900)&&count==1);
 for(int i=0;i<3;i++){
  reset();hull=1;g_entities[2].health=0;
  ad=play("effect",1);report(ad,0,800);
  if(!i)hull=0;
  if(i==1)generation++;
  if(i==2)g_entities[2].health=-1;
  assert(frame(1900)&&!count&&!s->pending.pending);
 }
 reset();hull=0;
 assert(!GscSoundInvoke(NULL,&owner,"bad",1,error,sizeof(error))&&strstr(error,"alias=bad")&&!sent);
 play("spoken",-1);play("effect",1);play("implicit",-1);
 GscSoundNotifyReset();assert(stops==3&&!gscSoundAuto.used);
 puts("PASS concurrent loaded effect, refusal, pairwise stop, death, reuse, alias diagnostics and reset");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "stream.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "stream.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "stream.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
