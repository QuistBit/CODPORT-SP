#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include "g_cod1_campaign_config47.h"
#include "g_cod1_campaign_lane47.h"
#define MAX_QPATH 64
#define MAX_CVAR_VALUE_STRING 256
#define C1DT45_READ_CAPACITY 512
#define GT_SINGLE_PLAYER 2
typedef struct {int state;} GscSession;
static GscSession initial,other,*gscTestSession=&initial;
static int gscTestPreparingEarly=1,gscTestEntityMode=43,gscTestStopRequested,gscTestBusy=1,gscVehicleFramesSelected;
static uint64_t gscTestMapEpoch=17,gscTestId=9,cod1EntityEpoch=17;
static int cod1EntityReady,cod1EntityActive=1,owner=1,world=1,selection,redirect;
static struct { int spawning,restarted,time,num_entities; } level={1,0,500,130};
static struct { int integer; } g_gametype={GT_SINGLE_PLAYER};
static struct { int selected; } gscTestTurret;
static int G_Cod1MapEntities(void){return world;}
static uint64_t G_Cod1EntityMapEpoch(void){return cod1EntityEpoch;}
static int GscCampaignProgramCurrent(uint64_t e){return e==cod1EntityEpoch&&owner;}
static const char*live_map,*live_root;
static int opt[C1CP47_K_COUNT],graph;
static void GscConfigString47(unsigned k,char*out,int cap){
 const char*s=k==C1CP47_K_MAP?live_map:live_root;
 assert((size_t)cap>strlen(s));strcpy(out,s);
}
static int G_Cod1GscFeature47(unsigned k){return opt[k];}
static int GscConfigInteger47(unsigned k){return opt[k];}
static int GscTestGraphClientOptions(void){return graph;}
#include "parts.inc"
static int GscTestSelectScriptDamage(GscSession*s){
 assert(s==&initial);++selection;
 if(redirect==1)gscTestSession=&other;
 if(redirect==2)++level.time;
 if(redirect==3)DamageTableReset();
 if(redirect==4)gscVehicleFramesSelected=0;
 if(redirect==5)owner=0;
 if(redirect==6)cod1EntityReady=1;
 return redirect!=7;
}
static void capture(c1cp47Profile id,const char*map,const char*root){
 char*s;
 memset(&gscTestEarlyProgram,0,sizeof(gscTestEarlyProgram));
 gscTestEarlyProgram.attempted=1;gscTestEarlyProgram.epoch=17;
 gscTestEarlyProgram.receipt=31;
 for(unsigned i=0;i<sizeof(gscEarlyKeys)/sizeof(gscEarlyKeys[0]);i++){
    unsigned k=gscEarlyKeys[i];
    s=gscTestEarlyProgram.values[i];
    if(k==C1CP47_K_MAP)strcpy(s,map);
    else if(k==C1CP47_K_ROOT)strcpy(s,root);
    else if(k<C1CP47_F_COUNT){
        int value;assert(C1CP47_ExpectedFeature(id,k,&value));
        sprintf(s,"%d",value);
    }
 }
}
static void checked_options(unsigned*comparisons){
 for(int i=0;i<4;i++)for(int j=0;j<4;j++){
    live_map=i==3?"test_scene":c1cp47Routes[i].map;
    live_root=j==3?"maps/test_scene.gsc":c1cp47Routes[j].root;
    for(int p=0;p<3;p++){
        memset(opt,0,sizeof(opt));
        for(unsigned k=0;k<C1CP47_F_COUNT;k++)assert(C1CP47_ExpectedFeature(c1cp47Routes[p].profile,k,opt+k));
        for(int variant=-1;variant<C1CP47_K_COUNT;variant++){
            if(variant>=0)opt[variant]^=1;
            for(graph=0;graph<=1;graph++)for(gscTestStopRequested=0;gscTestStopRequested<=1;gscTestStopRequested++){
                assert(OldBriefing()==GscTestBriefingSelection());
                assert(OldOptions()==GscTestClientStartupOptions());++*comparisons;
            }
            if(variant>=0)opt[variant]^=1;
        }
    }
 }
 gscTestStopRequested=0;
}
int main(void){
 unsigned checks=0;
 checked_options(&checks);
 for(unsigned i=0;i<3;i++){
    const c1cp47Route*r=&c1cp47Routes[i];capture(r->profile,r->map,r->root);
    gscTestTurret.selected=i==0;
    assert(GscProgramMapActors(r->root)==(i==2));
 }
 gscTestTurret.selected=0;
 const char*path="maps/test_scene.gsc";
 capture(c1cp47Routes[2].profile,"test_scene",path);
 assert(GscProgramMapActors(path)==1);
 assert(GscProgramMapActors("maps/other.gsc")==-1);
 assert(!C1CP47_ProgramPair("..","maps/...gsc")&&!C1CP47_ProgramPair("m","maps/mx.gsc"));
 assert(!C1CP47_ProgramPair("","maps/.gsc")&&!C1CP47_ProgramPair("ab","maps/ab.gsc.zz"));
 assert(!C1CP47_ProgramPair("A","maps/a.gsc")&&!C1CP47_ProgramPair("ab","maps/a.gsc"));
 unsigned required[]={C1CP47_F_GRAPH_STARTUP,C1CP47_F_BSP_CONSTRUCT,C1CP47_F_CLIENT_STARTUP,C1CP47_F_ENABLE,
    C1CP47_F_MODE,C1CP47_F_ACTOR_PREFIX,C1CP47_F_AI_ARRAYS,C1CP47_F_DELETE};
 for(unsigned k=0;k<8;k++){
    char*v=(char*)GscProgramOption(required[k]);char old=*v;*v='0';assert(!GscProgramMapActors(path));*v=old;
 }
 strcpy(gscTestEarlyProgram.declarationTrees,"auto");assert(!GscProgramMapActors(path));gscTestEarlyProgram.declarationTrees[0]=0;
 gscTestTurret.selected=1;assert(!GscProgramMapActors(path));gscTestTurret.selected=0;
 ++cod1EntityEpoch;assert(GscProgramMapActors(path)<0);--cod1EntityEpoch;
 gscTestEarlyProgram.cancelled=1;assert(GscProgramMapActors(path)<0);gscTestEarlyProgram.cancelled=0;
 owner=0;assert(GscProgramMapActors(path)<0);owner=1;
 assert(!GscProgramSelectDamage()&&!selection);
 gscVehicleFramesSelected=1;
 assert(!GscProgramSelectDamage()&&!selection);
 cod1DamageTable.epoch=17;cod1DamageTable.loaded=1;
 assert(G_Cod1DamageTablePrepared(17)&&!G_Cod1DamageTableCurrent(17));
 world=0;assert(!GscProgramSelectDamage()&&!selection);world=1;
 assert(GscProgramSelectDamage()&&selection==1);
 for(redirect=1;redirect<=7;redirect++){
    assert(!GscProgramSelectDamage()&&selection==1+redirect);
    gscTestSession=&initial;level.time=500;owner=1;cod1EntityReady=0;
    gscVehicleFramesSelected=1;cod1DamageTable.epoch=17;cod1DamageTable.loaded=1;
 }
 level.spawning=0;cod1EntityReady=1;
 assert(!G_Cod1DamageTablePrepared(17)&&G_Cod1DamageTableCurrent(17));
 assert(!GscProgramSelectDamage()&&selection==8);
 printf("options=%u profiles=3 independent=1 missing=8 redirect=7 phases=2\n",checks);
 return 0;
}
