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
    FILE *output=fopen("words.bin","wb");CHECK(output);
    for(int k=0;k<25;k++){
        int bad=k==1||k==2||k==3||k==16||k==17||k==18;
        boundary(k,0);
        CHECK(spawned==!bad&&errors==bad&&G_Cod1DamageTableCurrent(cod1EntityEpoch)==!bad);
        CHECK(!G_Cod1DamageTableCurrent(cod1EntityEpoch-1)&&!G_Cod1DamageTableBegin());
        CHECK(fwrite(cod1DamageTable.values,sizeof(float),19,output)==19);
        printf("table=%d reads=%d bytes=%d closed=%d loaded=%d\n",k,readOps,offset,closed,spawned);
    }
    CHECK(!fclose(output));
    for(int k=1;k<=4;k++){
        boundary(0,k);
        CHECK(!cod1EntityActive&&!cod1DamageTable.epoch&&!spawned&&!errors&&closed);
        boundary(0,k+20);
        CHECK(G_Cod1DamageTableCurrent(cod1EntityEpoch)&&opened==1&&readOps==2&&closed==1);
    }
    for(int k=12;k<=13;k++){
        boundary(0,k);CHECK(!spawned&&errors==1&&closed==1&&!G_Cod1DamageTableCurrent(cod1EntityEpoch));
    }
    g_cod1MapEntities=qfalse;boundary(0,0);
    CHECK(!cod1DamageTable.epoch&&!G_Cod1DamageTableCurrent(cod1EntityEpoch));
    g_cod1MapEntities=qtrue;g_gametype.integer=GT_FFA;boundary(0,0);
    CHECK(!cod1DamageTable.epoch&&!G_Cod1DamageTableCurrent(cod1EntityEpoch));
    g_gametype.integer=GT_SINGLE_PLAYER;
    boundary(5,0);
    CHECK(G_Cod1DamageTableCurrent(cod1EntityEpoch)&&cod1DamageTable.values[2]==2.5f);
    G_Cod1EntityMapEnd();CHECK(!cod1DamageTable.loaded&&!G_Cod1DamageTableCurrent(cod1EntityEpoch));
    printf("PASS table retire=4 reentry=4 short=2 other=2\n");
}
