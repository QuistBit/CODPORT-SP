/* Private read for an optional loading hint. Never call a normal VFS
 * open for a speculative loose file: it consumes the gameplay rand(). */
#include "cod1_ambient_warm.h"
#include <io.h>
#include <fcntl.h>
#include <share.h>
#include <sys/stat.h>

/* The local unzip build does not verify the member CRC on close. */
static uint32_t FS_WarmCRC(const unsigned char *data,unsigned bytes){
    uint32_t table[256],v=UINT32_MAX;
    unsigned i,k;
    for(i=0;i<256;i++){
        uint32_t x=i;
        for(k=0;k<8;k++)x=(x>>1)^((x&1)?0xedb88320u:0);
        table[i]=x;
    }
    for(i=0;i<bytes;i++)v=(v>>8)^table[(v^data[i])&255];
    return v^UINT32_MAX;
}

/* Private stream only. No global proof, referenced flags, file slot,
 * borrowed cursor or shared decompressor changes. */
static int FS_WarmMember(const char *path,unsigned char *dest,unsigned char **allocate,unsigned limit){
    unsigned long pos;
    pack_t *pak=FS_AliasOwner(path,&pos);
    unz_s local;
    char name[C1SA_PATH]={0};
    int ok=0,n=0;
    if(!pak||!pak->handle||pak->sharedZipInUse||((unz_s *)pak->handle)->pfile_in_zip_read)return 0;
    local=*(unz_s *)pak->handle;
    local.file=fopen(pak->pakFilename,"rb");
    if(!local.file)return 0;
    if(unzSetCurrentFileInfoPosition((unzFile)&local,pos)!=UNZ_OK||!local.current_file_ok||
       local.pos_in_central_dir!=pos||!local.cur_file_info.uncompressed_size||
       local.cur_file_info.uncompressed_size>limit||local.cur_file_info.size_filename>=sizeof(name)||
       local.cur_file_info.flag&1u||
       unzGetCurrentFileInfo((unzFile)&local,NULL,name,sizeof(name),NULL,0,NULL,0)!=UNZ_OK||
       strlen(name)!=local.cur_file_info.size_filename||FS_FilenameCompare(name,path))goto done;
    n=(int)local.cur_file_info.uncompressed_size;
    if(allocate){dest=malloc((size_t)n);if(!dest)goto done;}
    if(unzOpenCurrentFile((unzFile)&local)==UNZ_OK){
        ok=unzReadCurrentFile((unzFile)&local,dest,(unsigned)n)==n&&
           FS_WarmCRC(dest,(unsigned)n)==local.cur_file_info.crc;
    }
done:
    if(local.pfile_in_zip_read&&unzCloseCurrentFile((unzFile)&local)!=UNZ_OK)ok=0;
    if(fclose(local.file))ok=0;
    if(allocate){if(ok)*allocate=dest;else free(dest);}
    return ok?n:0;
}

int FS_Cod1WarmTables(cod1AliasCatalog_t *out){
    char names[32768]={0};
    int i,count;
    size_t at=0;
    if(!out||!FS_AliasNamespace("soundaliases",NULL))return 0;
    count=FS_GetFileList("soundaliases",".csv",names,sizeof(names));
    if(count<=0||count>C1SA_MEMBERS)return 0;
    out->count=out->used=out->generation=0;
    for(i=0;i<count;i++){
        cod1AliasTable_t *t=out->csv+i;
        const char *leaf=names+at,*end=memchr(leaf,0,sizeof(names)-at);
        int n,j;
        if(!end||end-leaf<5||end-leaf>=64||strstr(leaf,"..")||strstr(leaf,"rtcwkey")||
           leaf[strspn(leaf,"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-.")])return 0;
        at+=(size_t)(end-leaf)+1;
        if(at>=sizeof(names))return 0;
        Com_sprintf(t->path,sizeof(t->path),"soundaliases/%s",leaf);
        if(!FS_IsSoundAliasTable(t->path))return 0;
        for(j=0;j<i;j++)if(!FS_FilenameCompare(t->path,out->csv[j].path))return 0;
        n=FS_WarmMember(t->path,(unsigned char *)out->decoded+out->used,NULL,C1SA_BUDGET-out->used);
        if(n<=0||memchr(out->decoded+out->used,0,(size_t)n))return 0;
        t->offset=out->used;t->size=(unsigned)n;out->used+=(unsigned)n;out->count++;
    }
    return 1;
}

int FS_Cod1WarmInput(const char *path,unsigned char **out,int limit){
    if(!out)return 0;
    *out=NULL;
    if(!path||limit<=0||strncmp(path,"sound/",6)||strstr(path,"..")||strstr(path,"rtcwkey")||
       !FS_AliasNamespace("sound",NULL))return 0;
    return FS_WarmMember(path,NULL,out,(unsigned)limit);
}

static int FS_WarmPath(const char *key,char *path){
    static const char prefix[]="cod1cache/mp3_v1_";
    const char *s;size_t n;
    if(!key||strncmp(key,prefix,sizeof(prefix)-1))return 0;
    s=key+sizeof(prefix)-1;
    if(strspn(s,"0123456789abcdef")!=8||s[8]!='_')return 0;
    s+=9;n=strspn(s,"0123456789abcdef");
    if(!n||n>8||strcmp(s+n,".wav"))return 0;
    if(!fs_searchpaths||!fs_homepath||!fs_homepath->string||
       strlen(fs_homepath->string)+strlen(fs_gamedir)+strlen(key)+8>=MAX_OSPATH)return 0;
    Q_strncpyz(path,FS_BuildOSPath(fs_homepath->string,fs_gamedir,key),MAX_OSPATH);
    return 1;
}

int FS_Cod1WarmAbsent(const char *key){
    char path[MAX_OSPATH];
    /* The NULL-handle query does not invoke random() or reserve a handle. */
    return FS_WarmPath(key,path)&&!FS_FOpenFileRead(key,NULL,qfalse)&&!FS_FileExists(key);
}

void FS_Cod1WarmDiscard(cod1WarmFile_t *file){
    if(file->stream){
        FILE *f=file->stream;file->stream=NULL;
        fclose(f);remove(file->partial);
    }
}

int FS_Cod1WarmStage(cod1WarmFile_t *file,const char *key,const unsigned char *data,int size){
    int fd=-1;
    FILE *f;
    if(file->stream||!data||size<=44||!FS_WarmPath(key,file->path)||
       !FS_Cod1WarmAbsent(key)||FS_CreatePath(file->path))return 0;
    Com_sprintf(file->partial,sizeof(file->partial),"%s.part",file->path);
    if(_sopen_s(&fd,file->partial,_O_WRONLY|_O_BINARY|_O_CREAT|_O_EXCL|_O_NOINHERIT,
                _SH_DENYRW,_S_IREAD|_S_IWRITE)||fd<0)return 0;
    f=_fdopen(fd,"wb");
    if(!f){_close(fd);remove(file->partial);return 0;}
    file->stream=f;
    if(fwrite(data,1,(size_t)size,f)!=(size_t)size||fflush(f)){
        FS_Cod1WarmDiscard(file);return 0;
    }
    return 1;
}

/* Only after the ordinary SCA_Path lookup missed. Windows CRT rename
 * refuses an existing destination. No FS_Rename overwrite fallback. */
int FS_Cod1WarmPublish(cod1WarmFile_t *file,const char *key,int (*current)(const void *),const void *user){
    char path[MAX_OSPATH];
    FILE *f=file->stream;
    if(!f)return 0;
    file->stream=NULL;
    if(!fclose(f)&&FS_WarmPath(key,path)&&!strcmp(path,file->path)&&FS_Cod1WarmAbsent(key)&&
       current(user)&&!rename(file->partial,file->path))return 1;
    remove(file->partial);return 0;
}
