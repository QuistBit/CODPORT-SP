/* One optional, private loading candidate. Only SCA_Path may publish it,
 * after an actual script operation has passed the normal stream guards. */
#include "../qcommon/cod1_ambient_warm.h"
#include <errno.h>
typedef struct {
    unsigned id;
    int server;
    uint64_t revision;
    char map[MAX_QPATH],source[MAX_QPATH],key[MAX_QPATH];
    unsigned char *input;
    int length,size;
    cod1WarmFile_t file;
} scaWarm_t;
static scaWarm_t scaWarm;
static int scaWarmBusy;
static void SCA_WarmCancel(void){
    scaWarm_t old=scaWarm;
    memset(&scaWarm,0,sizeof(scaWarm));
    FS_Cod1WarmDiscard(&old.file);
    free(old.input);
}
static int SCA_WarmMap(const scaWarm_t *w){
    return w->id&&w->id==CL_Cod1AmbientServerId()&&w->id==s_cod1Ambient.server_id&&
        w->server==cl.serverId&&!strncmp(w->map,cl.mapname,sizeof(w->map))&&
        com_sv_running&&com_sv_running->integer&&!clc.demoplaying&&snd.s_soundStarted;
}
static int SCA_WarmCurrent(const scaWarm_t *w){
    return cls.state==CA_LOADING&&!s_cod1AmbientBusy&&w->revision&&w->revision!=UINT64_MAX&&
           w->revision==s_cod1Ambient.revision&&SCA_WarmMap(w);
}
/* Exact single-map, looping streamed MP3 under the ambient directory.
 * Multiple possible candidates, global rows and negative-only loadspecs
 * deliberately do not qualify. The real parser rechecks every table. */
static int SCA_WarmRow(const char *data,unsigned bytes,const char *map,char *alias) {
    enum {NAME,FILECOL,LOAD,CH,TYPE,LOOP,COUNT};
    static const char *keys[COUNT]={"name","file","loadspec","channel","type","loop"};
    const char *p=data,*end=data+bytes;
    int header=0,columns[COUNT],i;
    char cell[256],values[COUNT][256],path[CW_VIEW_PATH];
    if(bytes>=3&&(unsigned char)p[0]==239&&(unsigned char)p[1]==187&&(unsigned char)p[2]==191)p+=3;
    while(p<end) {
        const char *finish=p;
        int column=0,bad=0;
        while(finish<end && *finish!='\r' && *finish!='\n')++finish;
        for(i=0;i<COUNT;i++){values[i][0]=0;if(!header)columns[i]=-1;}
        while(p<finish) {
            p=CW_AliasCell(p,finish,cell,sizeof(cell),&bad);
            if(!column && (!cell[0] || cell[0]=='#'))break;
            if(header&&columns[NAME]==column&&Q_stricmpn(cell,"ambient_",8))break;
            for(i=0;i<COUNT;i++) {
                if(!header){if(CW_AliasEqual(cell,keys[i]))columns[i]=column;}
                else if(columns[i]==column)CW_AliasCopy(values[i],sizeof(values[i]),cell);
            }
            ++column;
        }
        p=finish;while(p<end && (*p=='\r'||*p=='\n'))++p;
        if(!header){if(!bad&&columns[NAME]>=0&&columns[FILECOL]>=0)header=1;continue;}
        if(bad || !CW_AliasEqual(values[LOAD],map) || !CW_AliasEqual(values[CH],"local") ||
           !CW_AliasEqual(values[TYPE],"streamed") || !CW_AliasEqual(values[LOOP],"looping") ||
           !Cod1MusicAliasToken(values[NAME]) || Q_stricmpn(values[NAME],"ambient_",8) ||
           !CW_ViewPath(path,values[FILECOL],"sound/",0) || Q_stricmpn(path,"sound/ambient/",14) ||
           strlen(path)>=MAX_QPATH || Q_stricmp(path+strlen(path)-4,".mp3"))continue;
        if(*alias)return 0;
        Q_strncpyz(alias,values[NAME],COD1_AMBIENT_ALIAS_BYTES);
    }
    return 1;
}


static int SCA_WarmPlan(const scaWarm_t *w,const char *map,cod1AmbientPlan *plan){
    cod1AliasCatalog_t *image=calloc(1,sizeof(*image));
    char alias[COD1_AMBIENT_ALIAS_BYTES]={0};
    unsigned i;
    int found=0;
    if(!image)return 0;
    if(!FS_Cod1WarmTables(image)||!SCA_WarmCurrent(w)||!image->count||
       image->count>C1SA_MEMBERS||image->used>C1SA_BUDGET)goto done;
    for(i=0;i<image->count;i++){
        const cod1AliasTable_t *t=image->csv+i;
        if(!t->size||t->offset>image->used||t->size>image->used-t->offset||
           !SCA_WarmRow(image->decoded+t->offset,t->size,map,alias))goto done;
    }
    if(!alias[0])goto done;
    for(i=0;i<image->count;i++){
        const cod1AliasTable_t *t=image->csv+i;
        cod1AmbientPlan candidate={0};
        int n=Cod1AmbientTable(image->decoded+t->offset,(int)t->size,alias,map,&candidate);
        if(n<0||(n&&found)){found=0;break;}
        if(n){*plan=candidate;found=1;}
    }
done:
    free(image);return found;
}

void S_Cod1WarmAmbient(int profile){
    scaWarm_t w={0};
    cod1AmbientPlan plan;
    char map[MAX_QPATH];
    unsigned char *wav=NULL;
    size_t n;
    wavinfo_t info;
    int saved=errno;
    const char *status="skipped";
    if(scaWarmBusy||scaWarm.file.stream)return;
    scaWarmBusy=1;
    w.id=CL_Cod1AmbientServerId();w.server=cl.serverId;w.revision=s_cod1Ambient.revision;
    if(!memchr(cl.mapname,0,sizeof(cl.mapname)))goto done;
    Q_strncpyz(w.map,cl.mapname,sizeof(w.map));n=strlen(w.map);
    if(!SCA_WarmCurrent(&w)||n<=9||Q_stricmpn(w.map,"maps/",5)||Q_stricmp(w.map+n-4,".bsp"))goto done;
    Q_strncpyz(map,w.map+5,sizeof(map));map[n-9]=0;
    if(!Cod1MusicAliasToken(map)||!SCA_WarmPlan(&w,map,&plan)||!SCA_WarmCurrent(&w))goto done;
    status="unavailable";
    Q_strncpyz(w.source,plan.path,sizeof(w.source));
    w.length=FS_Cod1WarmInput(w.source,&w.input,COD_MP3_MAX_INPUT);
    if(!w.input||w.length<=0||w.length>COD_MP3_MAX_INPUT||!SCA_WarmCurrent(&w))goto done;
    Com_sprintf(w.key,sizeof(w.key),"cod1cache/mp3_v1_%08x_%x.wav",Com_BlockChecksum(w.input,w.length),w.length);
    if(!SCA_WarmCurrent(&w))goto done;
    if(!FS_Cod1WarmAbsent(w.key)){status="existing-or-unavailable";goto done;}
    if(!SCA_WarmCurrent(&w))goto done;
    wav=CodMP3_Decode(w.input,w.length,&w.size);
    if(!wav||!SCA_PCM(wav,w.size,&info)||!SCA_WarmCurrent(&w))goto done;
    if(!FS_Cod1WarmStage(&w.file,w.key,wav,w.size)||!SCA_WarmCurrent(&w))goto done;
    scaWarm=w;w.input=NULL;w.file.stream=NULL;status="staged";
done:
    FS_Cod1WarmDiscard(&w.file);free(w.input);free(wav);
    if(profile)Com_Printf("[OPT_AMBIENT] phase=loading status=%s cache=%s bytes=%d\n",
                          status,w.key[0]?w.key:"-",w.size);
    scaWarmBusy=0;errno=saved;
}

static int SCA_WarmLease(const void *p){return SCA_Current((const cod1AmbientSoundLease_t *)p);}
static int SCA_WarmTake(const char *source,const char *key,const void *input,int length,
                        const cod1AmbientSoundLease_t *lease){
    scaWarm_t pending;
    int saved=errno,ok=0;
    if(!scaWarm.file.stream||strcmp(scaWarm.source,source))return 0;
    pending=scaWarm;memset(&scaWarm,0,sizeof(scaWarm));
    if(SCA_WarmMap(&pending)&&SCA_Current(lease)&&pending.length==length&&!strcmp(pending.key,key)&&
       !memcmp(pending.input,input,(size_t)length))
        ok=FS_Cod1WarmPublish(&pending.file,key,SCA_WarmLease,lease);
    FS_Cod1WarmDiscard(&pending.file);free(pending.input);errno=saved;
    return ok;
}
