/* Include the actual owner and generation checks. Control the surrounding
 * callbacks and the inputs to the frame, never the owner's result. */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <io.h>
#include <fcntl.h>
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_player_lifetime.h"
#define CHECK(c) do{if(!(c)){fprintf(stderr,"check failed line %d: %s\n",__LINE__,#c);exit(1);}}while(0)
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
gclient_t g_clients[MAX_CLIENTS];
vmCvar_t g_gametype;
static uint64_t cod1EntityEpoch=13;
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES];
static int cod1EntityActive=1;
#include "support.inc"
qboolean G_Cod1MapEntities(void){return qtrue;}
int G_Cod1EntityStorageProtected(const void *p,size_t n){abort();return 1;}
int G_Cod1StartupPlayerPath(const GscEntityRef *q,cod1PlayerLifetime_t *r){abort();return 0;}
#include "g_cod1_player_lifetime.inc"
static GscEntityRef ref;
static gentity_t *human=g_entities;
static C1PlayerLife *life=cod1PlayerLife;
static void spawn(int constructor){
    C1PlayerLinkRead denied;
    GscEntityRef old={0};
    old.epoch=cod1EntityEpoch;
    old.generation=cod1EntityGeneration[0];
    uint64_t token=Cod1PlayerLifeBegin(human);
    CHECK(token);
    Cod1PlayerLifeExpectBirth(human,token);
    G_Cod1PlayerLifetimeBeforeBirth(human,&old);
    ++cod1EntityGeneration[0];
    human->inuse=qtrue;
    G_Cod1PlayerLifetimeAfterBirth(human);
    human->client=g_clients;
    g_clients[0].pers.connected=CON_CONNECTED;
    human->r.linked=qtrue;human->s.eType=ET_PLAYER;human->health=100;
    Cod1PlayerLifeBind(human,token);
    CHECK(Cod1PlayerLifeSpawnEntered(human)==token);
    CHECK(G_Cod1EntityCapture(human,&ref));
    Cod1LinkPlayerSpawn(human,token);
    CHECK(!life->link.revision);
    g_clients[0].ps.persistant[PERS_SPAWN_COUNT]++;
    Cod1LinkPlayerSpawn(human,token+1);
    CHECK(!life->link.revision);
    if(constructor)Cod1LinkPlayerSpawn(human,token);
    CHECK(life->link.revision==(uint64_t)constructor);
    G_Cod1PlayerLifetimeActivity(human);
    CHECK(!Cod1LinkPlayerRead(&ref,&denied));
    Cod1PlayerLifeSpawnReturned(human,token);
    CHECK(!Cod1LinkPlayerRead(&ref,&denied));
    Cod1PlayerLifeComplete(human,token);
    CHECK(Cod1PlayerLifeCompleted(&ref)==life);
    CHECK(Cod1LinkPlayerRead(&ref,&denied)==constructor);
}
static double peak;
static void compare(const float *a,const float *b){
    for(int k=0;k<3;k++){
        double x=fabs((double)a[k]-b[k]);
        CHECK(isfinite(x)&&x<0.00025);
        if(peak<x)peak=x;
    }
}
typedef struct {
    float linked,h,a,b,after,input,tail,update,height;
    float world[12],position[3],previous[3],scale[3],accumulated[3];
} sample_t;
static void replay(void){
    int writes=0,unlinks=0;
    for(int n=0;n<12;n++){
        sample_t row;
        C1PlayerLinkRead read;
        int sample=-1;
        CHECK(sizeof(row)==132 && fread(&row,sizeof(row),1,stdin)==1);
        CHECK(Cod1LinkPlayerRead(&ref,&read));
        if(n==10){
            float scale[3]={.25f,.5f,-.75f};
            CHECK(Cod1LinkPlayerScale(&read,scale));
            CHECK(!Cod1LinkPlayerScale(&read,NULL));
        }
        G_Cod1PlayerLifetimeActivity(human);
        int input=Cod1LinkInputMode((int)row.a,(int)row.b,(int)row.h,(int)row.linked);
        int tail=Cod1LinkTailMode(input,(int)row.a,(int)row.b,(int)row.after,(int)row.linked,&sample);
        CHECK(row.input==input && row.tail==tail && sample==row.update);
        CHECK(!Cod1LinkPlayerCurrent(&read));
        CHECK(Cod1LinkPlayerRead(&ref,&read));
        if(sample){
            float position[3];
            CHECK(Cod1LinkPlayerApply(&read,row.world,row.height,position));
            CHECK(!Cod1LinkPlayerApply(&read,row.world,row.height,position));
            compare(position,row.position);
            ++writes;
        }
        compare(life->link.previous,row.previous);
        compare(life->link.scale,row.scale);
        compare(life->link.accumulated,row.accumulated);
        if(n==7||n==10||n==11){
            CHECK(Cod1LinkTailMode(tail,0,0,100,0,&sample)==(n==7?4:0)&&!sample);
            ++unlinks;
        }
    }
    CHECK(fgetc(stdin)==EOF && writes==7 && unlinks==3);
    printf("tail=12 applied=%d unlinks=%d peak=%.12g\n",writes,unlinks,peak);
}
static void controls(void){
    C1PlayerLinkRead read;
    float zero[3]={0},value[3]={NAN,1,1},invalid[12]={NAN},out[3]={1,2,3};
    CHECK(Cod1LinkPlayerRead(&ref,&read));
    CHECK(!Cod1LinkPlayerApply(&read,invalid,60,out) && out[0]==1 && out[1]==2 && out[2]==3);
    CHECK(!Cod1LinkPlayerScale(&read,value));
    CHECK(Cod1LinkPlayerScale(&read,NULL));
    compare(life->link.scale,zero);
    CHECK(Cod1LinkPlayerRead(&ref,&read));
    level.time+=50;
    CHECK(!Cod1LinkPlayerScale(&read,NULL));
    CHECK(Cod1LinkPlayerRead(&ref,&read));
    level.framenum++;
    CHECK(!Cod1LinkPlayerCurrent(&read));
    CHECK(Cod1LinkPlayerRead(&ref,&read));
    spawn(1);
    CHECK(!Cod1LinkPlayerScale(&read,value));
    CHECK(!Cod1LinkPlayerCurrent(&read));
    compare(life->link.scale,zero);
    compare(life->link.previous,zero);
    compare(life->link.accumulated,zero);
    CHECK(G_Cod1PlayerLifetimePrivate(&life->link,sizeof(life->link)));
    CHECK(Cod1LinkPlayerRead(&ref,&read));
    human->client=g_clients+1;
    CHECK(!Cod1LinkPlayerCurrent(&read));
    human->client=g_clients;
    CHECK(!Cod1LinkPlayerRead(&ref,&read));
    spawn(0);
    spawn(1);
    CHECK(Cod1LinkPlayerRead(&ref,&read));
    G_Cod1PlayerLifetimeMapReset();
    CHECK(!Cod1LinkPlayerCurrent(&read));
    CHECK(!life->link.revision);
    printf("constructor=guarded activity=expired frame=expired reuse=reset client=retired map=reset private_bytes=%u\n",(unsigned)sizeof(life->link));
}
int main(void){
    _setmode(_fileno(stdin),_O_BINARY);
    level.num_entities=MAX_CLIENTS;level.maxclients=1;level.clients=g_clients;
    level.time=150;level.framenum=3;
    g_gametype.integer=GT_SINGLE_PLAYER;
    spawn(1);
    replay();
    controls();
    return 0;
}
