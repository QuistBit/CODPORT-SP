"""Differential MSVC x86 test on the local, unmodified game installation.

Pass --main <game>/Main. Nothing from the installation is copied or emitted.
The VFS, ZIP reader, GAME traps and resolver are taken from the tree.
"""
from pathlib import Path
import argparse
import os
import re
import subprocess
import sys
import tempfile
import zipfile

sys.dont_write_bytecode = True
import run_opt_sound_archive_cache_test as tr

ROOT = tr.ROOT
CAMPAIGN = ROOT / 'tools/source-revisions/campaign/src/game'

TEST = r'''
#include <direct.h>
#include "bg_cod1_script_sound.h"
static int drop, direct, listCalls, reads, probeCalls, acceptedCsv, acceptedWave, decline;
static int cod1AliasCatalogActive;
static int dispatch(int command, const void *buf, int n) {
    int ok;
    if(command==G_COD1_ALIAS_TABLES){
        ok=FS_Cod1AliasTables((cod1AliasCatalog_t *)buf,n);acceptedCsv+=!!ok;return ok;
    }
    assert(command==G_COD1_ALIAS_WAVES);
    ok=FS_Cod1AliasWaves((const cod1AliasWaves_t *)buf,n);acceptedWave+=!!ok;return ok;
}
#define syscall dispatch
/* GAME_TRAPS */
#undef syscall
#include "gsc_host/g_cod1_sound_catalog.inc"
static void enable(void){
    assert(G_Cod1AcceptAliasCatalog(G_COD1_ALIAS_TABLES,sizeof(cod1AliasCatalog_t),
        sizeof(cod1AliasWaves_t))==COD1_SOUND_CATALOG_API);
    assert(G_Cod1AliasCatalogActive());
}
static Cod1SSAbsentCache56 ac[2];
static int current(void *u){
    if(drop&&++decline==drop){GscSoundCatalogReset();return 0;}
    return 1;
}
static int old_list(void *u,char *out,size_t cap){
    ++listCalls;return FS_GetFileList("soundaliases",".csv",out,(int)cap);
}
static int old_read(void *u,const char *path,char **d,size_t *sz){
    fileHandle_t f=0;int len,n;
    ++reads;
    len=FS_FOpenFileRead(path,&f,qtrue);
    if(!f||len<=0){if(f)FS_FCloseFile(f);return 0;}
    fsh[f].fileSize=len;
    *d=malloc(len);assert(*d);
    n=FS_Read(*d,len,f);FS_FCloseFile(f);
    if(n!=len){free(*d);*d=NULL;return 0;}
    *sz=len;return 1;
}
static void old_release(void *u,char *d){free(d);}
static int old_exists(void *u,const char *path){
    fileHandle_t f=0;int len;
    ++probeCalls;len=FS_FOpenFileRead(path,&f,qtrue);if(f)FS_FCloseFile(f);
    return len>0;
}
static Cod1SSFiles provider={NULL,current,old_list,old_read,old_release,old_exists};
static int calls,ready,held,absent;
static void check(const char *alias, int prof, int loop){
    int x,y,prior;
    Cod1SSPlan a,b;
    Cod1SSDiagnostic d1={0},d2={0};
    memset(&a,0x33,sizeof(a));b=a;
    x=Cod1ScriptSoundResolveModeCached56(&provider,alias,"pathfinder",&a,&d1,prof,loop,&ac[0]);
    prior=reads;
    y=GscCatalogResolve(&provider,alias,"pathfinder",&b,&d2,prof,loop,&ac[1]);
    if(x!=y||d1.reason!=d2.reason||d1.line!=d2.line||memcmp(&a,&b,sizeof(a))){
        fprintf(stderr,"mismatch %d -> %d %u %u %u %u\n",x,y,d1.reason,d1.line,d2.reason,d2.line);
        abort();
    }
    ++calls;
    if(x==1)++ready;else if(x==0)++absent;else ++held;
    direct+=reads-prior;
}
static void all(void){
    int n=0;
    char alias[128];
    while(scanf("%127s",alias)==1){
        check(alias,4,0);if(n%3==0)check(alias,3,0);
        if(n%4==0)check(alias,0,1);
        if(n%5==0)check(alias,0,2);
        ++n;
    }
    assert(n>0&&acceptedCsv==calls&&direct==0&&acceptedWave>0);
    printf("pairs=%d ready=%d held=%d none=%d packed=%d WAV_found=%d prior_reads=%d direct_reads=%d prior_probes+fallback=%d\n",
        calls,ready,held,absent,acceptedCsv,acceptedWave,reads,direct,probeCalls);fflush(stdout);
    check("not_an_original_alias",4,0);
    assert(!_mkdir("loose"));assert(!_mkdir("loose/soundaliases"));
    check("not_an_original_alias",4,0);
    assert(direct>0);
    assert(!_rmdir("loose/soundaliases"));
    assert(!_rmdir("loose"));
    check("not_an_original_alias",4,0);
    n=direct;
    assert(G_Cod1AcceptAliasCatalog(G_COD1_ALIAS_TABLES,0,sizeof(cod1AliasWaves_t))==-1);
    check("not_an_original_alias",4,0);assert(direct>n);
    enable();
    drop=2;
    {
        Cod1SSPlan a;
        Cod1SSDiagnostic diag={0};
        int r=GscCatalogResolve(&provider,"not_an_original_alias","pathfinder",&a,&diag,4,0,&ac[1]);
        assert(r==-1&&diag.reason==COD1_SS_REASON_STALE&&!gscCatalogBank);
    }
    drop=0;
}
static void synthetic_loose(const char *where,const char *prefix,unsigned char fill){
    char path[128];FILE *f;unsigned i;
    assert(!strcmp(where,"sound")||!strcmp(where,"soundaliases"));
    assert(!strcmp(prefix,"f.csv")||!strcmp(prefix,"loose.wav"));
    snprintf(path,sizeof(path),"loose/%s/%s",where,prefix);
    f=fopen(path,"wb");assert(f);
    for(i=0;i<4096;i++)assert(fputc(fill,f)!=EOF);
    assert(!fclose(f));
}
static void check_loose(cod1AliasCatalog_t *out){
    unsigned i;char *data=NULL;size_t n=0;cod1AliasWaves_t w={0};
    unsigned serial=out->generation;
    assert(!_mkdir("loose"));assert(!_mkdir("loose/soundaliases"));
    assert(!_mkdir("loose/sound"));w.count=1;strcpy(w.path[0],"sound/loose.wav");
    for(i=0;i<2;++i){
        static GscCatalogBank b;GscCatalogRead r={&provider,&b};
        char list[32768]={0};
        unsigned char fill=(unsigned char)('C'+i);
        synthetic_loose("soundaliases","f.csv",fill);
        synthetic_loose("sound","loose.wav",fill);
        assert(!FS_Cod1AliasTables(out,sizeof(*out))&&!out->generation);
        assert(GscCatalogList(&r,list,sizeof(list))==1&&!r.active);
        assert(GscCatalogTable(&r,"soundaliases/f.csv",&data,&n));
        assert(n==4096&&data[0]==fill&&data[n-1]==fill);
        GscCatalogRelease(&r,data);
        assert(!FS_Cod1AliasWaves(&w,sizeof(w))&&GscCatalogExists(&r,w.path[0]));
    }
    assert(!remove("loose/soundaliases/f.csv"));
    assert(!remove("loose/sound/loose.wav"));
    assert(!_rmdir("loose/soundaliases"));assert(!_rmdir("loose/sound"));assert(!_rmdir("loose"));
    assert(FS_Cod1AliasTables(out,sizeof(*out))&&out->generation>serial&&out->decoded[0]=='A');
    assert(!old_exists(NULL,w.path[0])&&!FS_Cod1AliasWaves(&w,sizeof(w)));
}
static void flip_member(void) {
    FILE *f=fopen("synthetic.zip","r+b");
    int v;
    assert(f&&!fseek(f,30+strlen("soundaliases/f.csv")+2,SEEK_SET));
    v=fgetc(f);assert(v!=EOF&&!fseek(f,-1,SEEK_CUR));
    assert(fputc(v^1,f)!=EOF&&!fclose(f));
}
static void test_call_waves(cod1AliasCatalog_t *out) {
    cod1AliasWaves_t w={0};
    unsigned long pos;
    unsigned stamp=101;
    fileHandle_t f=0;
    int n=sizeof(*out);
    char c;
    FILE *target;
    int size;
    w.count=1;strcpy(w.path[0],"sound/probe.wav");
    assert(FS_Cod1AliasTablesForCall(out,n,stamp));
    assert(FS_Cod1AliasWavesForCall(&w,sizeof(w),stamp)&&!fsAliasProof->waveHits);
    assert(FS_Cod1AliasWavesForCall(&w,sizeof(w),stamp)&&fsAliasProof->waveHits==1);
    /* A separate consumer gets no view even for exactly the same WAV. */
    assert(FS_Cod1AliasWaves(&w,sizeof(w))&&!fsAliasProof->invocation);
    assert(FS_Cod1AliasTablesForCall(out,n,stamp)&&!fsAliasProof->reused);
    assert(FS_Cod1AliasWavesForCall(&w,sizeof(w),stamp)&&!fsAliasProof->waveHits);
    assert(FS_Cod1AliasWavesForCall(&w,sizeof(w),stamp)&&fsAliasProof->waveHits==1);
    strcpy(w.path[1],"sound/absent.wav");w.count=2;
    assert(!FS_Cod1AliasWavesForCall(&w,sizeof(w),stamp)&&!fsAliasProof->invocation);
    w.count=1;
    assert(FS_Cod1AliasTablesForCall(out,n,stamp)&&!fsAliasProof->reused);
    assert(FS_Cod1AliasWavesForCall(&w,sizeof(w),stamp)&&!fsAliasProof->waveHits);
    assert(!_mkdir("loose")&&!_mkdir("loose/sound"));
    assert(!FS_Cod1AliasWavesForCall(&w,sizeof(w),stamp)&&!fsAliasProof->invocation);
    assert(!_rmdir("loose/sound")&&!_rmdir("loose"));
    assert(FS_Cod1AliasTablesForCall(out,n,stamp)&&!fsAliasProof->reused);
    assert(FS_Cod1AliasWavesForCall(&w,sizeof(w),stamp)&&!fsAliasProof->waveHits);
    /* A private PCM cursor may coexist and must not be repositioned. */
    assert(FS_FOpenFileRead(w.path[0],&f,qtrue)>0&&f&&!fsh[f].borrowedZip);
    assert(FS_Read(&c,1,f)==1&&c=='X');
    assert(FS_Cod1AliasWavesForCall(&w,sizeof(w),stamp)&&fsAliasProof->waveHits==1);
    assert(FS_Read(&c,1,f)==1&&c=='Y');FS_FCloseFile(f);
    assert(FS_FOpenFileRead(w.path[0],&f,qfalse)>0&&f&&fsh[f].borrowedZip);
    assert(!FS_Cod1AliasWavesForCall(&w,sizeof(w),stamp)&&!fsAliasProof->invocation);
    assert(FS_Read(&c,1,f)==1&&c=='X');FS_FCloseFile(f);
    assert(FS_Cod1AliasTablesForCall(out,n,stamp)&&!fsAliasProof->reused);
    assert(FS_Cod1AliasWavesForCall(&w,sizeof(w),stamp)&&!fsAliasProof->waveHits);
    /* The existence probe reads the signed size from this member's central
     * record. Change that byte alone, leave CSV data and ZIP length intact. */
    assert(FS_AliasOwner(w.path[0],&pos));
    target=fopen("synthetic.zip","r+b");
    assert(target&&!fseek(target,(long)pos+24,SEEK_SET));
    size=fgetc(target);
    assert(size==4&&!fseek(target,-1,SEEK_CUR)&&fputc(0,target)!=EOF&&!fclose(target));
    assert(FS_Cod1AliasTablesForCall(out,n,++stamp)&&!fsAliasProof->reused);
    assert(!FS_Cod1AliasWavesForCall(&w,sizeof(w),stamp)&&!fsAliasProof->invocation);
    target=fopen("synthetic.zip","r+b");
    assert(target&&!fseek(target,(long)pos+24,SEEK_SET)&&fputc(size,target)!=EOF&&!fclose(target));
    assert(FS_Cod1AliasTablesForCall(out,n,stamp)&&!fsAliasProof->reused);
    assert(FS_Cod1AliasWavesForCall(&w,sizeof(w),stamp)&&!fsAliasProof->waveHits);
    puts("positive WAV view, direct consumer, alias miss, override, borrower and changed size checked");
}
static void test_call(cod1AliasCatalog_t *out) {
    unsigned gen;
    int n=sizeof(*out);
    fileHandle_t f=0;
    char c;
    uint64_t one=7, next=one+((uint64_t)1<<32);
    assert(FS_Cod1AliasTablesForCall(out,n,one)&&!fsAliasProof->reused);
    gen=out->generation;
    assert(FS_Cod1AliasTablesForCall(out,n,one)&&fsAliasProof->reused==fsAliasProof->used);
    assert(out->generation==gen&&out->decoded[0]=='A');
    /* A distinct native call, or any unscoped query, requires fresh bytes. */
    assert(FS_Cod1AliasTablesForCall(out,n,next)&&!fsAliasProof->reused);
    assert(FS_Cod1AliasTablesForCall(out,n,next)&&fsAliasProof->reused);
    assert(FS_Cod1AliasTables(out,n)&&!fsAliasProof->reused);
    assert(FS_Cod1AliasTables(out,n)&&!fsAliasProof->reused);
    assert(FS_Cod1AliasTablesForCall(out,n,next)&&!fsAliasProof->reused);
    assert(!FS_Cod1AliasTablesForCall(out,n-1,next));
    assert(FS_Cod1AliasTablesForCall(out,n,next)&&!fsAliasProof->reused);
    /* A loose override invalidates the view immediately, even mid-call. */
    assert(!_mkdir("loose")&&!_mkdir("loose/soundaliases"));
    assert(!FS_Cod1AliasTablesForCall(out,n,next)&&!out->generation&&!fsAliasProof);
    assert(!_rmdir("loose/soundaliases")&&!_rmdir("loose"));
    assert(FS_Cod1AliasTablesForCall(out,n,next)&&out->generation>gen&&!fsAliasProof->reused);
    {
        searchpath_t added={0};
        directory_t dir={0};
        strcpy(dir.path,".");strcpy(dir.gamedir,"extra");
        added.next=fs_searchpaths;added.dir=&dir;fs_searchpaths=&added;
        assert(!FS_Cod1AliasTablesForCall(out,n,next)&&!out->generation&&!fsAliasProof);
        fs_searchpaths=added.next;
        assert(FS_Cod1AliasTablesForCall(out,n,next)&&!fsAliasProof->reused);
    }
    out->csv[0].offset++;
    assert(!FS_Cod1AliasTablesForCall(out,n,next)&&!out->generation);
    assert(FS_Cod1AliasTablesForCall(out,n,next)&&!fsAliasProof->reused);
    assert(FS_FOpenFileRead(out->csv[0].path,&f,qfalse)>0&&f&&fsh[f].borrowedZip);
    assert(FS_Read(&c,1,f)==1&&c=='A');
    assert(!FS_Cod1AliasTablesForCall(out,n,next)&&!out->generation);
    assert(FS_Read(&c,1,f)==1&&c=='A');FS_FCloseFile(f);
    /* A single command observes its published image. An external edit
     * without a size or directory change is detected on the next entry. */
    assert(FS_Cod1AliasTablesForCall(out,n,++next)&&!fsAliasProof->reused);
    flip_member();
    assert(FS_Cod1AliasTablesForCall(out,n,next)&&fsAliasProof->reused&&out->decoded[0]=='A');
    assert(!FS_Cod1AliasTablesForCall(out,n,++next)&&!out->generation&&!fsAliasProof);
    flip_member();
    assert(FS_Cod1AliasTablesForCall(out,n,next)&&!fsAliasProof->reused);
    /* An explicit VFS mutation barrier forces a fresh read mid-command. */
    flip_member();FS_Cod1AliasInvalidateView();
    assert(!FS_Cod1AliasTablesForCall(out,n,next)&&!out->generation&&!fsAliasProof);
    flip_member();
    assert(FS_Cod1AliasTablesForCall(out,n,next)&&!fsAliasProof->reused);
    flip_member();
    assert(!FS_Cod1AliasTables(out,n)&&!out->generation&&!fsAliasProof);
    flip_member();
    assert(FS_Cod1AliasTables(out,n)&&out->decoded[0]=='A'&&!fsAliasProof->reused);
    /* Restart while a view is live, then deliberately offer the old
     * invocation and output buffer again. The mount owns a fresh proof. */
    assert(FS_Cod1AliasTablesForCall(out,n,next)&&!fsAliasProof->reused);
    assert(FS_Cod1AliasTablesForCall(out,n,next)&&fsAliasProof->reused);
    gen=out->generation;
    FS_Shutdown(qfalse);assert(!fsAliasProof);
    mount("synthetic.zip");mount(NULL);
    assert(FS_Cod1AliasTablesForCall(out,n,next)&&out->generation>gen&&!fsAliasProof->reused);
    puts("native call image, separate calls, VFS add/restart, loose override, borrower and byte edits checked");
}
static void test_change(void){
    cod1AliasCatalog_t *out=calloc(1,sizeof(*out));
    unsigned gen;
    FILE *f,*other;
    assert(out);
    mount("synthetic.zip");mount(NULL);
    assert(FS_Cod1AliasTables(out,sizeof(*out))&&out->count==1);
    assert(out->decoded[0]=='A');check_loose(out);test_call_waves(out);test_call(out);gen=out->generation;
    assert(FS_Cod1AliasTables(out,sizeof(*out))&&out->generation==gen);
    {
        unsigned char bytes[32768];size_t n;
        other=fopen("replacement.zip","rb");assert(other);
        n=fread(bytes,1,sizeof(bytes),other);assert(n>70&&n<sizeof(bytes));fclose(other);
        f=fopen("synthetic.zip","r+b");assert(f);
        assert(!fseek(f,0,SEEK_END)&&ftell(f)==(long)n);
        assert(!fseek(f,0,SEEK_SET));assert(fwrite(bytes,1,n,f)==n);assert(!fclose(f));
    }
    assert(!FS_Cod1AliasTables(out,sizeof(*out))&&!out->generation);
    FS_Shutdown(qfalse);mount("synthetic.zip");mount(NULL);
    assert(FS_Cod1AliasTables(out,sizeof(*out))&&out->generation!=gen);
    assert(out->decoded[0]=='B');gen=out->generation;
    f=fopen("synthetic.zip","r+b");assert(f);
    assert(!fseek(f,30+strlen("soundaliases/f.csv")+2,SEEK_SET));
    {int v=fgetc(f);assert(v!=EOF);assert(!fseek(f,-1,SEEK_CUR));fputc(v^1,f);}
    assert(!fclose(f));
    assert(!FS_Cod1AliasTables(out,sizeof(*out))&&!out->generation);
    FS_Shutdown(qfalse);free(out);
    puts("changed bytes detected in payload alone and in equal-size replacement");
}
static cod1AliasCatalog_t tables;
static cod1AliasWaves_t waves;
static void check_table(void) {
    char names[32768]={0};
    unsigned i,at=0;
    int count=FS_GetFileList("soundaliases",".csv",names,sizeof(names));
    assert(count==tables.count);
    for(i=0;i<tables.count;++i){
        fileHandle_t f=0;char *dec;
        const cod1AliasTable_t *t=&tables.csv[i];
        int n;
        assert(!strcmp(names+at,t->path+13));
        at+=(unsigned)strlen(names+at)+1;
        n=FS_FOpenFileRead(t->path,&f,qtrue);
        assert(f&&n==t->size);
        fsh[f].fileSize=n;dec=malloc(n);assert(dec);
        assert(FS_Read(dec,n,f)==n);
        assert(t->offset+t->size<=tables.used);
        assert(!memcmp(dec,tables.decoded+t->offset,n));
        FS_FCloseFile(f);free(dec);
    }
}
static void test_borrow_and_waves(void) {
    searchpath_t *s;
    int i;
    unsigned before;
    char c;
    fileHandle_t f=0;
    assert(FS_Cod1AliasTables(&tables,sizeof(tables)));
    check_table();
    assert(!FS_Cod1AliasTables(&tables,sizeof(tables)-1));
    before=tables.generation;
    assert(before&&FS_Cod1AliasTables(&tables,sizeof(tables))&&tables.generation==before);
    for(s=fs_searchpaths;s;s=s->next)if(s->pack) {
        for(i=0;i<s->pack->numfiles&&waves.count<64;i++){
            const char *path=s->pack->buildBuffer[i].name;
            int n=(int)strlen(path);
            if(n>11&&n<256&&!strncmp(path,"sound/",6)&&!Q_stricmp(path+n-4,".wav"))
                strcpy(waves.path[waves.count++],path);
        }
    }
    assert(waves.count==64&&FS_Cod1AliasWaves(&waves,sizeof(waves)));
    strcpy(waves.path[10],"sound/no_such_sound_xyz.wav");assert(!FS_Cod1AliasWaves(&waves,sizeof(waves)));
    assert(!FS_Cod1AliasWaves(&waves,-1));
    waves.count=65;assert(!FS_Cod1AliasWaves(&waves,sizeof(waves)));
    waves.count=1;memset(waves.path[0],'x',256);assert(!FS_Cod1AliasWaves(&waves,sizeof(waves)));
    assert(FS_FOpenFileRead(tables.csv[0].path,&f,qfalse)>0&&f);
    assert(fsh[f].borrowedZip);
    assert(FS_Read(&c,1,f)==1&&c==tables.decoded[0]);
    assert(!FS_Cod1AliasTables(&tables,sizeof(tables))&&!tables.generation);
    assert(FS_Read(&c,1,f)==1&&c==tables.decoded[1]);
    FS_FCloseFile(f);
    assert(FS_Cod1AliasTables(&tables,sizeof(tables))&&tables.generation>before);
    stub.integer=1;
    assert(!FS_Cod1AliasTables(&tables,sizeof(tables))&&!tables.generation);
    stub.integer=0;
    assert(FS_Cod1AliasTables(&tables,sizeof(tables)));
}
int main(int argc,char **argv){
    int i;
    stub.string="";
    fs_debug=fs_homepath=fs_basepath=fs_basegame=fs_cdpath=fs_copyfiles=fs_gamedirvar=fs_restrict=&stub;
    for(i=1;i<argc;++i)mount(argv[i]);
    mount(NULL);
    assert(sizeof(void*)==4);
    assert(!G_Cod1AliasCatalogActive());
    assert(G_Cod1AcceptAliasCatalog(0,sizeof(cod1AliasCatalog_t),sizeof(cod1AliasWaves_t))==-1);
    assert(G_Cod1AcceptAliasCatalog(G_COD1_ALIAS_TABLES,sizeof(cod1AliasCatalog_t),-1)==-1);
    enable();
    all();
    Cod1SS_AbsentReset56(&ac[0]);Cod1SS_AbsentReset56(&ac[1]);
    GscSoundCatalogReset();
    test_borrow_and_waves();
    FS_Shutdown(qfalse);
    assert(!fsAliasProof);
    test_change();
    return 0;
}
'''


def source():
    fs = tr.read('files.c')
    code = tr.source(fs, tr.read('unzip.c'), tr.read('unzip.h'), tr.read('fs_pack_list_match56.inc'))
    code = code.split(tr.MAIN)[0] + tr.MAIN.split('static int readfile')[0]
    code = code.replace('void FS_Shutdown(', 'static void FS_FreeAliasCatalog(void);\nvoid FS_Shutdown(')
    code = code.replace('#define MAX_OSPATH 1024', '#define MAX_OSPATH 256')
    code = '#include "cod1_sound_catalog.h"\n' + code + '\n#include "fs_cod1_sound_catalog.inc"\n'
    traps = (CAMPAIGN / 'g_syscalls.c').read_text('utf8')
    begin = traps.index('int G_Cod1AcceptAliasCatalog(')
    end = traps.index('int G_Cod1AcceptRegistrationReads(', begin)
    return code + TEST.replace('/* GAME_TRAPS */', traps[begin:end])


def sample(main):
    aliases = []
    for path in (main / 'pak1.pk3', main / 'pak9.pk3'):
        with zipfile.ZipFile(path, 'r') as z:
            for row in z.infolist():
                key = row.filename.lower()
                if not key.startswith('soundaliases/') or not key.endswith('.csv'):
                    continue
                lines = z.read(row).decode('latin1').splitlines()
                names = [s.split(',', 1)[0].strip() for s in lines if ',' in s]
                unique = list(dict.fromkeys(x for x in names if re.fullmatch('[a-zA-Z0-9_]{2,100}', x)))
                aliases.extend(unique[1::max(1, len(unique) // 14)][:14])
    assert aliases
    return ('\n'.join(aliases + ['not_an_original_alias']) + '\n').encode('ascii')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--main', type=Path, required=True)
    parser.add_argument('--asan', action='store_true')
    args = parser.parse_args()
    base = args.main.resolve()
    paks = sorted(base.glob('*.pk3'))
    payload = sample(base)
    with tempfile.TemporaryDirectory(prefix='campaign_sound_') as tmp:
        d = Path(tmp)
        f = d / 'test.c'
        f.write_text(source(), encoding='utf8')
        for name, ch in [('synthetic.zip', b'A'), ('replacement.zip', b'B')]:
            with zipfile.ZipFile(d / name, 'w', compression=zipfile.ZIP_DEFLATED) as z:
                z.writestr('soundaliases/f.csv', ch * 4096)
                z.writestr('sound/probe.wav', b'XYZW')
        cmd = ['cl.exe', '/nologo', '/TC', '/O2', '/MT', '/W2', '/std:c11',
               '/D_CRT_SECURE_NO_WARNINGS', '/Fe:test.exe', '/I' + str(ROOT / 'src/qcommon'),
               '/I' + str(CAMPAIGN), '/I' + str(ROOT / 'src/game'), 'test.c', '/link', '/INCREMENTAL:NO']
        if args.asan:
            cmd.insert(1, '/fsanitize=address')
        env = dict(os.environ, TEMP=tmp, TMP=tmp)
        subprocess.run(cmd, check=True, cwd=d, env=env)
        subprocess.run([d / 'test.exe', *paks], check=True, cwd=d, env=env, input=payload, timeout=90)


if __name__ == '__main__':
    main()
