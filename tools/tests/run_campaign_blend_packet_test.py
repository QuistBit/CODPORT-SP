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
 puts("PASS 4004 blend packet round trips, distinct refresh rounding, old streams, samples and retirement");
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
        (path / "test.c").write_text(CHECK.replace("/* tokenizer */", tokenizer()), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/I", GAME, "test.c",
                        "/link", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
