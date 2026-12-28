"""Positive-size WAV metadata probes retain the live VFS read decision.

This fixture never opens a game installation. Every file, including the live
archive mutations, is generated in an isolated temporary directory.
"""
from pathlib import Path
import argparse, struct, subprocess, tempfile, zipfile
import run_opt_sound_archive_cache_test as base

def once(s, old, new):
    if s.count(old)!=1:
        raise AssertionError('missing or ambiguous '+repr(old))
    return s.replace(old,new)

def get(text,name):
    a,b,c,d,e,f=base.instrument.definition(text,name)
    return text[a:f]

PRELUDE=r'''
#include <share.h>
/* FS_READ and FS_PROBE_SOUND are the only modes exercised by this fixture. */
#define FS_FOpenFileAppend(x) (abort(),0)
#define FS_FOpenFileWrite(x) (abort(),0)
'''

COUNTERS=r'''
static int reopens,positions,closed,memberCalls,observedDebug,observedMiss,failReopen;
static void testError(const char *msg) {
    if(strstr(msg,"Couldn't reopen")) exit(85);
    if(strstr(msg,"none free")) exit(86);
    if(strstr(msg,"requires a NULL handle")) exit(87);
    fprintf(stderr,"unexpected VFS error: %s\n",msg); exit(88);
}
#undef Com_Error
#define Com_Error(code,fmt,...) testError(fmt)
#undef Com_Printf
#define Com_Printf(...) (++observedDebug)
#undef Com_DPrintf
#define Com_DPrintf(...) (++observedMiss)
'''

CHECK=r'''
static int passed,avoided,reads,wavDecodes;
static pack_t *lo,*hi;
static cvar_t restrictVar,debugVar;
#define CHECK(v) do{if(!(v)){fprintf(stderr,"WAV probe check failed line %d: %s\n",__LINE__,#v);exit(70);}}while(0)

static struct { int wavProbe; unsigned seed; } ciState;
static int queries,ordinary,closes,clientChecks;
#define trap_Cvar_Register(...) ((void)0)
C1_ACTUAL_IMPORTS
_Static_assert(FS_READ==0 && FS_WRITE==1 && FS_APPEND==2 && FS_APPEND_SYNC==3 && FS_PROBE_SOUND==4,"VFS modes");
_Static_assert(CG_FS_FOPENFILE==10 && CG_FS_FCLOSEFILE==13,"existing CGAME VFS imports");
#define VMA(i) ((void *)args[i])
static int syscall(int id,...) {
    intptr_t args[4]={id};va_list ap;
    va_start(ap,id);
    if(id==CG_FS_FOPENFILE) {
        args[1]=(intptr_t)va_arg(ap,const char *);
        args[2]=(intptr_t)va_arg(ap,fileHandle_t *);
        args[3]=va_arg(ap,int);
        if(args[3]==FS_PROBE_SOUND) { CHECK(!args[2]);queries++; }
        else { CHECK(args[3]==FS_READ && args[2]);ordinary++; }
    } else {
        CHECK(id==CG_FS_FCLOSEFILE);args[1]=va_arg(ap,int);closes++;
    }
    va_end(ap);
    switch(id) {
        C1_ACTUAL_OPEN
        C1_ACTUAL_CLOSE
    }
    abort();
}
#undef VMA
C1_ACTUAL_TRAPS
C1_ACTUAL_RESET
C1_ACTUAL_EXISTS
static void client(const char *name,int expected) {
    const char *versions[]={"1","1.1","1.10","1.1"};
    int i,eligible=strlen(name)>10 && !strncmp(name,"sound/",6) &&
                    !_stricmp(name+strlen(name)-4,".wav");
    for(i=0;i<4;i++){
        int accelerated=i==1 && eligible;
        const char *value=versions[i];
        CG_Cod1ImpactReset();
        C1_ACTUAL_NEGOTIATION
        if(i==3)CG_Cod1ImpactReset();
        queries=ordinary=closes=0;
        CHECK(ciFileExists(name)==(expected>0));
        CHECK(queries==accelerated && ordinary==!accelerated);
        CHECK(closes==(!accelerated && expected>=0));
        clientChecks++;
    }
}

typedef struct {
    int length,reopens,positions,closed,debug,miss,refsLow,refsHigh,fake,nextRand;
    unsigned char handles[sizeof(fsh)];
} outcome_t;

static int legacy_length(const char *name) {
    fileHandle_t f=0;
    int n=FS_FOpenFileByMode(name,&f,FS_READ);
    CHECK((!f&&n==-1)||f);
    if(f)FS_FCloseFile(f);
    return n;
}
static void runOne(const char *name,int probe,outcome_t *o,int *members) {
    memset(o,0,sizeof(*o));srand(731);
    reopens=positions=closed=memberCalls=observedDebug=observedMiss=0;
    lo->referenced=0; if(hi)hi->referenced=0;
    fs_fakeChkSum=0;
    o->length=probe ? FS_FOpenFileByMode(name,NULL,FS_PROBE_SOUND) : legacy_length(name);
    o->reopens=reopens; o->positions=positions; o->closed=closed;
    o->debug=observedDebug; o->miss=observedMiss;
    o->refsLow=lo->referenced; o->refsHigh=hi?hi->referenced:0;
    o->fake=fs_fakeChkSum; o->nextRand=rand();
    *members=memberCalls;
    memcpy(o->handles,fsh,sizeof(fsh));
}
static void compare(const char *name,int expected,int redirect) {
    static outcome_t a,b;static unsigned char before[sizeof(fsh)];
    int ma=0,mb=0;
    memcpy(before,fsh,sizeof(before));
    runOne(name,0,&a,&ma);
    memcpy(fsh,before,sizeof(before));
    runOne(name,1,&b,&mb);
    if(a.length!=expected||memcmp(&a,&b,sizeof(a))||ma-mb!=redirect){
        fprintf(stderr,"%s expected=%d a=%d b=%d members=%d/%d refs=%d/%d,%d/%d opens=%d/%d central=%d/%d\n",
            name,expected,a.length,b.length,ma,mb,a.refsLow,b.refsLow,a.refsHigh,b.refsHigh,a.reopens,b.reopens,a.positions,b.positions);
        exit(71);
    }
    CHECK(a.reopens==a.closed && a.positions==a.reopens);
    client(name,expected);
    passed++;avoided+=ma-mb;
}
static void realRead(const char *name,int length,int first) {
    fileHandle_t f=0;unsigned char byte=0;
    int n=FS_FOpenFileByMode(name,&f,FS_READ);
    CHECK(f&&n==length);++reads;
    if(first>=0) {
        CHECK(FS_Read(&byte,1,f)==1&&byte==first);
    } else {
        CHECK(fsh[f].zipFile);
        CHECK(!((unz_s *)fsh[f].handleFiles.file.z)->pfile_in_zip_read);
        CHECK(FS_Read(&byte,1,f)==UNZ_PARAMERROR);
    }
    FS_FCloseFile(f);
}
static void loose(const char *file,int length,int value) {
    int i;FILE *f=fopen(file,"wb");CHECK(f);
    for(i=0;i<length;i++)CHECK(fputc(value,f)!=EOF);
    CHECK(fclose(f)==0);
}
static void patch32(const char *file,long at,unsigned int value) {
    FILE *f=fopen(file,"r+b");CHECK(f&&sizeof(value)==4);
    CHECK(!fseek(f,at,SEEK_SET)&&fwrite(&value,1,4,f)==4&&fclose(f)==0);
}
static void parsePcm(const char *name) {
    byte bytes[52];fileHandle_t f=0;wavinfo_t info;
    /* S_LoadSound reads with a shared handle. This test invokes the
     * mixer parser only on valid synthetic mono PCM. */
    CHECK(FS_FOpenFileRead(name,&f,qfalse)==sizeof(bytes)&&f);
    CHECK(FS_Read(bytes,sizeof(bytes),f)==sizeof(bytes));
    FS_FCloseFile(f);
    info=GetWavinfo((char *)name,bytes,sizeof(bytes));
    CHECK(info.channels==1 && info.format==1 && info.samples==4 &&
                    info.width==2 && info.rate==22050 && info.dataofs==44);
    wavDecodes++;
}
static void corruptStream(void) {
    fileHandle_t f=0;byte bytes[74];
    CHECK(FS_FOpenFileByMode("sound/corrupt.wav",&f,FS_READ)==sizeof(bytes)&&f);
    CHECK(FS_Read(bytes,sizeof(bytes),f)==Z_DATA_ERROR);
    FS_FCloseFile(f);++reads;
}
static void borrowed(const char *lower,long directoryPos) {
    fileHandle_t f=0;unz_s copy,*z;
    int i;unsigned char bytes[43];
    CHECK(FS_FOpenFileRead("sound/owner.wav",&f,qfalse)==130000&&f);
    CHECK(fsh[f].borrowedZip==lo&&lo->sharedZipInUse);
    CHECK(FS_Read(bytes,11,f)==11);
    z=(unz_s *)lo->handle;
    memcpy(&copy,z,sizeof(copy));CHECK(unztell(z)==11);
    compare("sound/full.wav",563,1);
    /* With a live shared reader the ordinary code repositions an independent
     * FILE on the current directory. The old size copied by unzReOpen cannot win. */
    patch32(lower,directoryPos+24,0); compare("sound/full.wav",0,0);
    patch32(lower,directoryPos+24,43);compare("sound/full.wav",43,1);
    patch32(lower,directoryPos+24,563);
    patch32(lower,directoryPos,0);compare("sound/full.wav",-1,0);
    patch32(lower,directoryPos,0x02014b50u);
    compare("sound/full.wav",563,1);
    CHECK(!memcmp(&copy,z,sizeof(copy))&&lo->sharedZipInUse&&unztell(z)==11);
    CHECK(FS_Read(bytes,sizeof(bytes),f)==sizeof(bytes));
    for(i=0;i<sizeof(bytes);++i)CHECK(bytes[i]=='Z');
    FS_FCloseFile(f);CHECK(!lo->sharedZipInUse);
}
static void exercise(const char *lower,const char *upper,long directoryPos,int mode){
    const char *path="sound/recover.wav",*shadow="loose/sound/recover.wav";
    FILE *lock;fileHandle_t f=0;
    fs_restrict=&restrictVar;fs_debug=&debugVar;
    mount(lower);lo=fs_searchpaths->pack;
    if(mode){
        if(mode==5) {
            (void)FS_FOpenFileByMode(path,&f,FS_PROBE_SOUND);
        } else {
            if(mode<=2)failReopen=1;
            else for(int i=1;i<MAX_FILE_HANDLES;i++)fsh[i].handleFiles.file.o=(FILE *)lo;
            if(mode&1)legacy_length(path);else (void)FS_FOpenFileByMode(path,NULL,FS_PROBE_SOUND);
        }
        exit(89);
    }
    compare("sound/full.wav",563,1);realRead("sound/full.wav",563,'F');
    compare("sound/zero.wav",0,0);compare("sound/tiny.wav",1,1);
    compare("sound/raw.wav",512,1);realRead("sound/raw.wav",512,'S');
    compare("sound/missing.wav",-1,0);
    compare("sound/../recover.wav",-1,0);
    compare("sound/name::bad.wav",-1,0);
    compare("sound/rtcwkey.wav",-1,0);
    compare("sound/badheader.wav",71,1);realRead("sound/badheader.wav",71,-1);
    compare("sound/badmethod.wav",75,0);realRead("sound/badmethod.wav",75,-1);
    compare("sound/baddata.wav",78,1);realRead("sound/baddata.wav",78,'?');
    compare("sound/corrupt.wav",74,1);corruptStream();
    compare("sound/pcm.wav",52,1);parsePcm("sound/pcm.wav");
    compare("sound/shadow.wav",52,1);parsePcm("sound/shadow.wav");
    compare("/sound/RECOVER.WAV",321,1);
    compare("sOUND/recover.wav",321,0);compare("sound\\recover.wav",321,0);
    compare("soundaliases/table.csv",43,0);
    compare("models/item.bin",115,0);
    CHECK(FS_FOpenFileByMode("sound/zero.wav",NULL,FS_READ)==1);
    CHECK(FS_FOpenFileByMode("sound/full.wav",NULL,FS_READ)==1);
    CHECK(FS_FOpenFileByMode("sound/missing.wav",NULL,FS_READ)==0);
    debugVar.integer=1;compare(path,321,0);debugVar.integer=0;
    borrowed(lower,directoryPos);
    compare("sound/over.wav",731,1);
    mount(upper);hi=fs_searchpaths->pack;
    CHECK(lo->checksum!=hi->checksum);
    compare("sound/over.wav",0,0);compare(path,257,1);
    realRead(path,257,'U');compare("sound/badheader.wav",91,1);realRead("sound/badheader.wav",91,-1);
    compare("sound/shadow.wav",52,1);realRead("sound/shadow.wav",52,'R');
    mount(NULL);
    compare("sound/pcm.wav",52,1);parsePcm("sound/pcm.wav");
    loose("loose/sound/pcm.wav",0,'X');compare("sound/pcm.wav",0,0);
    {
        const byte invalid[52]={'R','I','F','F',44,0,0,0,'F','A','I','L'};
        FILE *out=fopen("loose/sound/pcm.wav","wb");
        CHECK(out&&fwrite(invalid,1,sizeof(invalid),out)==sizeof(invalid)&&!fclose(out));
    }
    compare("sound/pcm.wav",52,0);realRead("sound/pcm.wav",52,'R');
    CHECK(!remove("loose/sound/pcm.wav"));
    compare("sound/pcm.wav",52,1);parsePcm("sound/pcm.wav");
    compare(path,257,1);loose(shadow,0,'X');compare(path,0,0);
    loose(shadow,301,'L');compare(path,301,0);realRead(path,301,'L');
    loose(shadow,301,'Y');compare(path,301,0);realRead(path,301,'Y');
    loose(shadow,1,'X');compare(path,1,0);
    lock=_fsopen(shadow,"rb",_SH_DENYRW);CHECK(lock);compare(path,257,1);
    CHECK(!fclose(lock));compare(path,1,0);
    restrictVar.integer=1;compare(path,257,1);restrictVar.integer=0;
    fs_numServerPaks=1;fs_serverPaks[0]=lo->checksum;
    compare(path,321,1);compare("sound/over.wav",731,1);
    fs_serverPaks[0]=hi->checksum;compare(path,257,1);
    fs_serverPaks[0]=-1;compare(path,-1,0);
    fs_numServerPaks=0;compare(path,1,0);
    CHECK(remove(shadow)==0);compare(path,257,1);
    FS_Shutdown(qfalse);hi=NULL;
    mount(lower);lo=fs_searchpaths->pack;
    compare(path,321,1);realRead(path,321,'L');FS_Shutdown(qfalse);
    fprintf(stderr,"wav comparisons=%d skippedMemberOpens=%d changedDirectory=4 rawReads=%d wavDecodes=%d client=%d\n",passed,avoided,reads,wavDecodes,clientChecks);
}
'''

def body(files, shared, impact):
    code=base.source(files,base.read('unzip.c'),base.read('unzip.h'),base.read('fs_pack_list_match56.inc'))
    mode=shared[shared.index('// mode parm for FS_FOpenFile'):shared.index('} fsMode_t;')+len('} fsMode_t;')]
    anchor='static cvar_t stub;'
    extra=PRELUDE+'\n'+mode+'\n'+get(files,'FS_FOpenFileByMode')+'\n'
    code=once(code,anchor,extra+anchor)
    def audio(name):
        for tree in ('tools/source-revisions/campaign/src','src'):
            candidate=base.ROOT/tree/'client'/name
            if candidate.exists():return candidate.read_text('utf8')
        raise ValueError(name)
    h,c=audio('snd_local.h'),audio('snd_mem.c')
    decoder=h[h.index('#define WAV_FORMAT_PCM'):h.index('} wavinfo_t;')+len('} wavinfo_t;')]+'\n'
    decoder+=c[c.index('static byte    *data_p;'):c.index('static wavinfo_t GetWavinfo(')]
    decoder+=get(c,'GetWavinfo')+'\n'
    for a,b in (
        ('#define Z_Malloc(n)',COUNTERS+'\n#define Z_Malloc(n)'),
        ('extern unzFile unzReOpen (const char* path, unzFile file)\n{','extern unzFile unzReOpen (const char* path, unzFile file)\n{\n\tif(failReopen)return NULL;++reopens;'),
        ('fclose(s->file);','++closed;fclose(s->file);'),
        ('s->pos_in_central_dir = pos;', '++positions;s->pos_in_central_dir = pos;'),
        ('if (unzlocal_CheckCurrentFileCoherencyHeader(s,','++memberCalls;if (unzlocal_CheckCurrentFileCoherencyHeader(s,'),
        ('int main(int argc,char **argv){',decoder+CHECK+'\nint main(int argc,char **argv){'),
        ('if(!strcmp(argv[1],"negative"))','if(!strcmp(argv[1],"wav"))exercise(argv[2],argv[3],atol(argv[4]),atoi(argv[5]));\n else if(!strcmp(argv[1],"negative"))'),
    ):
        code=once(code,a,b)
    def line(text,token):
        found=[x.strip() for x in text.splitlines() if token in x]
        assert len(found)==1,token
        return found[0]
    define=line(shared,'#define COD1_IMPACT_WAV_PROTOCOL ')
    assert line((base.ROOT/'src/game/q_shared.h').read_text('utf8'),'#define COD1_IMPACT_WAV_PROTOCOL ')==define
    imports=(base.ROOT/'src/cgame/cg_public.h').read_text('utf8')
    exe=(base.ROOT/'src/client/cl_cgame.c').read_text('utf8')
    traps=(base.ROOT/'src/cgame/cg_syscalls.c').read_text('utf8')
    code=once(code,'C1_ACTUAL_IMPORTS',imports[imports.rindex('typedef enum',0,imports.index('CG_PRINT')):imports.index('} cgameImport_t;')+len('} cgameImport_t;')])
    code=once(code,'C1_ACTUAL_OPEN',exe[exe.index('case CG_FS_FOPENFILE:'):exe.index('case CG_FS_READ:')])
    code=once(code,'C1_ACTUAL_CLOSE',exe[exe.index('case CG_FS_FCLOSEFILE:'):exe.index('case CG_SENDCONSOLECOMMAND:')])
    code=once(code,'C1_ACTUAL_TRAPS',get(traps,'trap_FS_FOpenFile')+'\n'+get(traps,'trap_FS_FCloseFile'))
    code=once(code,'C1_ACTUAL_RESET',define+'\n'+get(impact,'CG_Cod1ImpactReset'))
    code=once(code,'C1_ACTUAL_EXISTS',get(impact,'ciFileExists'))
    return once(code,'C1_ACTUAL_NEGOTIATION',line(impact,'ciState.wavProbe='))

def fixtures(tmp):
    lower,upper=tmp/'lower.pk3',tmp/'upper.pk3'
    (tmp/'loose/sound').mkdir(parents=True,exist_ok=True)
    pcm=struct.pack('<4sI4s4sIHHIIHH4sI',b'RIFF',44,b'WAVE',b'fmt ',16,1,1,22050,44100,2,16,b'data',8)+bytes(8)
    for path in (lower,upper):
        with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
            if path==lower:
                z.writestr('sound/full.wav',b'F'*563)
                z.writestr('sound/zero.wav',b'')
                z.writestr('sound/corrupt.wav',b'L'*74)
                z.writestr('sound/pcm.wav',pcm)
                z.writestr('sound/shadow.wav',pcm)
                z.writestr('sound/tiny.wav',b'A')
                z.writestr('sound/raw.wav',b'S'*512,compress_type=zipfile.ZIP_STORED)
                z.writestr('sound/owner.wav',b'Z'*130000)
                z.writestr('sound/badmethod.wav',b'W'*75,compress_type=zipfile.ZIP_BZIP2)
                z.writestr('sound/baddata.wav',b'?'*78,compress_type=zipfile.ZIP_STORED)
                z.writestr('soundaliases/table.csv',b'G'*43)
                z.writestr('models/item.bin',b'M'*115)
                z.writestr('sound/rtcwkey.wav',b'M'*18)
                z.writestr('sound/over.wav',b'L'*731)
                z.writestr('sound/recover.wav',b'L'*321)
                z.writestr('sound/badheader.wav',b'B'*71)
            else:
                z.writestr('sound/over.wav',b'')
                z.writestr('sound/shadow.wav',pcm.replace(b'WAVE',b'FAIL'))
                z.writestr('sound/recover.wav',b'U'*257)
                z.writestr('sound/badheader.wav',b'Y'*91)
        with zipfile.ZipFile(path) as z:
            if path==lower:
                pos=z.start_dir
                compressed=z.getinfo('sound/corrupt.wav').header_offset+30+len('sound/corrupt.wav')
            offset=z.getinfo('sound/badheader.wav').header_offset
        with path.open('r+b') as out:
            out.seek(offset);out.write(b'FAIL')
            if path==lower:
                out.seek(compressed);out.write(bytes((7,)))  # reserved DEFLATE block type
    return lower,upper,str(pos)

def run(exe):
    names=fixtures(exe.parent)
    for mode,status in enumerate((0,85,85,86,86,87)):
        p=subprocess.run([exe,'wav',*names,str(mode)],cwd=exe.parent,capture_output=True,timeout=12)
        msg=(p.stdout+p.stderr).decode('utf8','replace')
        if p.returncode!=status or (not mode and 'wav comparisons=' not in msg):
            raise AssertionError((mode,status,p.returncode,msg[:1400]))
        if not mode:print(msg.strip(),flush=True)
    print('paired fatal reopen and limit errors=4 invalid handle contract=1',flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--asan',action='store_true')
    a=parser.parse_args()
    shared=(base.ROOT/'tools/source-revisions/campaign/src/game/q_shared.h').read_text('utf8')
    impact=(base.ROOT/'tools/source-revisions/campaign/src/cgame/cg_cod1_impacts.h').read_text('utf8')
    with tempfile.TemporaryDirectory(prefix='campaign_wav_') as root:
        run(base.compile_source(Path(root),body(base.read('files.c'),shared,impact),a.asan))

if __name__=='__main__':main()
