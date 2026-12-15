/* Test the actual pure selector independently of declaration admission.
 * No compiled Session exists at the instant those settings are read. */
#include "g_cod1_gsc_test.c"
#include <assert.h>
static void set_cfg(unsigned key,const char*value){
    unsigned i;
    for(i=0;i<sizeof(gscEarlyKeys)/sizeof(gscEarlyKeys[0]);i++)if(gscEarlyKeys[i]==key){
        assert(strlen(value)<sizeof(gscTestEarlyProgram.values[i]));
        strcpy(gscTestEarlyProgram.values[i],value);return;
    }
    abort();
}
int test_profiles(void){
    static const char *names[]={"alpha","road_03","winter","pathfinder"};
    static const unsigned opt[]={C1CP47_F_GRAPH_STARTUP,C1CP47_F_BSP_CONSTRUCT,
        C1CP47_F_CLIENT_STARTUP,C1CP47_F_ENABLE,C1CP47_F_MODE,C1CP47_F_ACTOR_PREFIX,
        C1CP47_F_AI_ARRAYS,C1CP47_F_DELETE};
    int count=0;unsigned i,j;
    char path[96];
    assert(!gscTestSession&&!gscTestId&&!gscTestPreparingEarly&&!gscTestEntityMode);
    for(i=0;i<sizeof(names)/sizeof(*names);i++){
        snprintf(path,sizeof(path),"maps/%s.gsc",names[i]);
        gscTestPreparingEarly=1;gscTestEntityMode=43;
        set_cfg(C1CP47_K_MAP,names[i]);set_cfg(C1CP47_K_ROOT,path);
        for(j=0;j<sizeof(opt)/sizeof(*opt);j++)
            set_cfg(opt[j],opt[j]==C1CP47_F_MODE?"43":"1");
        assert(GscProgramMapActorProfile(path)==1);count++;
        assert(GscProgramMapActors(path)==-1);count++; /* no actual declaration owner */
        assert(GscProgramMapActorProfile("maps/beta.gsc")==-1);count++;
        set_cfg(C1CP47_K_MAP,"other");
        assert(GscProgramMapActorProfile(path)==-1);count++;
        set_cfg(C1CP47_K_MAP,names[i]);
        for(j=0;j<sizeof(opt)/sizeof(*opt);j++){
            set_cfg(opt[j],"0");assert(!GscProgramMapActorProfile(path));count++;
            set_cfg(opt[j],opt[j]==C1CP47_F_MODE?"43":"1");
        }
        gscTestEarlyProgram.declarationTrees[0]='x';
        assert(!GscProgramMapActorProfile(path));count++;
        gscTestEarlyProgram.declarationTrees[0]=0;
        gscTestTurret.selected=1;assert(!GscProgramMapActorProfile(path));count++;
        gscTestTurret.selected=0;
        gscTestPreparingEarly=0;assert(!GscProgramMapActorProfile(path));count++;
        gscTestPreparingEarly=1;
        for(int mode=40;mode<=47;mode++)if(mode!=43){
            gscTestEntityMode=mode;assert(!GscProgramMapActorProfile(path));count++;
        }
    }
    gscTestPreparingEarly=0;gscTestEntityMode=0;memset(&gscTestEarlyProgram,0,sizeof(gscTestEarlyProgram));
    return count;
}
/* Use the GAME callback with the actual calling Session and identifier. */
int call_prepare(GscSession*s,uint64_t id,const GscActorSpawnRequest*q,GscActorSpawnTicket*t,int*created,char*e,size_t size){
    assert(!gscTestSession&&!gscTestId);
    gscTestSession=s;gscTestId=id;
    int ok=GscActorFactoryPrepare(NULL,q,t,created,e,size);
    assert(gscTestSession==s&&gscTestId==id);
    gscTestSession=NULL;gscTestId=0;return ok;
}
