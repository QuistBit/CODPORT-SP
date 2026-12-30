"""Check campaign stream admission, packet round trips and independent auto identities."""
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
static void aliases(void){
 const char*channel[]={"","auto","AuTo","voice","weapon","local"};
 for(int ch=0;ch<6;ch++)for(int profile=0;profile<=4;profile++)
 for(int sub=0;sub<2;sub++)for(int mix=0;mix<2;mix++)for(int loop=0;loop<2;loop++){
  char table[512];
  int n=snprintf(table,sizeof(table),"name,file,channel,type,subtitle,masterslave,loop\n"
   "test,fx/one.wav,%s,streamed,%s,%s,%s\n",channel[ch],sub?"SUBTITLE_TEST":"",
   mix?"master":"",loop?"looping":"nonlooping");
  Cod1SSPlan plan={0};Cod1SSDiagnostic diag={0};
  int ok=Cod1ScriptSoundParseTableSelected(table,n,"test","map",&plan,&diag,profile);
  int yes=!loop&&(((ch<3||ch==5)&&!mix&&!sub&&profile==COD1_SS_CAMPAIGN_VOICE_PROFILE)||
   (ch==3&&(sub?profile!=0:profile==COD1_SS_CAMPAIGN_VOICE_PROFILE)&&(!mix||profile>=2)));
  assert((ok==COD1_SS_RESOURCE_READY)==yes);
  if(yes)assert(plan.count==1&&plan.variants[0].streamed&&
   !strcmp(plan.variants[0].channel,ch==3?"voice":ch==5?"local":"auto"));
  else assert(ok==COD1_SS_RESOURCE_HELD&&!plan.count);
 }
 puts("PASS 240 profile and channel combinations with one-shot, loop, subtitle and mix guards");
}
static C1VPacket packet(unsigned channel){
 C1VPacket p={0};
 Cod1SoundPacket*v=&p.sound.sound;
 v->epoch=7;v->sequence=46;v->entity=80;v->channel=channel;
 v->gain=.8f;v->pitch=1;v->dist_min=50;v->dist_max=2500;
 strcpy(v->path,"sound/fx/test.wav");
 p.sound.session=15;p.sound.generation=3;
 return p;
}
static void packets(void){
 const char*local="name,file,channel,type\nprobe,fx/ride.mp3,local,streamed\n";
 Cod1SSPlan a={0};Cod1SSDiagnostic d={0};
 assert(Cod1ScriptSoundParseTableSelected(local,strlen(local),"probe","map",&a,&d,
   COD1_SS_CAMPAIGN_VOICE_PROFILE)==COD1_SS_RESOURCE_READY);
 assert(a.count==1&&a.variants[0].streamed&&!strcmp(a.variants[0].path,"sound/fx/ride.mp3"));
 C1VPacket localPacket=packet(5);
 strcpy(localPacket.sound.sound.path,a.variants[0].path);
 char command[C1V_CAPACITY];
 assert(C1V_EncodePacket(command,sizeof(command),&localPacket));
 localPacket.sound.sound.channel=3;assert(!C1V_EncodePacket(command,sizeof(command),&localPacket));
 char b[C1V_CAPACITY];
 const char*args[C1V_ARGC];C1VPacket read;
 for(unsigned ch=0;ch<6;ch++)for(int sub=0;sub<2;sub++)for(int mix=0;mix<=2;mix++){
  C1VPacket p=packet(ch);cod1VoiceRequest r={0};
  if(sub)strcpy(p.subtitle,"SUBTITLE_TEST");
  p.mix_mode=mix;p.slave_cap=mix==2?.4f:0;
  int ok=ch==3||((!ch||ch==5)&&!sub&&!mix);
  assert(C1V_EncodePacket(b,sizeof(b),&p)==ok);
  r.packet=p.sound;r.mix_mode=p.mix_mode;r.slave_cap=p.slave_cap;r.incarnation=1;
  for(unsigned j=1;j<=4;j++)if(j!=C1V_STREAM_RESET){
   r.operation=j;assert(C1V_RequestValid(&r)==(ch==3||((!ch||ch==5)&&!mix)));
  }
  if(!ok)continue;
  int n=0;for(char*t=strtok(b," ");t;t=strtok(NULL," ")){assert(n<C1V_ARGC);args[n++]=t;}
  assert(n==C1V_ARGC&&C1V_DecodePacket(n,args,&read)&&!memcmp(&read,&p,sizeof(p)));
  for(int j=C1N_ARGC;j<C1V_ARGC;j++){
   const char*saved=args[j];args[j]=NULL;
   assert(!C1V_DecodePacket(n,args,&read));args[j]=saved;
  }
  args[6]="00000000";
  assert(C1V_DecodePacket(n,args,&read)==(!sub&&!mix));
  args[6]="00000002";assert(!C1V_DecodePacket(n,args,&read));
 }
 puts("PASS 36 command shapes and 108 stream operations, auto/voice channels, captions and invalid packets");
}
static void identities(void){
 C1VAutoStreams streams={0};
 C1VPacket p=packet(0);C1NIdentity first=C1N_PacketIdentity(&p.sound),id;
 assert(C1V_AutoOpen(&streams,&first)==0&&C1V_AutoOpen(&streams,&first)<0);
 assert(C1V_AutoFind(&streams,&first)==0);
 for(int j=0;j<5;j++){
  id=first;
  switch(j){case 0:id.sequence++;break;case 1:id.epoch++;break;case 2:id.entity++;break;
   case 3:id.generation++;break;case 4:id.session++;break;}
  assert(!C1V_AutoClose(&streams,&id)&&C1V_AutoFind(&streams,&first)==0);
 }
 for(int j=1;j<C1V_AUTO_TRACKS;j++){
  id=first;id.sequence+=j;assert(C1V_AutoOpen(&streams,&id)==j);
 }
 ++id.sequence;assert(C1V_AutoOpen(&streams,&id)<0);
 assert(C1V_AutoClose(&streams,&first)&&C1V_AutoOpen(&streams,&id)==0&&!C1V_AutoClose(&streams,&first));
 for(int j=C1V_AUTO_TRACKS-1;j>=0;j--){
  id=streams.slot[j];assert(C1V_AutoClose(&streams,&id)&&streams.used==(unsigned)j);
 }
 puts("PASS overlapping auto streams, stale generation, session, epoch, sequence, slot exhaustion and reuse");
}
int main(void){aliases();packets();identities();return 0;}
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
