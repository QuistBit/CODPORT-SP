"""Synthetic CSV and import ownership checks. No assets, audio, decoder or game."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
CAMPAIGN = ROOT / "tools/source-revisions/campaign/src"

PRE = r'''
#define _CRT_SECURE_NO_WARNINGS
#include <assert.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define BG_COD1_VIEWPROFILE_H
#define CW_VIEW_PATH 64
'''

HOST = r'''
#include "bg_cod1_music.h"
typedef int fileHandle_t;
enum { GT_SINGLE_PLAYER=2, GSC_MUSIC_PLAY=1, GSC_MUSIC_STOP=2, FS_READ=0, KEYCATCH_UI=1 };
typedef struct {int kind,transition_ms;char alias[128];} GscMusicEvent;
static uint64_t gscTestId=31;
static int gscTestEntityMode=43,current=1;
static struct {int integer;} g_gametype={GT_SINGLE_PLAYER},cg_norender,cg_debugAnim;
static struct {int restarted;} level;
static struct {int time;} cg;
static struct {const char *mapname;} cgs={"maps/sample.bsp"};
#define G_Cod1MapEntities() 1
#define GscTestModuleReadCurrent() current
#define COD1_GSC_VFS_CALLOC calloc
#define COD1_GSC_VFS_FREE free
#define GscTestError(dst,n,what) snprintf(dst,n,"%s",what)
#define Q_stricmp _stricmp
#define CG_Printf(...) ((void)0)
static char table[1024],second[1024],command[256];
static const char *map="sample",*arg="start_test";
static int sends,missing,duplicate,cancelRead,argcTest=2;
static int trap_FS_GetFileList(const char *dir,const char *ext,char *out,int n){
 assert(!strcmp(dir,"soundaliases")&&!strcmp(ext,".csv")&&n>=12);
 memcpy(out,"a.csv\0b.csv",12);
 return duplicate?2:1;
}
#define trap_Cod1FS_GetFileList trap_FS_GetFileList
static int trap_FS_FOpenFile(const char *path,int *file,int mode){
 assert(mode==FS_READ);
 if(!strcmp(path,"soundaliases/a.csv")||!strcmp(path,"soundaliases/b.csv")){
  *file=second[0]&&!strcmp(path,"soundaliases/b.csv")?3:1;
  return (int)strlen(*file==3?second:table);
 }
 assert(!strcmp(path,"sound/metadata/test.mp3"));
 *file=missing?0:2;
 return missing?-1:1;
}
static void trap_FS_Read(char *out,int n,int file){
 /* Only metadata can be read. The second handle exposes existence alone. */
 const char *source=file==3?second:table;
 assert((file==1||file==3)&&n==(int)strlen(source));
 memcpy(out,source,(size_t)n);
 if(cancelRead)current=0;
}
static void trap_FS_FCloseFile(int file){assert(file==1||file==2||file==3);}
static void trap_Cvar_VariableStringBuffer(const char *name,char *out,int n){
 assert(!strcmp(name,"mapname"));snprintf(out,n,"%s",map);
}
static void trap_SendServerCommand(int to,const char *text){
 assert(to==-1);++sends;snprintf(command,sizeof(command),"%s",text);
}
#include "gsc_host/g_cod1_music_host.inc"

/* Track ownership only. No raw samples, media access or output device. */
typedef struct {int file,kill;char loop[4];} streamingSound_t;
static streamingSound_t streamingSounds[1];
static int s_rawend[1],numStreamingSounds;
static int s_soundtime=100,crit=1;
static struct {int speed;} dma={1000};
static struct {int s_soundStarted;} snd={1};
static unsigned module=19;
static unsigned CL_Cod1AmbientServerId(void){return module;}
/* Campaign snd_dma.c supplies this reader before the stream adapter. */
#define SND_COD1_LOADED_OWNER_H
static int S_Cod1AliasMasterActive(void);
#define Sys_EnterCriticalSection(x) ((void)0)
#define Sys_LeaveCriticalSection(x) ((void)0)
#define Sys_EndStreamedFile(x) ((void)0)
#define FS_FCloseFile(x) ((void)0)
#define Cvar_Set(k,v) ((void)0)
'''

BOUNDARY = r'''
static int starts,mediaFault;
static int S_Cod1MusicPath(const char *s,char *d,int n){
 assert(!strcmp(s,"sound/metadata/test.mp3"));
 if(mediaFault==1)S_Cod1MusicRoleReset();
 snprintf(d,n,"fixture");
 return 1;
}
static int S_Cod1MusicMedia(const char *p){assert(!strcmp(p,"fixture"));return mediaFault!=2;}
static void S_StartBackgroundTrack(const char *intro,const char *loop,int fade){
 assert(!strcmp(intro,"fixture")&&intro==loop&&!fade);
 ++starts;
 if(mediaFault==3)S_Cod1MusicRoleReset();
 streamingSounds[0].file=23;streamingSounds[0].kill=0;numStreamingSounds=1;
}
'''

VOICE = r'''
typedef struct {
 struct {int mix_mode,incarnation;struct {struct {int epoch;} sound;} packet;} request;
 struct {struct {int kill;} stream;int end;} *mix;
 int draining;
} SCVTrack;
static SCVTrack scvTracks[2];
static int scvUpper,scvEpoch,scvIncarnation;
static unsigned scvModule;
static int voiceLive,loadedLive;
#define SCV_Reserved(i) ((i)==1)
#define SCV_SourceActive(t) voiceLive
#define SCV_EffectsEpoch() 7
static int S_Cod1LoadedMasterActive(void){return loadedLive;}
'''

CHECKS = r'''
static int calls;
static cod1MusicPlayback received;
static int trap_Cod1ScriptMusic(const cod1MusicPlayback *event){
 ++calls;received=*event;
 return S_Cod1ScriptMusic(event);
}
#define trap_Key_GetCatcher() 0
static int trap_Argc(void){return argcTest;}
static void trap_Argv(int i,char *out,int n){assert(i==1);snprintf(out,n,"%s",arg);}
#include "../cgame/cg_cod1_music.inc"
static void row(const char *role,const char *channel,const char *type,const char *spec){
 snprintf(table,sizeof(table),
  "name,file,vol_min,channel,type,masterslave,loadspec\n"
  "start_test,metadata/test.mp3,1.2,%s,%s,%s,%s\n",channel,type,role,spec);
}
static int emit(void){
 char why[160]={0};
 GscMusicEvent e={GSC_MUSIC_PLAY,0,"start_test"};
 return GscTestMusicPlay(NULL,31,750,&e,why,sizeof(why));
}
static void deny(void){
 const int issued=sends,prior=calls;
 assert(!emit()&&sends==issued);
 CG_Cod1MusicCommand(COD1_MUSIC_PLAY);
 assert(calls==prior);
}
static void stopNow(void){
 const cod1MusicPlayback stop={COD1_MUSIC_STOP,0};
 assert(S_Cod1ScriptMusic(&stop)==1&&!SCV_MasterActive());
}
static void mapRows(void){
 const char *a="start_test,metadata/test.mp3,1.25,music,streamed,,sample \n";
 const char *b="START_TEST,metadata/test.mp3,1.2,music,streamed,master,other\n";
 const char *head="name,file,vol_min,channel,type,masterslave,loadspec\n";
 int order,split;
 const char *savedMap=map,*savedCgs=cgs.mapname;
 for(order=0;order<2;++order)for(split=0;split<2;++split){
  int prior=calls,issued=sends;
  const char *first=order?b:a,*last=order?a:b;
  second[0]=0;
  snprintf(table,sizeof(table),"%s%s%s",head,first,split?"":last);
  if(split)snprintf(second,sizeof(second),"%s%s",head,last);
  duplicate=split;
  map="sample";cgs.mapname="maps/SAMPLE.bsp";
  assert(emit()&&sends==issued+1);
  CG_Cod1MusicCommand(COD1_MUSIC_PLAY);
  assert(calls==prior+1&&received.plan.gain==1.25f&&received.kind==COD1_MUSIC_PLAY);
  stopNow();
  map="other";cgs.mapname="maps\\OtHer.BSP";
  assert(emit()&&sends==issued+2);
  CG_Cod1MusicCommand(COD1_MUSIC_PLAY);
  assert(calls==prior+2&&received.plan.gain==1.2f&&received.kind==COD1_MUSIC_PLAY_MASTER);
  stopNow();
  map="third";cgs.mapname="maps/third.bsp";deny();
  map="sample";cgs.mapname="maps/sample.bsp";
  if(split){
   snprintf(table,sizeof(table),"%s%s",head,a);
   snprintf(second,sizeof(second),"%s%s",head,a);
  }else snprintf(table,sizeof(table),"%s%s%s",head,a,a);
  deny();
  duplicate=0;second[0]=0;
 }
 {
  const char *bad[]={"!","other ! ","!!sample","! !sample","\"other"};
  for(unsigned i=0;i<sizeof(bad)/sizeof(bad[0]);++i){
   snprintf(table,sizeof(table),"%s%sstart_test,metadata/test.mp3,1,music,streamed,,%s\n",head,a,bad[i]);
   deny();
  }
 }
 snprintf(table,sizeof(table),"%s%sstart_test,metadata/test.mp3,1,music,streamed,,other ! Sample\n",head,a);
 assert(emit());
 CG_Cod1MusicCommand(COD1_MUSIC_PLAY);
 assert(received.plan.gain==1.25f&&received.kind==COD1_MUSIC_PLAY);
 stopNow();
 map=savedMap;cgs.mapname=savedCgs;
}
static void numericRole(void){
 const int prior=calls,issued=sends,started=starts;
 cod1MusicPlayback slave,bad,stop={COD1_MUSIC_STOP,10};
 /* Synthetic row and file-presence stub only. */
 snprintf(table,sizeof(table),
  "name,file,vol_min,channel,type,masterslave,loadspec\n"
  "start_test,metadata/test.mp3,1.25,music,streamed,0.75,sample\n");
 assert(emit()&&sends==issued+1&&!strcmp(command,"cod1_mu_play start_test"));
 CG_Cod1MusicCommand(COD1_MUSIC_PLAY);
 assert(calls==prior+1&&starts==started+1&&received.kind==COD1_MUSIC_PLAY_SLAVE);
 assert(received.slaveCap==0.75f&&received.plan.gain==1.25f&&!received.plan.looping);
 assert(S_Cod1MusicGain()==1.0f&&!SCV_MasterActive());
 slave=received;
 loadedLive=1;
 assert(!S_Cod1MusicMasterActive()&&S_Cod1MusicGain()==0.75f*0.8f);
 assert(S_Cod1ScriptMusic(&slave)==2&&starts==started+1);
 ++module;assert(S_Cod1MusicGain()==1.0f);--module;
 ++dma.speed;assert(S_Cod1MusicGain()==1.0f);--dma.speed;
 --s_soundtime;assert(S_Cod1MusicGain()==1.0f);++s_soundtime;
 streamingSounds[0].kill=1;assert(S_Cod1MusicGain()==1.0f);streamingSounds[0].kill=0;
 loadedLive=0;assert(S_Cod1MusicGain()==1.0f);
 scvTracks[1].mix=calloc(1,sizeof(*scvTracks[1].mix));assert(scvTracks[1].mix);
 scvTracks[1].request.packet.sound.epoch=scvEpoch=7;
 scvTracks[1].request.incarnation=scvIncarnation=1;
 scvModule=module;scvUpper=voiceLive=scvTracks[1].request.mix_mode=1;
 assert(SCV_MasterActive()&&S_Cod1MusicGain()==0.75f*0.8f);
 assert(S_Cod1ScriptMusic(&stop)==1);s_soundtime+=5;
 assert(S_Cod1MusicGain()==0.75f*0.8f*0.5f);
 voiceLive=0;assert(S_Cod1MusicGain()==0.5f);
 s_soundtime+=5;assert(S_Cod1MusicGain()==0);stopNow();
 free(scvTracks[1].mix);scvTracks[1].mix=NULL;scvUpper=0;
 loadedLive=1;
 assert(S_Cod1ScriptMusic(&slave)==1&&S_Cod1MusicGain()==0.75f*0.8f);
 S_Cod1MusicRoleReset();assert(S_Cod1MusicGain()==1.0f);stopNow();
 bad=slave;bad.slaveCap=2;assert(S_Cod1ScriptMusic(&bad)==1&&S_Cod1MusicGain()==1.0f);stopNow();
 bad=slave;bad.slaveCap=0;assert(S_Cod1ScriptMusic(&bad)==1&&S_Cod1MusicGain()==0);stopNow();
 bad=slave;bad.slaveCap=NAN;assert(!S_Cod1ScriptMusic(&bad));
 bad.slaveCap=-1;assert(!S_Cod1ScriptMusic(&bad));
 bad.slaveCap=5;assert(!S_Cod1ScriptMusic(&bad));
 module=0;assert(!S_Cod1ScriptMusic(&slave));module=19;
 assert(starts==started+4);
 loadedLive=0;
 missing=1;deny();missing=0;
 duplicate=1;deny();duplicate=0;
 row("0.75","music","streamed","other");deny();
 row("0.75","voice","streamed","sample");deny();
 row("0.75","music","loaded","sample");deny();
}
int main(void){
 cod1MusicPlayback role,other,stop={COD1_MUSIC_STOP,10};
 int i;
 const char *unsupported[]={" 0.75","1.2x","0x1","5","0.","1e2","master2"," master","slave","NaN","-1"};
 assert(sizeof(cod1MusicPlayback)==80&&COD1_MUSIC_PLAY==1&&COD1_MUSIC_STOP==2);
 row("MaStEr","music","streamed","sample");
 assert(emit()&&sends==1&&!strcmp(command,"cod1_mu_play start_test"));
 CG_Cod1MusicCommand(COD1_MUSIC_PLAY);
 assert(calls==1&&starts==1&&received.kind==COD1_MUSIC_PLAY_MASTER&&!received.transitionMs);
 assert(received.plan.gain==1.2f&&!received.plan.looping&&SCV_MasterActive());
 role=received;other=role;other.kind=COD1_MUSIC_PLAY;
 assert(S_Cod1ScriptMusic(&other)==2&&SCV_MasterActive()&&starts==1);
 streamingSounds[0].kill=1;assert(!SCV_MasterActive());streamingSounds[0].kill=0;
 streamingSounds[0].file++;assert(!SCV_MasterActive());streamingSounds[0].file--;
 dma.speed++;assert(!SCV_MasterActive());dma.speed--;
 s_soundtime--;assert(!SCV_MasterActive());s_soundtime++;
 module++;assert(!SCV_MasterActive());module--;
 assert(SCV_MasterActive()&&S_Cod1ScriptMusic(&stop)==1);
 s_soundtime+=9;assert(SCV_MasterActive());
 s_soundtime++;assert(!SCV_MasterActive());stopNow();
 row("","music","streamed","sample");
 CG_Cod1MusicCommand(COD1_MUSIC_PLAY);
 assert(calls==2&&starts==2&&received.kind==COD1_MUSIC_PLAY&&!SCV_MasterActive());
 stopNow();
 for(i=0;i<sizeof(unsupported)/sizeof(unsupported[0]);i++){
  row(unsupported[i],"music","streamed","sample");deny();
 }
 row("master","voice","streamed","sample");deny();
 row("master","music","loaded","sample");deny();
 row("master","music","streamed","other");deny();
 row("master","music","streamed","sample !sample");deny();
 row("master","music","streamed","sample");
 missing=1;deny();missing=0;
 duplicate=1;deny();duplicate=0;
 i=sends;
 gscTestEntityMode=13;assert(!emit());gscTestEntityMode=43;
 ++gscTestId;assert(!emit());--gscTestId;
 level.restarted=1;assert(!emit());level.restarted=0;
 cancelRead=1;assert(!emit()&&!current);cancelRead=0;current=1;
 assert(sends==i);
 argcTest=3;CG_Cod1MusicCommand(COD1_MUSIC_PLAY);argcTest=2;assert(calls==2);
 other=role;other.kind=99;assert(!S_Cod1ScriptMusic(&other));
 other=role;other.transitionMs=1;assert(!S_Cod1ScriptMusic(&other));
 other=role;other.plan.looping=2;assert(!S_Cod1ScriptMusic(&other));
 module=0;assert(!S_Cod1ScriptMusic(&role));module=19;
 assert(starts==2&&!SCV_MasterActive());
 for(mediaFault=1;mediaFault<=3;mediaFault++){
  assert(!S_Cod1ScriptMusic(&role)&&!SCV_MasterActive());
  stopNow();
 }
 mediaFault=0;
 assert(S_Cod1ScriptMusic(&role)==1&&SCV_MasterActive());
 S_Cod1MusicRoleReset();assert(!SCV_MasterActive());stopNow();
 assert(S_Cod1ScriptMusic(&role)==1&&SCV_MasterActive());
 s_cod1Music.active=0; /* Legacy replacement, same numeric file. */
 assert(S_Cod1ScriptMusic(&stop)==1&&!SCV_MasterActive());stopNow();
 mapRows();numericRole();
 puts("PASS map-scoped aliases, stream ownership, numeric caps, master changes and resets");
 return 0;
}
'''

def fixture():
    view=(SRC/'game/bg_cod1_viewprofile.h').read_text('utf-8')
    path=view[view.index('static int CW_ViewPath('):view.index('/* Internal renderer resource key:')]
    owner=(SRC/'client/snd_cod1_music.inc').read_text('utf-8')
    control=owner[owner.index('static struct {'):owner.index('/* Existing streamer expects')]
    script=owner[owner.index('int S_Cod1ScriptMusic('):]
    voice=(CAMPAIGN/'client/snd_cod1_voice.inc').read_text('utf-8')
    live=voice[voice.index('static int SCV_MasterActive('):voice.index('/* Unpublished GSC actors')]
    loaded=(SRC/'client/snd_cod1_loaded_owner.inc').read_text('utf-8')
    reader=loaded[loaded.index('static int S_Cod1AliasMasterActive('):loaded.index('void S_Cod1LoadedMix(')]
    return '\n'.join((PRE,path,HOST,control,BOUNDARY,script,VOICE,live,reader,CHECKS))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asan',action='store_true')
    args=parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='cod1_alias_role_') as folder:
        work=Path(folder)
        (work/'test.c').write_text(fixture(),encoding='utf-8')
        mode=['/Od','/Zi','/fsanitize=address'] if args.asan else ['/O2']
        subprocess.run(['cl','/nologo','/std:c11','/W3','/MT','/I'+str(SRC/'game'),
                        *mode,'test.c','/link','/incremental:no'],check=True,cwd=work)
        subprocess.run([work/'test.exe'],check=True,cwd=work)
