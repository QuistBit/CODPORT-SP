"""Check equal-wave blend aliases, versioned loop packets and both rounding points."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_sound_path_test import ROOT, GAME, CAMPAIGN

CHECK = r"""
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include "bg_cod1_loop_sound.h"
#define MAX_STRING_TOKENS 128
static int cmd_argc;
static const char*cmd_argv[MAX_STRING_TOKENS];
static char cmd_tokenized[2048];
/* tokenizer */
/* sound profile */

static const char csv[]=
 "name,file,vol_min,pitch_min,channel,type,dist_min,dist_max,loop,masterslave,loadspec\n"
 "a,g/first take.wav,0,1,weapon,loaded,140,800,looping,master,alpha\n"
 "b,g/first take.wav,1.5,1,weapon,,140,800,looping,master,alpha\n"
 "c,g/low.wav,0,,voice,streamed,500000,500000,looping,,alpha\n"
 "d,g/low.wav,1.25,,voice,streamed,500000,500000,looping,,alpha\n"
 "e,g/first take.wav,1,1,weapon,,140,800,looping,0.5,alpha\n"
 "f,g/first take.wav,1,1,weapon,,140,800,looping,,alpha\n"
 "g,g/low.wav,1.25,,voice,streamed,500000,500000,looping,master,alpha\n"
 "h,g/low.wav,1.25,,voice,streamed,500000,500000,nonlooping,,alpha\n";
static Cod1SSVariant get(const char*name,int expected){
 Cod1SSPlan a={0};Cod1SSDiagnostic diag;
 assert(Cod1ScriptSoundParseTableMode(csv,strlen(csv),name,"alpha",&a,&diag,0,COD1_SS_BLEND_LOOP)==expected);
 assert(a.count==(expected==1));return a.variants[0];
}
static void check(const C1LPacket*p,const char*version){
 char text[C1L_SOUND_CAPACITY];C1LPacket copy;
 memset(&copy,0,sizeof(copy));
 assert(C1L_Encode(text,sizeof(text),p)&&strstr(text,version)==text);
 assert(!C1L_Encode(text,strlen(text),p));
 Cmd_TokenizeString(text);
 assert(cmd_argc==(p->sound.channel?C1L_CHANNEL_ARGC:C1L_SOUND_ARGC));
 assert(C1L_Decode(cmd_argc,cmd_argv,&copy)&&!memcmp(&copy,p,sizeof(copy)));
 if(p->native_parameters==C1L_BLEND){
  cmd_argv[1]="4";assert(!C1L_Decode(cmd_argc,cmd_argv,&copy));cmd_argv[1]="6";
  cmd_argv[22]="00000001";assert(!C1L_Decode(cmd_argc,cmd_argv,&copy));cmd_argv[22]="00000003";
  cmd_argv[23]="00000000";assert(!C1L_Decode(cmd_argc,cmd_argv,&copy));
 }
}
/* An empty type defaults to loaded even when channel is voice.
 * This is a local synthetic alias and goes through the production parser. */
static void residentVoice(void){
 static const char data[]=
  "name,file,vol_min,vol_max,channel,type,dist_min,dist_max,loop,loadspec\n"
  "fall,env/first take.wav,1,1,voice,,1200,3600,looping,alpha\n";
 Cod1SSPlan a={0};Cod1SSDiagnostic diag;Cod1SSVariant v;
 C1LPacket p={0},q={0};
 assert(Cod1LoopSoundParseTable(data,strlen(data),"fall","beta",&a,&diag)==0);
 assert(Cod1LoopSoundParseTable(data,strlen(data),"fall","alpha",&a,&diag)==1&&a.count==1);
 v=a.variants[0];assert(!v.streamed&&v.pitch_min==1&&v.pitch_max==1);
 assert(GscLoopSoundProfile(&v)==C1L_SAMPLE);
 p.native_parameters=GscLoopSoundProfile(&v);
 p.sound.channel=Cod1SS_LoopChannel(v.channel);assert(p.sound.channel==3);
 p.sound.epoch=42;p.sound.sequence=78;p.entity_epoch=5;p.generation=3;p.sound.entity=170;p.live=1;
 strcpy(p.alias,"fall");strcpy(p.sound.path,v.path);
 p.sound.dist_min=v.dist_min;p.sound.dist_max=v.dist_max;
 p.range.volume_min=v.volume_min;p.range.volume_max=v.volume_max;
 p.range.pitch_min=v.pitch_min;p.range.pitch_max=v.pitch_max;p.refresh_gain=.8f;
 {
  C1LPacket stream=p;
  const char table[]="name,file,channel,type,loop,loadspec\n"
     "room,env/take 1.MP3,voice,streamed,looping,alpha\n"
     "loaded,env/test.mp3,voice,loaded,looping,alpha\n";
  Cod1SSPlan m={0};
  assert(Cod1LoopSoundParseTable(table,strlen(table),"room","alpha",&m,&diag)==1&&m.count==1);
  assert(Cod1LoopSoundParseTable(table,strlen(table),"loaded","alpha",&a,&diag)==-1&&
         diag.reason==COD1_SS_REASON_PATH);
  assert(Cod1ScriptSoundParseTableMode(table,strlen(table),"room","alpha",&a,&diag,
                                      0,COD1_SS_BLEND_LOOP)==-1);
  memset(stream.sound.path,0,sizeof(stream.sound.path));
  strcpy(stream.sound.path,m.variants[0].path);
  stream.native_parameters=GscLoopSoundProfile(m.variants);
  assert(stream.native_parameters==1);
  check(&stream,"c1o 4 ");
  stream.sound.channel=0;check(&stream,"c1o 3 ");
  stream.native_parameters=C1L_STREAM_SLAVE;check(&stream,"c1o a ");
  stream.native_parameters=C1L_SAMPLE;assert(!C1L_Valid(&stream));
  stream.native_parameters=C1L_SAMPLE_MASTER;assert(!C1L_Valid(&stream));
  stream.sound.pitch=1;stream.sound.gain=1;
  assert(!C1S_Valid(&stream.sound));
  stream.sound.channel=3;assert(!C1S_Valid(&stream.sound));
  stream.sound.channel=5;assert(C1S_Valid(&stream.sound));
  strcpy(stream.sound.path,"sound/../test.mp3");assert(!C1S_Valid(&stream.sound));
 }
 for(int stream=0;stream<2;stream++)for(int role=1;role<=2;role++)for(int voice=0;voice<2;voice++){
  char table[256];Cod1SSPlan m={0};
  int len=snprintf(table,sizeof(table),"name,file,channel,type,loop,masterslave\nfall,env/first take.wav,%s,%s,looping,%s\n",
     voice?"voice":"auto",stream?"streamed":"loaded",role==1?"master":"slave");
  assert(Cod1LoopSoundParseTable(table,len,"fall","alpha",&m,&diag)==1&&m.count==1);
  assert(m.variants[0].mix_mode==(unsigned)role);
  p.native_parameters=GscLoopSoundProfile(m.variants);
  p.sound.channel=voice?3:0;
  assert(!!C1L_IsSample(&p)==!stream);
  check(&p,stream?(voice?"c1o b ":"c1o a "):(voice?"c1o 9 ":"c1o 8 "));
  cmd_argv[1]=voice?"4":"3";assert(!C1L_Decode(cmd_argc,cmd_argv,&q));
 }
 p.native_parameters=C1L_SAMPLE;p.sound.channel=3;
 assert(C1L_IsSample(&p));check(&p,"c1o 7 ");
 assert(!C1L_Decode(C1L_SOUND_ARGC,cmd_argv,&q));
 cmd_argv[1]="4";assert(!C1L_Decode(cmd_argc,cmd_argv,&q));
 cmd_argv[1]="5";assert(!C1L_Decode(cmd_argc,cmd_argv,&q));
 cmd_argv[1]="6";assert(!C1L_Decode(cmd_argc,cmd_argv,&q));
 cmd_argv[1]="70";assert(!C1L_Decode(cmd_argc,cmd_argv,&q));
 cmd_argv[1]="7";cmd_argv[22]="00000001";assert(!C1L_Decode(cmd_argc,cmd_argv,&q));
 cmd_argv[22]="00000002";cmd_argv[23]="00000000";assert(!C1L_Decode(cmd_argc,cmd_argv,&q));
 cmd_argv[23]="00000002";assert(!C1L_Decode(cmd_argc,cmd_argv,&q));
 p.sound.channel=2;assert(!C1L_Valid(&p));p.sound.channel=3;
 p.live=0;assert(!C1L_Valid(&p));p.live=1;
 memset(p.sound.path,'a',64);p.sound.path[64]=0;assert(!C1L_Valid(&p));
 v.streamed=1;assert(GscLoopSoundProfile(&v)==1);v.streamed=0;
 v.mix_mode=1;assert(GscLoopSoundProfile(&v)==C1L_SAMPLE_MASTER);
 v.mix_mode=2;assert(GscLoopSoundProfile(&v)==C1L_SAMPLE_SLAVE);
 v.mix_mode=3;assert(!GscLoopSoundProfile(&v));v.mix_mode=0;
 v.subtitle[0]='x';assert(!GscLoopSoundProfile(&v));v.subtitle[0]=0;
 strcpy(v.channel,"weapon");assert(!GscLoopSoundProfile(&v));
 strcpy(v.channel,"auto");assert(GscLoopSoundProfile(&v)==C1L_SAMPLE);
}
static void pair(Cod1SSVariant a,Cod1SSVariant b,int channel){
 C1LPacket p={0};C1LBlend out;C1LParameters fresh,right;
 C1LRange r={a.volume_min,a.volume_max,a.pitch_min,a.pitch_max};
 C1LRange s={b.volume_min,b.volume_max,b.pitch_min,b.pitch_max};
 int i,different=0;
 p.sound.epoch=42;p.sound.sequence=78;p.entity_epoch=5;p.generation=3;p.sound.entity=170;
 p.sound.channel=channel;p.live=1;p.native_parameters=C1L_BLEND;
 strcpy(p.alias,"first");strcpy(p.sound.path,a.path);
 p.sound.dist_min=a.dist_min;p.sound.dist_max=a.dist_max;
 for(i=0;i<=1000;i++){
  float f=i/1000.f;
  assert(C1L_BlendPair(&a,&b,f,&p.blend)==channel);
  assert(C1L_BlendDraws(&p.blend,9876,28542,&fresh));
  assert(C1L_ResolveDraws(&r,&s,f,9876,28542,&right));
  assert(!memcmp(&fresh,&right,sizeof(fresh)));
  p.refresh_gain=fresh.refresh_gain;
  assert(C1L_IsSample(&p)==(channel==2));
  check(&p,"c1o 6 ");
  if(fresh.gain!=fresh.refresh_gain){
   different++;
   p.refresh_gain=fresh.gain;assert(!C1L_Valid(&p));p.refresh_gain=fresh.refresh_gain;
  }
 }
 assert(different);
 p.blend.fraction=NAN;assert(!C1L_Valid(&p));p.blend.fraction=1;
 p.blend.first=3;assert(!C1L_Valid(&p));p.blend.first=a.volume_min;
 p.sound.channel=1;assert(!C1L_Valid(&p));p.sound.channel=channel;
 p.live=0;assert(!C1L_Valid(&p));
 assert(!C1L_BlendPair(&a,&b,-.01f,&out)&&!C1L_BlendPair(&a,&b,1.01f,&out));
 b.dist_max++;assert(!C1L_BlendPair(&a,&b,.5f,&out));b.dist_max--;
 b.volume_max++;assert(!C1L_BlendPair(&a,&b,.5f,&out));b.volume_max--;
 b.pitch_min=b.pitch_max=2;assert(!C1L_BlendPair(&a,&b,.5f,&out));b.pitch_min=b.pitch_max=1;
 strcpy(b.path,"sound/other.wav");assert(!C1L_BlendPair(&a,&b,.5f,&out));
}
int main(void){
 Cod1SSVariant a=get("a",1),b=get("b",1),c=get("c",1),d=get("d",1);
 Cod1SSPlan plan;Cod1SSDiagnostic diag;C1LPacket p={0};
 assert(sizeof(C1LBlend)==sizeof(C1LRange));
 assert(Cod1LoopSoundParseTable(csv,strlen(csv),"a","alpha",&plan,&diag)==-1);
 assert(Cod1LoopSoundParseTable(csv,strlen(csv),"c","alpha",&plan,&diag)==1);
 assert(Cod1ScriptSoundParseTableMode(csv,strlen(csv),"a","beta",&plan,&diag,0,COD1_SS_BLEND_LOOP)==0);
 get("e",-1);get("f",-1);get("g",-1);get("h",-1);
 pair(a,b,2);pair(b,a,2);pair(c,d,3);pair(d,c,3);
 p.sound.epoch=1;p.sound.sequence=2;p.entity_epoch=3;p.generation=4;
 check(&p,"c1o 3 ");
 p.live=1;p.native_parameters=1;strcpy(p.alias,"one");strcpy(p.sound.path,a.path);
 p.range.pitch_min=p.range.pitch_max=1;
 check(&p,"c1o 3 ");p.sound.channel=3;check(&p,"c1o 4 ");
 p.sound.channel=0;p.native_parameters=C1L_SAMPLE;check(&p,"c1o 5 ");
 residentVoice();
 puts("PASS 4004 blend round trips, streams, auto/voice samples and retirement");
 return 0;
}
"""


def headers(folder):
    for name in ("script_sound", "script_sound_packet", "script_quake", "loop_sound", "loop_parameters"):
        header = "bg_cod1_" + name + ".h"
        src = CAMPAIGN / header
        if not src.is_file():
            src = GAME / header
        (folder / header).write_bytes(src.read_bytes())


def tokenizer():
    cmd = (ROOT / "src/qcommon/cmd.c").read_text(encoding="latin1")
    start = cmd.index("void Cmd_TokenizeString( const char *text_in ) {")
    return cmd[start:cmd.index("\n}", start) + 2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/fsanitize=address", "/Zi"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        headers(path)
        host = (CAMPAIGN / "gsc_host/g_cod1_loop_sound_host.inc").read_text(encoding="utf-8")
        first = host.index("static int GscLoopSoundProfile(")
        profile = host[first:host.index("\n}", first) + 2]
        code = CHECK.replace("/* tokenizer */", tokenizer()).replace("/* sound profile */", profile)
        (path / "test.c").write_text(code, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/I", GAME, "test.c",
                        "/link", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
