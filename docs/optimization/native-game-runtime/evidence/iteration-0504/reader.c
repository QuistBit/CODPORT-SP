#include <assert.h>
#include <stdio.h>
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_campaign_api47.h"
#include "cod1_gsc/gsc_session.h"
level_locals_t level;
vmCvar_t g_gametype;
static int world=1,retire=0,visits;
uint64_t G_Cod1EntityMapEpoch(void){return 21;}
qboolean G_Cod1MapEntities(void){return world?qtrue:qfalse;}
int G_Cod1EntityCollectionReady(uint64_t e,int n){return world&&e==21&&n==240;}
int G_Cod1GscFeature47(c1cp47Feature feature){abort();return 0;}
#include "node.inc"
static int TrainingRigNodePosition(const Cod1NodeRecord*r,float v[3]){abort();return 0;}
static int TrainingGraphOrigin(const Cod1NodeRecord*r,float v[3]){abort();return 0;}
static unsigned char sessionData;
static GscSession*session=(GscSession*)&sessionData;
GscNodeScriptRef gsc_session_node_script_lookup(GscSession*s,uint64_t i,const char*n){abort();return (GscNodeScriptRef){0};}
int gsc_session_node_script_current(GscSession*s,uint64_t i,GscNodeScriptRef r){abort();return 0;}
int gsc_session_snapshot(const GscSession*s,GscSessionSnapshot*out){abort();return 0;}
int gsc_session_node_script_map_matches(GscSession*s,uint64_t id,const GscMapExecutionCertificate*c){
 assert(c&&s==session&&id==11&&c->receipt==51&&c->current(c->receipt));
 if(retire)world=0;return 1;
}
static void field(const char*k,const char*v){
 int i=level.numSpawnVars++;
 const char*items[]={k,v};
 for(int j=0;j<2;j++){
    size_t n=strlen(items[j])+1;
    assert(level.numSpawnVarChars+n<sizeof(level.spawnVarChars));
    char*p=level.spawnVarChars+level.numSpawnVarChars;
    memcpy(p,items[j],n);level.spawnVars[i][j]=p;level.numSpawnVarChars+=(int)n;
 }
}
static void row(const char*v,int special){
 level.numSpawnVars=level.numSpawnVarChars=0;
 field("classname","node_pathnode");field("origin","1 2 3");
 if(special==2)field("radius","4");
 if(v)field(special==1?"RADIUS":"radius",v);
 assert(Cod1NodeRegistryIntake());
}
static int current(void*u){
 assert(u==session);if(++visits==2&&retire)world=0;return 1;
}
static unsigned bits(float v){unsigned b;memcpy(&b,&v,4);return b;}
static unsigned expected[1000];
int main(void){
 level.spawning=qtrue;level.time=17050;level.num_entities=240;
 g_gametype.integer=GT_SINGLE_PLAYER;
 cod1NodeOwnerEpoch=21;cod1NodeEpoch=51;cod1NodeConsume=1;
 FILE*f=fopen("radii.bin","rb");assert(f);
 for(int i=0;i<828;i++){
    char value[64];assert(fread(value,1,64,f)==64&&fread(expected+i,4,1,f)==1);
    row(value,0);assert(!cod1NodeInvalid&&cod1NodeCount==i+1);
 }
 assert(fgetc(f)==EOF);fclose(f);
 const char*extra[]={NULL,"","4","408.167664","9","9","-2.125","12abc","e9","2D3"," +3.25 ","1e-45","-0","0x1b","-1.1e2"};
 f=fopen("control.bin","rb");assert(f);
 for(int i=0;i<15;i++){
    assert(fread(expected+i+828,4,1,f)==1);
    row(extra[i],i==4?1:i==5?2:0);assert(!cod1NodeInvalid);
 }
 assert(fgetc(f)==EOF);fclose(f);
 assert(cod1NodeCount==843);
 level.spawning=qfalse;cod1NodeReady=1;
 assert(Cod1NodeAvailable());
 C1NPPrepared*p=G_Cod1NodePreparedBuild(session,11);
 assert(p&&p->count==843);
 const GscNodeQueryHost*hosts[]={G_Cod1NodeQueryHost(),G_Cod1NodeRadiusQueryHost()};
 assert(hosts[0]==hosts[1]);
 GscNodeRef ref={0};ref.epoch=51;ref.generation=1;
 for(unsigned i=0;i<843;i++){
    unsigned got;
    memcpy(&got,p->records+116*i+0x48,4);
    assert(got==expected[i]&&bits(cod1Nodes[i].radius)==got);
    ref.index=i;
    for(int h=0;h<2;h++){
        GscNodeFieldValue value={0};visits=0;
        assert(hosts[h]->read(NULL,&ref,"radius",17050,&value,NULL,0,current,session));
        assert(value.kind==GSC_NODE_VALUE_FLOAT&&bits(value.number)==got&&visits==2);
    }
 }
 G_Cod1NodePreparedFree(p);
 GscNodeFieldValue value,guard;
 memset(&guard,0xcc,sizeof(guard));memcpy(&value,&guard,sizeof(guard));
 retire=1;visits=0;
 assert(!hosts[0]->read(NULL,&ref,"radius",17050,&value,NULL,0,current,session));
 assert(visits==2&&!world&&!memcmp(&guard,&value,sizeof(guard)));world=1;
 assert(!G_Cod1NodePreparedBuild(session,11)&&!world&&!cod1NodeBusy);world=1;retire=0;
 ++ref.generation;
 assert(!hosts[1]->read(NULL,&ref,"radius",17050,&value,NULL,0,current,session));
 assert(!memcmp(&guard,&value,sizeof(guard)));
 level.spawning=qtrue;row("1e99",0);
 assert(cod1NodeInvalid&&cod1NodeCount==843);
 puts("original=828 controls=15 reads=1686 prepared=843 stale=3 overflow=1");return 0;
}
