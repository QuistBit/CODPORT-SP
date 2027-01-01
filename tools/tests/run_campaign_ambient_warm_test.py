"""Campaign warm candidate. Synthetic metadata, fake ZIP, VFS, file handles and decoder."""
import argparse
from pathlib import Path
import tempfile
import subprocess

ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/'src'
LIVE=ROOT/'tools/source-revisions/campaign/src'

PRE=r'''
#define _CRT_SECURE_NO_WARNINGS
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
#include <limits.h>
#include <string.h>
#include <errno.h>
#include <io.h>
#include <share.h>
#include <sys/stat.h>
#include <fcntl.h>
#define C1_AMBIENT_WARM 1
#define BG_COD1_VIEWPROFILE_H
#define CW_VIEW_PATH 64
#define MAX_QPATH 64
#define MAX_OSPATH 256
#define Q_stricmp _stricmp
#define Q_stricmpn _strnicmp
#define Com_sprintf snprintf
#define Q_strncpyz(d,s,n) snprintf(d,n,"%s",s)
#define Com_Printf(...) ((void)0)
typedef int fileHandle_t;
enum {qtrue=1,qfalse=0,CA_LOADING=4,CA_ACTIVE=6,UNZ_OK=0,COD_MP3_MAX_INPUT=100,COD_MP3_MAX_PCM=200};
#include "cod1_ambient_warm.h"
'''

FAKE=r'''
static struct {int state;} cls;
static struct {char mapname[MAX_QPATH];int serverId;} cl;
static struct {int demoplaying;} clc;
static struct {int s_soundStarted;} snd;
static struct {unsigned server_id;uint64_t revision;} s_cod1Ambient;
static struct {int integer;} running={1},*com_sv_running=&running;
static int s_cod1AmbientBusy,authority,leaseOK;
static unsigned CL_Cod1AmbientServerId(void){return (unsigned)authority;}
typedef struct {int live;} cod1AmbientSoundLease_t;
static int SCA_Current(const cod1AmbientSoundLease_t*l){return leaseOK&&l->live&&cls.state==CA_ACTIVE;}
static char table[2048],second[2048],leaf[100];
static const char source[]="sound/ambient/sample.mp3";
static unsigned char media[4]={1,2,3,4},header[48];
static int existing,partial,decode,created,removed,renamed,opened,closed,probes,written,loose,fault;
static struct {const char *string;} home={"base"},*fs_homepath=&home;
static const char fs_gamedir[]="main";
static int fs_searchpaths=1;
static int FS_AliasNamespace(const char*s,void*p){return !p&&!loose&&fault!=1&&!(fault==2&&!strcmp(s,"sound"));}
static int FS_GetFileList(const char *p,const char*e,char*out,int n){
    assert(n>=16);memcpy(out,"a.csv\0b.csv",12);
    if(fault==3)return -1;
    return second[0]?2:1;
}
static int FS_IsSoundAliasTable(const char*p){return !strncmp(p,"soundaliases/",13);}
#define FS_FilenameCompare _stricmp
typedef void *unzFile;
typedef struct {FILE *file;int current_file_ok;void*pfile_in_zip_read;
 unsigned long pos_in_central_dir;
 struct {unsigned long uncompressed_size,size_filename,flag,crc;} cur_file_info;} unz_s;
typedef struct {unz_s *handle;int sharedZipInUse;const char *pakFilename;} pack_t;
static unz_s mounted;
static pack_t pak={&mounted,0,"mock"};
static pack_t *FS_AliasOwner(const char*p,unsigned long*pos){
 assert(!strcmp(p,source)||FS_IsSoundAliasTable(p));
 strcpy(leaf,p);*pos=1;return fault==4?NULL:&pak;
}
static const unsigned char *payload(void){return !strcmp(leaf,source)?media:(unsigned char*)(strstr(leaf,"b.csv")?second:table);}
static uint32_t FS_WarmCRC(const unsigned char *,unsigned);
static int unzSetCurrentFileInfoPosition(unz_s*z,unsigned long pos){
 unsigned n=!strcmp(leaf,source)?sizeof(media):(unsigned)strlen((const char*)payload());
 assert(z!=&mounted);z->current_file_ok=fault!=5;z->pos_in_central_dir=pos;
 z->cur_file_info.uncompressed_size=n;z->cur_file_info.size_filename=(unsigned)strlen(leaf);
 z->cur_file_info.crc=FS_WarmCRC(payload(),n)+(fault==6);
 return 0;
}
static int unzGetCurrentFileInfo(unz_s*z,void*a,char*out,unsigned cap,void*b,int c,void*d,int e){
 snprintf(out,cap,"%s",fault==7?"other":leaf);return 0;
}
static int unzOpenCurrentFile(unz_s*z){z->pfile_in_zip_read=z;return fault==8?-1:0;}
static int unzReadCurrentFile(unz_s*z,void*out,unsigned n){
 memcpy(out,payload(),n);
 if(fault==9)return (int)n-1;
 if(fault==10)++authority;
 return (int)n;
}
static int unzCloseCurrentFile(unz_s*z){z->pfile_in_zip_read=NULL;return fault==11?-1:0;}
static int zipCookie,partCookie;
#define ZIP ((FILE*)(void*)&zipCookie)
#define PART ((FILE*)(void*)&partCookie)
static FILE *fakeOpen(const char*p,const char*mode){assert(!strcmp(p,"mock"));if(fault==12)return NULL;++opened;return ZIP;}
static int fakeClose(FILE*f){if(f==ZIP)++closed;else {assert(f==PART);if(fault==24)leaseOK=0;}return f==PART&&fault==23?-1:0;}
static int fakeExclusive(int*fd,const char*tmp,int flags,int share,int mode){
 assert(strstr(tmp,".wav.part")&&(flags&_O_EXCL)&&share==_SH_DENYRW);
 if(partial||fault==13)return -1;
 ++created;partial=1;*fd=19;return 0;
}
static FILE *fakeFd(int fd,const char*m){assert(fd==19);return fault==14?NULL:PART;}
static size_t fakeWrite(const void*p,size_t w,size_t n,FILE*f){
 assert(f==PART&&partial&&n==48);
 if(fault==15)++s_cod1Ambient.revision;
 return fault==16?n-1:n;
}
static int fakeRemove(const char*p){assert(partial);partial=0;++removed;return 0;}
static int fakeRename(const char*p,const char*q){
 assert(partial&&strstr(q,".wav"));if(existing||fault==25)return -1;
 partial=0;existing=1;++renamed;return 0;
}
#define fopen fakeOpen
#define fclose fakeClose
#define _sopen_s fakeExclusive
#define _fdopen fakeFd
#define _close(x) ((void)0)
#define fwrite fakeWrite
#define fflush(x) (fault==17?-1:0)
#define remove fakeRemove
#define rename fakeRename
#define FS_CreatePath(x) (fault==18)
static const char *FS_BuildOSPath(const char*b,const char*g,const char*k){return k;}
static int FS_FileExists(const char*k){return existing;}
static int FS_FOpenFileRead(const char*k,int*f,int unique){
 assert(strstr(k,"cod1cache/mp3_v1_"));
 if(!f){assert(!unique);return existing;}
 ++probes;*f=existing?3:0;return existing?48:-1;
}
static int FS_Read(void*p,int n,int f){assert(f==3&&n==44);memcpy(p,header,44);return n;}
static void FS_FCloseFile(int f){assert(f==3||f==4);}
static int FS_ReadFile(const char*s,void**p){if(p)*p=media;return sizeof(media);}
#define FS_FreeFile(x) ((void)0)
static int FS_FOpenFileWrite(const char*s){++written;return 4;}
static int FS_Write(void*p,int n,int f){return n;}
static unsigned Com_BlockChecksum(const void*d,int n){return 0x1234abcdU;}
static unsigned char *CodMP3_Decode(const unsigned char *p,int n,int *bytes){
 unsigned char *out;
 ++decode;assert(n==4);if(fault==19)return NULL;
 out=malloc(48);memcpy(out,header,48);*bytes=48;
 if(fault==20)out[40]=9;
 if(fault==21)cl.serverId++;
 if(fault==22)strcpy(cl.mapname,"maps/other.bsp");
 return out;
}
#include "fs_cod1_ambient_warm.inc"
'''

TEST=r'''
#define H "name,file,channel,type,loop,loadspec,vol_min,vol_max\n"
#define ROW "ambient_case,ambient/sample.mp3,local,streamed,looping,unit,1,1\n"
static void init(void){
    SCA_WarmCancel();
    assert(opened==closed&&!partial);
    fault=decode=existing=created=removed=renamed=probes=written=loose=0;
    memset(header,0,sizeof(header));memcpy(header,"RIFF",4);header[4]=40;
    memcpy(header+8,"WAVEfmt ",8);header[16]=16;header[20]=1;header[22]=1;
    header[24]=header[28]=1;header[32]=1;header[34]=8;
    memcpy(header+36,"data",4);header[40]=4;
    strcpy(table,H ROW);second[0]=0;
    cl.serverId=10;strcpy(cl.mapname,"maps/unit.bsp");cls.state=CA_LOADING;
    authority=s_cod1Ambient.server_id=12;s_cod1Ambient.revision=7;
    snd.s_soundStarted=1;s_cod1AmbientBusy=clc.demoplaying=0;leaseOK=1;
}
static void deny(void){
    S_Cod1WarmAmbient(1);
    assert(!partial&&!scaWarm.file.stream&&!scaWarm.input&&opened==closed&&!probes&&!written&&!renamed);
}
static int play(void){
    char path[MAX_QPATH];cod1AmbientSoundLease_t lease={1};
    cls.state=CA_ACTIVE;
    return SCA_Path(source,path,&lease);
}
static int currentLoop(void *user){
    int *left=user;
    return --*left>0;
}
static void loopPlayback(void){
    char path[MAX_QPATH];int left=64;
    init();cls.state=CA_ACTIVE;leaseOK=0;
    assert(SCA_DecodedPath(source,path,NULL,currentLoop,&left));
    assert(strstr(path,"cod1cache/")&&decode==1&&written==1&&!scaWarm.input);
    existing=1;
    assert(SCA_DecodedPath(source,path,NULL,currentLoop,&left)&&decode==1&&written==1);
    for(int i=1;i<=5;i++){
        init();left=i;
        assert(!SCA_DecodedPath(source,path,NULL,currentLoop,&left));
        assert(!written&&!scaWarm.input);
    }
}
int main(void){
    int i;
    loopPlayback();
    assert(FS_WarmCRC((const unsigned char*)"123456789",9)==0xcbf43926u);
    for(i=1;i<=22;i++){init();fault=i;deny();}
    init();loose=1;deny();
    init();clc.demoplaying=1;deny();
    init();s_cod1AmbientBusy=1;deny();
    init();s_cod1Ambient.revision=UINT64_MAX;deny();
    init();authority=13;deny();
    init();cls.state=CA_ACTIVE;deny();
    init();pak.sharedZipInUse=1;deny();pak.sharedZipInUse=0;
    init();strcpy(table,H ROW ROW);deny();
    init();strcpy(second,H ROW);deny();
    init();strcpy(second,H "ambient_other,ambient/other.mp3,local,streamed,looping,unit,1,1\n");deny();
    init();strcpy(second,H "ambient_case,ambient/other.wav,local,streamed,looping,other,1,1\n");deny();
    init();strcpy(table,H "ambient_case,ambient/sample.mp3,local,streamed,looping,!unit,1,1\n");deny();
    init();strcpy(table,H "ambient_case,ambient/sample.mp3,local,streamed,looping,,1,1\n");deny();
    init();strcpy(table,H "ambient_case,ambient/sample.mp3,local,streamed,looping,unit,1,2\n");deny();
    init();existing=1;header[0]=0;deny();assert(!decode&&!created&&existing);
    init();partial=1;S_Cod1WarmAmbient(0);assert(partial&&!removed&&!created);partial=0;
    init();S_Cod1WarmAmbient(0);
    assert(partial&&created==1&&decode==1&&!existing&&!probes&&!written);
    S_Cod1WarmAmbient(0);assert(decode==1);
    assert(play()&&existing&&!partial&&probes==1&&renamed==1&&!written&&decode==1);
    init();S_Cod1WarmAmbient(0);existing=1;
    assert(play()&&existing&&!partial&&removed==1&&!renamed&&!written&&decode==1);
    init();S_Cod1WarmAmbient(0);media[3]^=1;
    assert(play()&&decode==2&&written==1&&!renamed&&removed==1);media[3]^=1;
    init();S_Cod1WarmAmbient(0);cl.serverId++;
    assert(play()&&decode==2&&written==1&&!renamed&&removed==1);
    for(i=23;i<=25;i++){
        init();S_Cod1WarmAmbient(0);fault=i;
        assert(play()==(i!=24));assert(!renamed&&!partial&&removed==1);
        assert(written==(i!=24));
    }
    init();S_Cod1WarmAmbient(0);SCA_WarmCancel();SCA_WarmCancel();
    assert(!partial&&removed==1&&!scaWarm.input);
    ++cl.serverId;++s_cod1Ambient.revision;S_Cod1WarmAmbient(0);
    assert(partial&&created==2&&play()&&renamed==1);
    init();assert(!mounted.file&&!mounted.pfile_in_zip_read&&!mounted.current_file_ok);
    puts("PASS isolated campaign warmup, stale owners, failed IO, cache and normal open counts");
    return 0;
}
'''

def piece(s,a,b):
    start=s.index(a)
    return s[start:s.index(b,start)]

def fixture():
    def read(base,name):
        return (base/name).read_text(encoding="utf-8")
    view=read(SRC,"game/bg_cod1_viewprofile.h")
    base=read(SRC,"game/bg_cod1_ambient.h")
    local=read(SRC,"client/snd_local.h")
    music=read(SRC,"client/snd_cod1_music.inc")
    amb=read(LIVE,"client/snd_cod1_ambient.inc")
    return "\n".join((
        PRE,
        piece(view,"static int CW_ViewPath(","/* Internal renderer resource key:"),
        '#include "bg_cod1_music.h"',
        piece(base,"#define COD1_AMBIENT_ALIAS_BYTES","#define COD1_AMBIENT_COMMAND "),
        piece(base,"enum { COD1_AMBIENT_ONCE=","/* Executable import payload"),
        piece(base,"static int Cod1AmbientTable(","static int Cod1AmbientFileCompare("),
        piece(local,"#define WAV_FORMAT_PCM","} wavinfo_t;")+"} wavinfo_t;",
        piece(music,"static unsigned int S_Cod1MusicU32(","static int S_Cod1MusicMedia("),
        FAKE,
        piece(amb,"static int SCA_PCM(","/* Discover the actual PCM extent"),
        TEST
    ))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan",action="store_true")
    flags=["/Od","/Zi","/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory(prefix="c1warm_") as folder:
        work=Path(folder)
        (work/"test.c").write_text(fixture(),encoding="utf-8")
        includes=["/I"+str(base/sub) for base in (LIVE,SRC) for sub in ("client","qcommon","game")]
        subprocess.run(["cl","/nologo","/std:c11","/W3","/MT",*flags,*includes,
                        "test.c","/link","/incremental:no"],cwd=work,check=True)
        subprocess.run([work/"test.exe"],cwd=work,check=True)
