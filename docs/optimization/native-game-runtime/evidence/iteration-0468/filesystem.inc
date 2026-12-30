static qboolean g_cod1MapEntities=qtrue;
static int spawned,errors;
#include "maps.inc"
void QDECL Com_Error(int levelCode,const char *s,...){abort();}
void QDECL G_Error(const char *s,...){
    CHECK(!strcmp(s,"GAME: cannot load info/ai_lochit_dmgtable"));++errors;
}
static struct Image {int size;unsigned char data[8300];} images[25];
static int fileIndex,offset,opened,closed,readOps,trapIndex,inject;
static int QDECL filesystem(int op,...){
    va_list ap;int result=0;
    struct Image *src=images+fileIndex;
    va_start(ap,op);
    ++trapIndex;
    if(op==G_FS_FOPEN_FILE){
        const char *path=va_arg(ap,const char *);
        fileHandle_t *file=va_arg(ap,fileHandle_t *);
        CHECK(!strcmp(path,"info/ai_lochit_dmgtable")&&va_arg(ap,int)==FS_READ&&!*file);
        CHECK(!opened&&!offset&&!closed);++opened;
        if(src->size>=0)*file=73;
        result=src->size;
    }else if(op==G_FS_READ){
        void *bytes=va_arg(ap,void *);
        int n=va_arg(ap,int);
        CHECK(va_arg(ap,int)==73&&opened&&!closed&&n>=0&&n<=src->size-offset);
        CHECK(n==(readOps==0?11:src->size-11));++readOps;
        if(inject==10+trapIndex)--n;
        CHECK(n>=0);memcpy(bytes,src->data+offset,n);offset+=n;result=n;
    }else{
        CHECK(op==G_FS_FCLOSE_FILE&&va_arg(ap,int)==73&&opened&&!closed);++closed;
    }
    va_end(ap);
    CHECK(!cod1DamageTable.loaded&&!G_Cod1DamageTableCurrent(cod1EntityEpoch));
    if(inject==trapIndex)G_Cod1EntityMapEnd();
    if(inject==20+trapIndex)CHECK(!G_Cod1DamageTableBegin());
    return result;
}
static void boundary(int index,int change){
    uint64_t old=cod1EntityEpoch;
    G_Cod1EntityMapBegin();
    CHECK(cod1EntityEpoch==old+1&&!cod1DamageTable.epoch&&!cod1EntityReady);
    CHECK(!G_Cod1DamageTableCurrent(old));
    inject=change;offset=opened=closed=readOps=errors=spawned=trapIndex=0;
    fileIndex=index;
    spawn_fragment();
    if(g_cod1MapEntities&&g_gametype.integer==GT_SINGLE_PLAYER){
        CHECK(opened==1&&closed==(images[index].size>=0));
        CHECK(!G_Cod1DamageTableCurrent(cod1EntityEpoch));
        CHECK(!G_Cod1DamageTableBegin()&&opened==1);
    }else CHECK(!opened&&!closed&&spawned);
    G_Cod1EntityMapReady();
}
static void tables(void){
    FILE *f=fopen("inputs.bin","rb");
    CHECK(f);
    for(int k=0;k<25;k++){
        int n;CHECK(fread(&n,4,1,f)==1&&n>=-1&&n<=(int)sizeof(images[k].data));
        images[k].size=n;
        if(n>0)CHECK(fread(images[k].data,1,n,f)==n);
    }
    CHECK(fgetc(f)==EOF&&!fclose(f));
    dllEntry(filesystem);
    g_gametype.integer=GT_SINGLE_PLAYER;
}
