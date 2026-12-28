"""Verify the ENGINE sound table path against real VFS reads. No assets are copied."""
from pathlib import Path
import argparse,sys,hashlib,zipfile,tempfile,subprocess,json,struct,re
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/actor_benchmark'))
import instrument
def read(n):return (ROOT/'src/qcommon'/n).read_text('utf8')
BASE=r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdarg.h>
#include <assert.h>
#include <ctype.h>
#include <limits.h>
#include <io.h>
#include <fcntl.h>
#include <time.h>
#include <sys/stat.h>
#define QDECL __cdecl
#define LittleShort(x) ((short)(x))
#define MAX_STRING_TOKENS 1024
#define MAX_FILE_HANDLES 64
#define MAX_ZPATH 256
#define MAX_OSPATH 1024
#define MAX_FOUND_FILES 4096
#define PATH_SEP '\\'
#define PROTOCOL_VERSION 60
#define FS_GENERAL_REF 1
#define FS_QAGAME_REF 2
#define FS_CGAME_REF 4
#define FS_UI_REF 8
#define ERR_FATAL 0
#define qtrue 1
#define qfalse 0
#define Sys_Error(...) abort()
#define Com_Error(...) abort()
#define Com_DPrintf(...) ((void)0)
#define Com_Printf(...) ((void)0)
#define Com_sprintf snprintf
#define Com_Memcpy memcpy
#define Com_Memset memset
#define CopyString _strdup
#define Sys_EndStreamedFile(f) abort()
#define FS_LogIoResult(x) ((void)0)
#define FS_CopyFile(...) abort()
#define FS_GetModList(...) 0
#define Cmd_RemoveCommand(x) ((void)0)
#define Q_stricmp _stricmp
#define Q_stricmpn _strnicmp
#define Q_strlwr _strlwr
#define Q_islower islower
#define Q_strncpyz(d,s,n) snprintf(d,n,"%s",s)
#define Z_Malloc(n) calloc(1,n)
#define Z_Free free
#define LittleLong(x) ((int)(x))
#define random() rand()
/* No server policy is configured in this isolated VFS test. */
#define Com_BlockChecksum(ptr,size) (size)
#define Com_BlockChecksumKey(ptr,size,key) ((size)^(key))
typedef unsigned char byte;
typedef int fileHandle_t,qboolean;
typedef struct {int integer;char *string;} cvar_t;
static int com_fullyInitialized=1;
static int failRead, failSave, decodes, packedNames, listedFiles;
static int Com_FilterPath(const char *filter,const char*path,int sensitive){return strstr(path,filter)!=NULL;}
static char *FS_BuildOSPath(const char *base,const char *game,const char *path){
 static char target[1200];snprintf(target,sizeof(target),"%s/%s/%s",base,game,path);return target;
}
static char **Sys_ListFiles(const char *dir,const char *extension,const char *filter,int *count,qboolean subdirs) {
 struct _finddata_t item; char pattern[1280]; intptr_t h;
 char **list=calloc(64,sizeof(char*));
 snprintf(pattern,sizeof(pattern),"%s/*%s",dir,extension);
 *count=0;
 h=_findfirst(pattern,&item);
 if(h!=-1) {
   do{assert(*count<63);list[(*count)++]=_strdup(item.name);}while(_findnext(h,&item)==0);
   _findclose(h);
 }
 return list;
}
static void Sys_FreeFileList(char **list){int i;for(i=0;list[i];++i)free(list[i]);free(list);}
'''
def source(files,unzip,header,match):
    def fn(name):
        start,at,params,close,brace,end=instrument.definition(files,name)
        return files[start:end]
    code=BASE+header+'\n'
    unzip=unzip.replace('#include "../client/client.h"','').replace('#include "unzip.h"','')
    target='err=inflate(&pfile_in_zip_read_info->stream,flush);'
    assert unzip.count(target)==1
    unzip=unzip.replace('if (fread(pfile_in_zip_read_info->read_buffer,uReadThis,1,', 'if (failRead || fread(pfile_in_zip_read_info->read_buffer,uReadThis,1,')
    unzip=unzip.replace('data = (unsigned char *)malloc( packed + len );','data = failSave ? NULL : (unsigned char *)malloc( packed + len );')
    code+=unzip.replace(target,'++decodes;'+target)+'\n'
    filesRegion=files[files.index('#define MAX_SEARCH_PATHS'):files.index('#define MAX_SEARCH_PATHS')+files[files.index('#define MAX_SEARCH_PATHS'):].index('static int fs_numServerReferencedPaks;')]
    code+=filesRegion+'\n'+match+'\n'
    for name in ('FS_PakIsPure FS_HashFileNameRaw FS_HashFileName FS_HandleForFile FS_FileForHandle FS_filelength FS_FCloseFile FS_FilenameCompare FS_ShiftedStrStr FS_IsSoundAliasTable FS_FOpenFileReadInternal FS_FOpenFileRead FS_Read FS_LoadZipFile FS_ReturnPath FS_AddFileToList FS_ListFilteredFiles FS_ListFiles FS_FreeFileList FS_GetFileList FS_Shutdown').split():
        if name in ('FS_IsSoundAliasTable','FS_FOpenFileReadInternal') and name not in files:continue
        part=fn(name)
        if name=='FS_ListFilteredFiles':
            part=part.replace('name = buildBuffer[i].name;','++packedNames;name = buildBuffer[i].name;')
        code+='\n'+part+'\n'
    return code+MAIN
MAIN=r'''
static cvar_t stub;
static char names[32768];
static void mount(const char *file) {
 searchpath_t *p=calloc(1,sizeof(*p));
 if(!file){
   p->dir=calloc(1,sizeof(directory_t));strcpy(p->dir->path,".");strcpy(p->dir->gamedir,"loose");
 } else {
   const char *base=strrchr(file,'\\');
   p->pack=FS_LoadZipFile((char*)file,base?base+1:file);
   assert(p->pack);
 }
 p->next=fs_searchpaths;fs_searchpaths=p;
}
static int readfile(const char *name,int wanted,int mode,char *out) {
 fileHandle_t f=0; int size=FS_FOpenFileRead(name,&f,mode==2?qfalse:qtrue),n;
 assert(f&&size>0&&size==wanted);
 fsh[f].fileSize=size;
 if(mode==1){n=FS_Read(out,3,f);assert(n==3);n+=FS_Read(out+3,size-3,f);}
 else n=FS_Read(out,mode==3?size+1:size,f);
 assert(n==size);
 if(fsh[f].zipFile){
  unzFile zip=fsh[f].handleFiles.file.z;
  assert(unztell(zip)==size && unzeof(zip));
  assert(FS_Read(out,1,f)==0);
 }
 FS_FCloseFile(f);
 return n;
}
static int dump(int emit) {
 int i,count=FS_GetFileList("soundaliases",".csv",names,sizeof(names));
 const char*cur=names;
 assert(count>0);
 listedFiles+=count;
 for(i=0;i<count;i++){
    char path[512],*data; int size; fileHandle_t f=0;
    snprintf(path,sizeof(path),"soundaliases/%s",cur);
    size=FS_FOpenFileRead(path,&f,qtrue);assert(f&&size>0);
    data=malloc(size);
    fsh[f].fileSize=size;
    assert(FS_Read(data,size,f)==size);
    if(fsh[f].zipFile){
       assert(unztell(fsh[f].handleFiles.file.z)==size&&unzeof(fsh[f].handleFiles.file.z));
       assert(!FS_Read(data,1,f));
    }
    FS_FCloseFile(f);
    if(emit) {unsigned n=(unsigned)strlen(path);fwrite(&n,4,1,stdout);fwrite(path,1,n,stdout);fwrite(&size,4,1,stdout);fwrite(data,1,size,stdout);}
    free(data);cur+=strlen(cur)+1;
 }
 return count;
}
static void check(int argc,char **argv){
 int i,iter,initial,initialNames,cnt;
 clock_t start;
 for(i=2;i<argc;i++)mount(argv[i]);
 mount(NULL);
 cnt=dump(1);initial=decodes;initialNames=packedNames;
 start=clock();
 for(iter=0;iter<atoi(argv[1]);iter++)assert(dump(iter==0)==cnt);
 fprintf(stderr,"tables=%d cold=%d extra=%d names=%d us=%.1f\n",cnt,initial,decodes-initial,packedNames-initialNames,1e6*(clock()-start)/CLOCKS_PER_SEC/iter);
#ifdef UNZ_ALIAS_SLOTS
 fprintf(stderr,"entries=%u bytes=%u\n",unzAliasCount,unzAliasBytes);
#endif
 FS_Shutdown(qfalse);
#ifdef UNZ_ALIAS_SLOTS
 assert(!unzAliasCount&&!unzAliasBytes);
#endif
}
static void verify(const char *path,int n,int value,int mode){
    unsigned char *buf=malloc((size_t)n+16);
    assert(buf);
    assert(readfile(path,n,mode,(char *)buf)==n);
    if(value>=0)for(int j=0;j<n;j++)assert(buf[j]==value);
    free(buf);
}
static void write_loose(const char *file,int value){
    FILE *f=fopen(file,"wb");assert(f);
    for(int i=0;i<512;i++)assert(fputc(value,f)!=EOF);
    assert(!fclose(f));
}
static void negative(const char *lower,const char *upper){
    const char *table="soundaliases/table.csv";
    const char *loose="loose/soundaliases/table.csv";
    const char *extra="loose/soundaliases/extra.csv";
    char alt[32768],*ptr;
    int count,namesz=0,d;
    fileHandle_t f;char payload[512];
    mount(lower);
#ifdef UNZ_ALIAS_SLOTS
    assert(!unzAliasCount&&UNZ_BUFSIZE==65536);
#endif
    /* Allocation failure must leave the delivered file and errno alone. */
    failSave=1;verify(table,512,'A',0);failSave=0;
#ifdef UNZ_ALIAS_SLOTS
    assert(!unzAliasCount);
#endif
    verify(table,512,'A',0);
    d=decodes;verify(table,512,'A',0);
#ifdef UNZ_ALIAS_SLOTS
    assert(unzAliasCount==1&&decodes==d);
#else
    assert(decodes>d);
#endif
    /* A valid hot entry must not hide an error in the actual packed read. */
    assert(FS_FOpenFileRead(table,&f,qtrue)==512);fsh[f].fileSize=512;
    failRead=1;assert(FS_Read(payload,512,f)==UNZ_ERRNO);failRead=0;
    assert(unztell(fsh[f].handleFiles.file.z)==0);FS_FCloseFile(f);
    d=decodes;
    verify(table,512,'A',1);
    verify(table,512,'A',2);
    verify(table,512,'A',3);
    verify("other/table.csv",512,'A',0);
    verify("soundaliases/deep/table.csv",512,'A',0);
    verify("soundaliases/table.txt",512,'A',0);
    assert(decodes>=d+6);
    verify("soundaliases/raw.csv",512,'R',0);
    verify("soundaliases/big.csv",90000,-1,0);
    verify("soundaliases/large.csv",2097153,'L',0);
#ifdef UNZ_ALIAS_SLOTS
    assert(unzAliasCount==1);
#endif
    /* Same path and size, different bytes. The second pack has priority. */
    mount(upper);
    d=decodes;verify(table,512,'B',0);assert(decodes>d);
    d=decodes;verify(table,512,'B',0);
#ifdef UNZ_ALIAS_SLOTS
    assert(unzAliasCount==2&&decodes==d);
#endif
    count=FS_GetFileList("soundaliases",".csv",names,sizeof(names));assert(count==4);
    ptr=names;
    for(int j=0;j<count;j++)ptr+=strlen(ptr)+1;
    namesz=(int)(ptr-names);
    /* Exercise the unindexed fallback and the filtered route. */
    assert(FS_GetFileList("SOUNDALIASES",".csv",alt,sizeof(alt))==count);
    assert(!memcmp(names,alt,namesz));
    assert(!FS_GetFileList("soundaliases",".csv",alt,1));
    {
      int slots=0;char **result=FS_ListFilteredFiles("soundaliases",".csv","other/",&slots);
      assert(result&&slots==1&&!strcmp(result[0],"other/table.csv"));FS_FreeFileList(result);
    }
    mount(NULL);
    write_loose(loose,'C');verify(table,512,'C',0);
    write_loose(loose,'D');verify(table,512,'D',0);
    write_loose(extra,'E');verify("soundaliases/extra.csv",512,'E',0);
    assert(FS_GetFileList("soundaliases",".csv",alt,sizeof(alt))==count+1);
    assert(!remove(loose)&&!remove(extra));verify(table,512,'B',0);
    assert(FS_GetFileList("soundaliases",".csv",alt,sizeof(alt))==count);
    assert(!memcmp(names,alt,namesz));
    FS_Shutdown(qfalse);
#ifdef UNZ_ALIAS_SLOTS
    assert(!unzAliasCount&&!unzAliasBytes);
#endif
    mount(lower);
    d=decodes;verify(table,512,'A',0);assert(decodes>d);
    FS_Shutdown(qfalse);
    fprintf(stderr,"negative controls passed\n");
}
int main(int argc,char **argv){
 assert(argc>=3);_setmode(_fileno(stdout),_O_BINARY);
 stub.string="";fs_debug=fs_homepath=fs_basepath=fs_basegame=fs_cdpath=fs_copyfiles=fs_gamedirvar=fs_restrict=&stub;
 if(!strcmp(argv[1],"negative"))negative(argv[2],argv[3]);
 else check(argc,argv);
 return 0;
}
'''
def compile_source(d,code,asan=False):
    f=d/'test.c';f.write_text(code,encoding='utf-8')
    exe=d/'test.exe'
    cmd=['cl.exe','/nologo','/TC','/O2','/MT','/W0','/std:c11','/D_CRT_SECURE_NO_WARNINGS','/Fe:test.exe','test.c','/link','/INCREMENTAL:NO']
    if asan:cmd.insert(1,'/fsanitize=address')
    p=subprocess.run(cmd,cwd=d,capture_output=True)
    if p.returncode:raise ValueError((p.stdout+p.stderr).decode('utf-8','replace')[:1300])
    return exe
def run(exe,paks,loops):
    proc=subprocess.run([exe,str(loops),*paks],cwd=exe.parent,capture_output=True)
    status=proc.stderr.decode('utf-8','replace')
    if proc.returncode:raise RuntimeError((proc.returncode,status[:1436]))
    print(status.strip());return proc.stdout
def negatives(exe):
    import random
    d=exe.parent
    (d/'loose/soundaliases').mkdir(parents=True,exist_ok=True)
    lo,hi=d/'first.pk3',d/'second.pk3'
    key='soundaliases/table.csv'
    with zipfile.ZipFile(lo,'w',zipfile.ZIP_DEFLATED)as z:
        for path in (key,'other/table.csv','soundaliases/deep/table.csv','soundaliases/table.txt'):
            z.writestr(path,b'A'*512)
        z.writestr('soundaliases/raw.csv',b'R'*512,compress_type=zipfile.ZIP_STORED)
        z.writestr('soundaliases/big.csv',random.Random(173).randbytes(90000))
        z.writestr('soundaliases/large.csv',b'L'*2097153)
    with zipfile.ZipFile(hi,'w',zipfile.ZIP_DEFLATED)as z:
        z.writestr(key,b'B'*512)
    with zipfile.ZipFile(lo)as a,zipfile.ZipFile(hi)as b:
        assert a.getinfo(key).compress_size==b.getinfo(key).compress_size
    assert not run(exe,[lo,hi],'negative')
def reference(paks):
    # Build the independent expected order. Later mounts shadow earlier ones.
    payloads={}
    capacity=0
    for p in reversed(paks):
        with zipfile.ZipFile(p)as z:
            for entry in z.infolist():
                key=entry.filename.lower()
                if re.fullmatch(r'soundaliases/[^/\\]+\.csv',key)and key not in payloads:
                    payloads[key]=z.read(entry)
                    capacity+=entry.file_size+entry.compress_size
                    if entry.compress_type!=zipfile.ZIP_DEFLATED or not 0<entry.compress_size<=65536:
                        raise ValueError('full replay control needs one-block deflate archives')
    if not payloads or len(payloads)>16 or capacity>2097152:
        raise ValueError('full replay control expects 1..16 eligible tables within 2 MiB')
    def item(data):return struct.pack('<I',len(data))+data
    return b''.join(item(name.encode('ascii'))+item(data) for name,data in payloads.items())
def synthetic(d):
    paks=[d/'base.pk3',d/'update.pk3']
    for i,pak in enumerate(paks):
        with zipfile.ZipFile(pak,'w',zipfile.ZIP_DEFLATED)as z:
            for j in range(250):z.writestr('other/{:03}.txt'.format(j),b'control')
            if not i:z.writestr('soundaliases/base.csv',b'base'*113)
            z.writestr('soundaliases/interleaved.txt',b'ignored')
            z.writestr('soundaliases/override.csv',b'X'*512 if i else b'Y'*512)
            z.writestr('soundaliases/nested/other.csv',b'ignored')
    return paks
def exercise(parts,paks,loops,asan,legacy,tmpdir=None):
    if not __debug__:raise ValueError('run without python -O')
    if not 1<=loops<=2000:raise ValueError('bad loop count')
    if 'FS_Shutdown( qfalse );' not in parts['files.c'].split('void FS_Restart( int checksumFeed ) {',1)[1]:
        raise AssertionError('review FS_Restart invalidation')
    code=source(parts['files.c'],parts['unzip.c'],parts['unzip.h'],read('fs_pack_list_match56.inc'))
    with tempfile.TemporaryDirectory(prefix='team902snd_',dir=tmpdir)as temp:
        d=Path(temp)
        exe=compile_source(d,code,asan)
        negatives(exe)
        for archives in [synthetic(d)]+([paks]if paks else []):
            expected=reference(archives)
            proc=subprocess.run([exe,str(loops),*archives],cwd=d,capture_output=True)
            status=proc.stderr.decode('utf-8','replace')
            if proc.returncode:raise RuntimeError((proc.returncode,status[:1310]))
            # Check every byte and the logical list, including its order.
            assert expected+expected==proc.stdout
            match=re.search(r'tables=(\d+) cold=(\d+) extra=(\d+) names=(\d+)',status)
            assert match
            tables,cold,extra,names=map(int,match.groups())
            assert cold==tables
            if legacy:
                assert extra==loops*cold
            else:
                assert extra==0 and 'entries=' in status
            print(status.strip(),'sha256='+hashlib.sha256(proc.stdout).hexdigest())
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest',type=Path,help='optional map-process-report.json with local PK3 paths')
    parser.add_argument('--asan',action='store_true')
    parser.add_argument('--legacy',action='store_true',help='require old decoder hit counts for differential controls')
    parser.add_argument('--loops',type=int,default=5)
    opts=parser.parse_args()
    paks=[]
    if opts.manifest:
        records=json.loads(opts.manifest.read_text('utf-8'))['original_archives_before']
        paks=[Path(r['path']).resolve(strict=True)for r in records]
        if not paks or any(not p.is_file()or p.suffix.lower()!='.pk3'for p in paks):
            raise ValueError('expected local mounted PK3 inputs')
    parts={name:read(name) for name in ('files.c','unzip.c','unzip.h')}
    exercise(parts,paks,opts.loops,opts.asan,opts.legacy)
if __name__=='__main__':main()
