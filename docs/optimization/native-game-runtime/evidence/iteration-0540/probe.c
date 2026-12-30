/* Instrumented GAME map constructors. Only CM and the engine namespace
 * reply here. The selected event receiver lives in trigger.c. */
#include "g_spawn.c"
#include "../qcommon/cod1_bsp.h"
#include <assert.h>
#include <stdio.h>
#include <stdarg.h>
void begin_map(void);
void dllEntry(int (QDECL *)(int,...));
int G_Cod1TouchThreadCurrent(const GscEntityRef*,uint64_t);
extern int received;
enum { NORMAL, OLD_MODE, HIGH, NEGATIVE, INVALID, RANGE, MISSING, MALFORMED, MODE_EDIT, COUNT_EDIT, MUTATE_NAME, MUTATE_SHAPE, BAD_BIND, BAD_INDEX, REUSE_COUNT, REUSE_BIND, REUSE_LINK, FAILED_LINK, LINK_EDIT, BAD_CALLBACK, STALE_MODEL, STALE_CONTENTS, STALE_FLAGS, STALE_BOUNDS, STALE_SLOT, WRONG_WAIT, STALE_NAME, ALTERED_PLAYER, REUSE_PROFILE, REUSE_TOUCH, SPECTATOR, ORDINARY, NO_MAP_BIRTH, MUTATE_ZERO, CHANGE_SELECT, LIMIT };
static int fault,binds,links,reads,closes,mode_reads,notices,reused,total,model_count,header_bytes;
static char model[24];
static gentity_t*e,after;
static GscEntityRef ref;
static void replace_slot(void){
    assert(!reused++);memset(e,0,sizeof(*e));G_InitGentity(e);e->health=755;
    assert(!G_Cod1EntitySameAllocation(&ref));after=*e;
}
static int integer(const char*key){
    if(!strcmp(key,"g_cod1GscTest"))return 1;
    if(!strcmp(key,"g_cod1GscEntityTest")){
        ++mode_reads;
        if(fault==CHANGE_SELECT&&mode_reads==1)e->spawnflags=0;
        if(fault==MODE_EDIT&&mode_reads==2)e->spawnflags=1;
        if(fault==REUSE_PROFILE&&mode_reads==2)replace_slot();
        if(fault==REUSE_TOUCH&&!level.spawning&&!reused)replace_slot();
        return fault==OLD_MODE||fault==ORDINARY?5:43;
    }
    if(!strcmp(key,"savegame_loading"))return 0;
    fprintf(stderr,"unexpected cvar %s\n",key);abort();
}
static int QDECL engine(int op,...){
    va_list ap;int rc=0;va_start(ap,op);
    switch(op){
    case G_CVAR_VARIABLE_INTEGER_VALUE:rc=integer(va_arg(ap,const char*));break;
    case G_CVAR_VARIABLE_STRING_BUFFER:{
        const char*key=va_arg(ap,const char*);char*out=va_arg(ap,char*);int cap=va_arg(ap,int);
        assert(!strcmp(key,"mapname")&&cap>8);strcpy(out,"fixture");break;}
    case G_FS_FOPEN_FILE:{
        const char*p=va_arg(ap,const char*);fileHandle_t*h=va_arg(ap,fileHandle_t*);
        assert(!strcmp(p,"maps/fixture.bsp")&&va_arg(ap,int)==FS_READ);
        *h=19;rc=header_bytes+model_count*48;break;}
    case G_FS_READ:{
        int*header=va_arg(ap,int*);int size=va_arg(ap,int);
        assert(va_arg(ap,int)==19&&size==header_bytes&&!reads++);
        memset(header,0,size);memcpy(header,"IBSP",4);
        header[1]=fault==MALFORMED?58:59;
        header[2+2*COD1_BSP_LUMP_MODELS]=model_count*48;
        header[3+2*COD1_BSP_LUMP_MODELS]=header_bytes;
        if(fault==COUNT_EDIT)e->spawnflags=8;
        if(fault==REUSE_COUNT)replace_slot();
        rc=size;break;}
    case G_FS_FCLOSE_FILE:assert(va_arg(ap,int)==19&&!closes++);break;
    case G_SET_BRUSH_MODEL:{
        gentity_t*bound=va_arg(ap,gentity_t*);const char*key=va_arg(ap,const char*);
        assert(bound==e&&!strcmp(key,"*17")&&!binds++);
        e->r.bmodel=fault!=BAD_BIND;e->s.modelindex=fault==BAD_INDEX?19:17;
        e->r.contents=-1;e->r.linked=qtrue;e->r.linkcount++;e->s.solid=221;
        VectorSet(e->r.mins,-20,-30,-7);VectorSet(e->r.maxs,40,33,12);
        if(fault==MUTATE_NAME)model[1]='2';
        if(fault==MUTATE_SHAPE)e->r.mins[0]=50;
        if(fault==REUSE_BIND)replace_slot();
        break;}
    case G_LINKENTITY:
        assert(va_arg(ap,gentity_t*)==e&&!links++);
        e->r.linked=fault!=FAILED_LINK;e->r.linkcount++;e->s.solid=222;
        if(fault==LINK_EDIT)e->r.mins[1]++;
        if(fault==REUSE_LINK)replace_slot();
        break;
    case G_PRINT:{
        const char*msg=va_arg(ap,const char*);
        if(strstr(msg,"random >= wait"))++notices;
        else assert(strstr(msg,"R86"));
        break;}
    case G_ERROR:fprintf(stderr,"GAME %s\n",va_arg(ap,const char*));abort();
    default:fprintf(stderr,"unexpected engine call %d\n",op);abort();
    }
    va_end(ap);return rc;
}
static unsigned native_mask(int f){
    unsigned v=(f&8)?0:0x40000000u;
    if(f&1)v|=0x40000u;
    if(f&2)v|=0x80000u;
    if(f&4)v|=0x100000u;
    if(f&16)v|=8;
    return v;
}
static void reject(void){
    uint32_t f=9;uint64_t token=0;
    assert(!G_Cod1PathTriggerMultipleCurrent(&ref));
    assert(!G_Cod1PathEntityRead(&ref,&f)&&f==9);
    assert(!G_Cod1PathSpawnWorldReady()&&!G_Cod1PathNodeWorldBegin(&token)&&!token);
}
static void ready(int f){
    uint32_t flags=9;uint64_t token=0;C1PathEntityRecord*r=cod1PathEntities+144;
    assert(G_Cod1PathTriggerMultipleCurrent(&ref));
    assert(r->present&&r->kind==2&&r->birth==3&&r->spawnflags==f&&r->nativeContents==native_mask(f));
    assert(G_Cod1PathEntityRead(&ref,&flags)&&!flags);
    flags=9;assert(G_Cod1ContactFlags(&ref,&flags)&&!flags);
    assert(G_Cod1PathSpawnWorldReady());
    assert(G_Cod1PathNodeWorldBegin(&token)&&token&&G_Cod1PathNodeWorldCurrent(token));
    G_Cod1PathNodeWorldEnd(token);assert(!G_Cod1PathNodeWorldCurrent(token));
    token=0;assert(G_Cod1PathWorldBegin(&token)==1&&G_Cod1PathWorldCurrent(token));
    assert((unsigned)e->r.contents==native_mask(f)&&G_Cod1PathWorldEnd(token));
    assert(!G_Cod1PathWorldCurrent(token)&&G_Cod1PathTriggerMultipleCurrent(&ref));
    assert(!!G_Cod1TouchThreadCurrent(&ref,ref.generation)==!(f&8));
}
static void player(void){
    gentity_t*p=g_entities;GscEntityRef who;
    G_InitGentity(p);p->classname="player";p->client=g_clients;
    memset(g_clients,0,sizeof(g_clients));p->health=p->client->ps.stats[STAT_HEALTH]=100;
    p->client->pers.connected=CON_CONNECTED;
    if(fault==ALTERED_PLAYER)p->client->noclip=qtrue;
    if(fault==SPECTATOR)p->client->sess.sessionTeam=TEAM_SPECTATOR;
    assert(G_Cod1EntityCapture(p,&who));
    G_Cod1TriggerMultipleTouch(e,p,NULL);
}
static void exercise(int f,int params,int which){
    static char*wait[]={"","-1","0.1","0",".1","0.05","4","5","8","2"};
    begin_map();g_cod1MapEntities=qtrue;fault=which;
    links=binds=notices=reused=reads=closes=mode_reads=received=0;
    e=g_entities+144;G_InitGentity(e);assert(G_Cod1EntityCapture(e,&ref));
    if(fault!=NO_MAP_BIRTH)Cod1PathEntityMapBirth(e);
    strcpy(model,"*17");e->classname="trigger_multiple";e->model=model;e->spawnflags=f;
    if(fault==HIGH)e->spawnflags=32;
    if(fault==NEGATIVE)e->spawnflags=-1;
    if(fault==INVALID)strcpy(model,"*4x");
    if(fault==RANGE)strcpy(model,"*32");
    if(fault==MISSING)e->model=NULL;
    if(params){
        level.numSpawnVars=1;level.spawnVars[0][0]="wait";level.spawnVars[0][1]=wait[params];
        if(params==4){level.numSpawnVars++;level.spawnVars[1][0]="random";level.spawnVars[1][1]=".4";}
    }
    assert(G_CallSpawn(e));level.spawning=qfalse;
    assert(reads==closes);
    if(reused){
        assert(!memcmp(e,&after,sizeof(after))&&!G_Cod1EntitySameAllocation(&ref));
        assert(G_Cod1EntityCapture(e,&ref));reject();return;
    }
    if((fault>=OLD_MODE&&fault<=LINK_EDIT)||fault==NO_MAP_BIRTH||fault==CHANGE_SELECT){
        assert(!G_Cod1TouchThreadCurrent(&ref,ref.generation));
        if(fault==NO_MAP_BIRTH||fault==FAILED_LINK||fault==LINK_EDIT)assert(links==1);
        else assert(!links);
        reject();return;
    }
    assert(links==1&&binds==1&&reads==1&&e->r.linked&&e->r.bmodel&&e->s.modelindex==17);
    assert(e->s.eType==ET_INVISIBLE&&(e->r.svFlags&SVF_NOCLIENT)&&!e->use);
    assert((unsigned)e->r.contents==native_mask(f)&&e->spawnflags==f);
    assert((f&8)?!e->touch:e->touch==G_Cod1TriggerMultipleTouch);
    assert(e->wait==(params?(float)atof(wait[params]):.5f));
    assert(e->random==((params==3||params==4)?e->wait-100.0f:0.0f)&&notices==(params==3||params==4));
    ready(f);
    if(fault==BAD_CALLBACK)e->touch=NULL;
    if(fault==STALE_MODEL)e->s.modelindex++;
    if(fault==STALE_CONTENTS)e->r.contents=8;
    if(fault==STALE_FLAGS)e->spawnflags=3;
    if(fault==STALE_BOUNDS)e->r.mins[2]++;
    if(fault==STALE_SLOT)replace_slot();
    if(fault==WRONG_WAIT)e->wait+=1;
    if(fault==STALE_NAME)model[1]='2';
    if(fault==MUTATE_ZERO){e->spawnflags=0;e->r.contents=CONTENTS_TRIGGER;}
    if((fault>=BAD_CALLBACK&&fault<=STALE_NAME)||fault==MUTATE_ZERO){
        reject();player();assert(!received);assert(!G_Cod1TouchThreadCurrent(&ref,ref.generation));return;
    }
    player();
    if(fault==REUSE_TOUCH){assert(reused&&!received&&!memcmp(e,&after,sizeof(after)));return;}
    assert(received==(!(f&8)&&fault!=ALTERED_PLAYER&&fault!=SPECTATOR));
    if(fault==NORMAL){
        printf("case %d %d %d %d %u %d %.9g %.9g %d\n",f,params,binds,links,(unsigned)e->r.contents,
            received,e->wait,e->random,notices);
        ++total;
    }
}
int main(void){
    setvbuf(stdout,NULL,_IONBF,0);dllEntry(engine);
    model_count=32;header_bytes=COD1_BSP_HEADER_SIZE;
    for(int f=0;f<32;f++)for(int p=0;p<10;p++)exercise(f,p,NORMAL);
    for(int x=1;x<LIMIT;x++){
        printf("guard %d\n",x);
        exercise(x==ORDINARY?0:2,0,x);
    }
    printf("PASS registered=%d guard=%d\n",total,LIMIT-1);return 0;
}
