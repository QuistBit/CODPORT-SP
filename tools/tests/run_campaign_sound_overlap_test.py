"""Preserve an active voice notification when the same speaker plays a one-shot."""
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
#include "bg_cod1_script_sound.h"
#include "bg_cod1_sound_notify_packet.h"
typedef struct {
 struct {unsigned slot,generation;} owner;
 struct {uint64_t epoch;} scene;
 int argc;
 Cod1SSPlan plan;
} GscSoundCall;
typedef struct {
 C1NPending pending;
 C1NPacket voicePacket;
 int voiced,loadedCaption,voiceFailed,pendingSeparate,voiceHasNotify,pendingAuto;
} GscSoundOwner;
static GscSoundOwner gscSoundOwners[2];
static int gscSoundStreamedSelected=COD1_SS_CAMPAIGN_VOICE_PROFILE;
static uint64_t gscTestId=88;
static int delivered;
static int current(void*u,const C1NIdentity*id){
 return id->epoch==5&&id->session==88&&id->entity==1&&id->generation==29&&id->sequence==302;
}
static int notify(void*u,const C1NIdentity*id,const char*name){
 assert(current(u,id)&&!strcmp(name,"animscript facesound"));
 ++delivered;
 return 1;
}
/* separate effect */
int main(void){
 static const char*channels[]={"auto","weapon","item","body","local","voice","music"};
 GscSoundOwner*side=gscSoundOwners+1;
 C1NIdentity id={5,88,302,1,29};
 C1NOps ops={NULL,current,notify};
 GscSoundCall c={0};
 GscSoundOwner initial;
 c.argc=1;c.scene.epoch=5;c.owner.generation=29;c.owner.slot=1;c.plan.count=2;
 assert(C1N_Begin(&side->pending,&id,"animscript facesound",1,500,&ops));
 assert(C1N_Report(&side->pending,&id,1250,600,&ops));
 side->voiced=1;side->voicePacket.sound.channel=3;side->voicePacket.sound.sequence=302;
 side->voicePacket.sound.epoch=id.epoch;side->voicePacket.sound.entity=id.entity;
 side->voicePacket.session=id.session;side->voicePacket.generation=id.generation;
 initial=*side;
 for(int i=0;i<7;i++)for(int j=0;j<7;j++){
  strcpy(c.plan.variants[0].channel,channels[i]);strcpy(c.plan.variants[1].channel,channels[j]);
  assert(GscSoundSeparateEffect(&c)==(i<5&&j<5));
  assert(!memcmp(&initial,side,sizeof(initial)));
 }
 strcpy(c.plan.variants[0].channel,"auto");strcpy(c.plan.variants[1].channel,"item");
 for(int k=0;k<15;k++){
  GscSoundCall v=c;*side=initial;
  switch(k){
   case 0:v.scene.epoch++;break;
   case 1:v.owner.generation++;break;
   case 2:v.plan.variants[0].streamed=1;break;
   case 3:v.plan.variants[1].subtitle[0]='x';break;
   case 4:v.argc=2;break;
   case 5:v.plan.count=0;break;
   case 6:side->voiced=0;break;
   case 7:side->pending.pending=0;break;
   case 8:side->pending.identity.session++;break;
   case 9:side->pending.identity.entity--;break;
   case 10:side->voiceFailed=1;break;
   case 11:side->voicePacket.sound.sequence++;break;
   case 12:side->pendingSeparate=1;break;
   case 13:side->voicePacket.sound.channel=2;break;
   case 14:side->loadedCaption=1;break;
  }
  assert(!GscSoundSeparateEffect(&v));
 }
 *side=initial;
 /* A second voice plays without a waiter while the first completion
  * is still due. The reload effect owns a separate channel. */
 side->pendingSeparate=1;side->voicePacket.sound.sequence=306;
 strcpy(c.plan.variants[0].channel,"weapon");
 for(int k=0;k<11;k++){
  GscSoundOwner next=*side;
  switch(k){
   case 1:next.voicePacket.sound.epoch++;break;
   case 2:next.voicePacket.session++;break;
   case 3:next.voicePacket.sound.entity--;break;
   case 4:next.voicePacket.generation++;break;
   case 5:next.voicePacket.sound.sequence=301;break;
   case 6:next.voicePacket.sound.channel=2;break;
   case 7:next.voiceHasNotify=1;break;
   case 8:next.pendingAuto=1;break;
   case 9:next.pendingSeparate=2;break;
   case 10:next.voicePacket.sound.sequence=302;break;
  }
  GscSoundOwner keep=*side;*side=next;
  assert(GscSoundSeparateEffect(&c)==!k);
  assert(!memcmp(&next,side,sizeof(next)));
  *side=keep;
 }
 assert(C1N_Frame(&side->pending,1749,&ops)&&!delivered&&GscSoundSeparateEffect(&c));
 assert(C1N_Frame(&side->pending,1750,&ops)&&delivered==1);
 assert(C1N_Frame(&side->pending,1800,&ops)&&delivered==1);
 puts("PASS 49 effect pairs, overlapping reload, 25 rejected plans, original voice completion once");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    host = (ROOT / "src/game/gsc_host/g_cod1_script_sound_notify_host.inc").read_text(encoding="utf-8")
    a = host.index("static int GscSoundSeparateEffect(")
    code = CHECK.replace("/* separate effect */", host[a:host.index("\n}", a) + 2])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "effect.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2", "/fp:precise"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"), "/I" + str(ROOT / "src/qcommon"),
                        "effect.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "effect.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
