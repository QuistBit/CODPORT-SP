/* Admission diagnostic: unmodified GAME-private lifetime implementation.
 * Entity/client layouts, allocation capture, map domain and constants below
 * are authored leaves. This does not execute ClientBegin, GAME VM or audio.
 * Private issuance follows the production ClientBegin call order; it cannot
 * prove the real outer lifecycle hooks executed on a user's machine. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define COD1_GSC_TEST_WIP 1
#include "q_shared.h"
#include "bg_public.h"
#include "g_public.h"
#include "bg_cod1_shock_source.h"
#include "cod1_gsc/gsc_session.h"
enum {CON_CONNECTED=1};
typedef struct {struct {int persistant[1],aiChar,pm_type;}ps;
 struct {int connected;}pers;struct {int sessionTeam;}sess;}gclient_t;
typedef struct {gclient_t*client;struct {int svFlags,linked,eventTime,contents;}r;
 struct {int eType,clientNum;}s;int aiCharacter,aiAttributes,aiInactive,health;
 void*AIScript_AlertEntity;const char*aiName;int freeAfterEvent,eventTime;}gentity_t;
static gentity_t g_entities[MAX_GENTITIES];static gclient_t g_clients[MAX_CLIENTS];
static struct {gclient_t*clients;int maxclients,spawning,restarted,time;}level;
static struct {int integer;}g_gametype;
#include "g_cod1_player_lifetime.h"
static uint64_t mapEpoch=7;static unsigned generations[MAX_GENTITIES];
static int live[MAX_GENTITIES],mapReady=1,protectedOutput;
static int G_Cod1MapEntities(void){return mapReady;}
static uint64_t G_Cod1EntityMapEpoch(void){return mapEpoch;}
static int G_Cod1EntityStorageProtected(const void*p,size_t n){(void)p;(void)n;return protectedOutput;}
static int G_Cod1EntityCapture(const gentity_t*e,GscEntityRef*out){uintptr_t p=(uintptr_t)e,b=(uintptr_t)g_entities;size_t off;unsigned slot;
 if(!out||p<b||(off=(size_t)(p-b))>=sizeof(g_entities)||off%sizeof(gentity_t))return 0;
 slot=(unsigned)(off/sizeof(gentity_t));if(!mapEpoch||!live[slot]||!generations[slot])return 0;
 *out=(GscEntityRef){mapEpoch,slot,generations[slot]};return 1;
}
static int G_Cod1EntitySameAllocation(const GscEntityRef*q){GscEntityRef now;
 return q&&q->slot<MAX_GENTITIES&&G_Cod1EntityCapture(g_entities+q->slot,&now)&&
 q->epoch==now.epoch&&q->slot==now.slot&&q->generation==now.generation;
}
/* Unexercised startup-event path refuses. It is not a fabricated path grant. */
int G_Cod1StartupPlayerPath(const GscEntityRef*q,cod1PlayerLifetime_t*out){(void)q;(void)out;return 0;}
#include "g_cod1_player_lifetime.inc"
static void domain(void){level.clients=g_clients;level.maxclients=MAX_CLIENTS;
 level.spawning=level.restarted=0;level.time=100;g_gametype.integer=GT_SINGLE_PLAYER;
 mapReady=1;protectedOutput=0;}
static GscEntityRef issue(int stop){gentity_t*e=g_entities;GscEntityRef previous,current;uint64_t token,spawn;
 domain();token=Cod1PlayerLifeBegin(e);assert(token);Cod1PlayerLifeExpectBirth(e,token);
 if(!G_Cod1EntityCapture(e,&previous))previous=(GscEntityRef){mapEpoch,0,0};
 G_Cod1PlayerLifetimeBeforeBirth(e,&previous);assert(cod1PlayerLife[0].in_birth);
 memset(e,0,sizeof(*e));live[0]=1;generations[0]++;G_Cod1PlayerLifetimeAfterBirth(e);
 e->client=g_clients;Cod1PlayerLifeBind(e,token);assert(cod1PlayerLife[0].bound);
 e->client->pers.connected=CON_CONNECTED;e->client->sess.sessionTeam=0;
 e->client->ps.pm_type=PM_NORMAL;e->client->ps.aiChar=0;e->health=100;
 e->r.linked=1;e->s.eType=ET_PLAYER;e->aiName="player";
 assert(G_Cod1EntityCapture(e,&current));if(stop==1)return current;
 spawn=Cod1PlayerLifeSpawnEntered(e);assert(spawn==token);e->client->ps.persistant[PERS_SPAWN_COUNT]++;
 Cod1PlayerLifeSpawnReturned(e,spawn);assert(cod1PlayerLife[0].spawn_returned);
 if(stop==2)return current;Cod1PlayerLifeComplete(e,token);assert(cod1PlayerLife[0].receipt.completion);
 return current;
}
static void poison(cod1PlayerLifetime_t*q){memset(q,0xa5,sizeof(*q));}
static void untouched(const cod1PlayerLifetime_t*q){unsigned i;for(i=0;i<sizeof(*q);i++)assert(((const unsigned char*)q)[i]==0xa5);}

typedef struct {
    GscSession *session;
    uint64_t id, map_epoch, incarnation, call_highwater, revision;
    int owned, marker_ready, failed, mode;
    char names[MAX_COD1_SCRIPT_SHELLSHOCK][128];
    char published[MAX_COD1_SCRIPT_SHELLSHOCK][128];
} GscTestShellshockScene;
static GscTestShellshockScene gscTestShellshock;
static GscSession*gscTestSession=(GscSession*)(uintptr_t)1;static uint64_t gscTestId=9;
static int gscTestEntityMode=43,gscTestCompleted,gscTestStopRequested,gscTestBusy,gscTestShellshockBusy,closed=1;
static GscSessionSnapshot sessionSnapshot;
static struct {int integer;}g_debugMove;
static char storage[MAX_CONFIGSTRINGS][MAX_STRING_CHARS];static int trapFault,nested;
static GscPlayerNativeRequest*playerInput;
int gsc_session_snapshot(const GscSession*s,GscSessionSnapshot*out){if(s!=gscTestSession||!out)return 0;*out=sessionSnapshot;return 1;}
static int G_Cod1NativeSoundFrameClosed(void){return closed;}
static void strcopy(char*out,const char*text,size_t cap){assert(cap);snprintf(out,cap,"%s",text);}
#define Q_strncpyz strcopy
#define Q_stricmp _stricmp
#define Com_sprintf snprintf
#define G_Printf(...) ((void)0)
static void GscTestError(char*out,size_t cap,const char*text){if(out&&cap)strcopy(out,text,cap);}
static void trap_GetConfigstring(int index,char*out,int cap){assert(index>=0&&index<MAX_CONFIGSTRINGS);strcopy(out,storage[index],cap);}
static int current(void*ctx){(void)ctx;return 1;}
int G_Cod1PlayerShellshock(const GscPlayerNativeRequest*,GscPlayerNativeResult*,char*,size_t,int(*)(void*),void*);
static void trap_SetConfigstring(int index,const char*text){int mode=trapFault;trapFault=0;strcopy(storage[index],text,sizeof(storage[index]));if(mode==1){GscPlayerNativeRequest q=*playerInput;GscPlayerNativeResult result;char error[128];q.number=.75f;nested=G_Cod1PlayerShellshock(&q,&result,error,sizeof(error),current,NULL);}if(mode==2)G_Cod1PlayerLifetimeRetire(g_entities);}

int G_Cod1PlayerShellshock(const GscPlayerNativeRequest*,GscPlayerNativeResult*,char*,size_t,int(*)(void*),void*);

static int GscTestShellshockIdentity(const GscTestShellshockScene *lease) {
    return lease && lease->owned && lease->incarnation &&
        lease->incarnation!=UINT64_MAX && gscTestShellshock.owned &&
        lease->incarnation==gscTestShellshock.incarnation && lease->id &&
        lease->id==gscTestShellshock.id && lease->map_epoch &&
        lease->map_epoch==gscTestShellshock.map_epoch &&
        lease->map_epoch==G_Cod1EntityMapEpoch();
}

static int GscTestShellshockCurrent(const GscTestShellshockScene *lease) {
    GscSessionSnapshot snapshot;
    return GscTestShellshockIdentity(lease) && !gscTestShellshock.failed &&
        lease->session && lease->session==gscTestShellshock.session &&
        lease->session==gscTestSession && lease->id==gscTestId &&
        (lease->mode==24 || lease->mode==25 || (lease->mode==26 || lease->mode==27 || (lease->mode==28 || (lease->mode==29 || (lease->mode==30 || (lease->mode==31 || (lease->mode==32 || (lease->mode==33 || (lease->mode==34 || lease->mode==35 || lease->mode==36 || lease->mode==37 || lease->mode==38 || lease->mode==39 || (lease->mode==40||(lease->mode==41||(lease->mode==42||lease->mode==43)))))))))))) && gscTestEntityMode==lease->mode &&
        !gscTestCompleted && !gscTestStopRequested && !level.restarted &&
        G_Cod1MapEntities() && g_gametype.integer==GT_SINGLE_PLAYER &&
        gsc_session_snapshot(lease->session,&snapshot) &&
        snapshot.session_id==lease->id && !snapshot.error[0] &&
        (snapshot.state==GSC_SESSION_PREPARED || snapshot.state==GSC_SESSION_RUNNING);
}

static int GscTestShellshockMarkerText(const GscTestShellshockScene *lease,
    char out[55]) {
    if(!lease || !lease->id || !lease->map_epoch || !lease->incarnation) return 0;
    memcpy(out,"c1s 1 ",6);CQ_WriteHex(out+6,16,lease->id);
    CQ_WriteHex(out+22,16,lease->map_epoch);CQ_WriteHex(out+38,16,lease->incarnation);
    out[54]=0;return 1;
}

#include "gsc_host/g_cod1_shock_source.inc"
int G_Cod1PlayerShellshock(const GscPlayerNativeRequest *input,GscPlayerNativeResult *out,
    char *error,size_t cap,int (*current)(void *),void *ctx){
    GscPlayerNativeRequest q=*input;
    GscTestShellshockScene scene=gscTestShellshock;
    char actual[MAX_STRING_CHARS],packet[96];int i,index=0,ms=0,now=level.time;
    double rounded;gentity_t *player;cod1PlayerLifetime_t life;uint64_t serial;SXGSelection selected;char bank[49],sceneText[55];
    if(!G_Cod1PlayerLifetimeRead(&q.player,&life)||sxGSerial>=UINT64_MAX-1)goto failed;
    SXG_Retire();serial=sxGSerial;memset(&selected,0,sizeof(selected));
    if(!current||q.player.slot>=level.maxclients||!G_Cod1EntitySameAllocation(&q.player)||
       !GscTestShellshockCurrent(&scene)||gscTestShellshockBusy)goto failed;
    player=g_entities+q.player.slot;
    if(!player->client||player->client!=level.clients+q.player.slot||
       player->client->pers.connected!=CON_CONNECTED)goto failed;
    if(q.kind==GSC_PLAYER_SHELLSHOCK){
        for(i=1;i<MAX_COD1_SCRIPT_SHELLSHOCK;i++){
            trap_GetConfigstring(CS_COD1_SCRIPT_SHELLSHOCK+i,actual,sizeof(actual));
            if(scene.names[i][0]&&!Q_stricmp(actual,q.weapon)&&!strcmp(actual,scene.names[i])){index=i;break;}
        }
        if(!index){GscTestError(error,cap,"shellshock effect was not precached");return 0;}
        /* Retail stores the product as float before x87 fistp with a positive
         * 2^-30 bias. For this bounded range this resolves exact half ties up. */
        rounded=floor((double)(float)(q.number*1000.0f)+0.5);
        if(!(rounded>=0 && rounded<=60000)){GscTestError(error,cap,"shellshock duration outside 0..60000 milliseconds");return 0;}
        ms=(int)rounded;
    }else if(q.kind!=GSC_PLAYER_STOP_SHELLSHOCK)goto failed;
    if(current(ctx)!=1||!GscTestShellshockCurrent(&scene)||level.time!=now||
       scene.revision!=gscTestShellshock.revision||!G_Cod1EntitySameAllocation(&q.player)||
       memcmp(&q,input,sizeof(q)))goto failed;
    if(index)Com_sprintf(packet,sizeof(packet),"p1 %016llx %u %u %d %d %d",(unsigned long long)serial,q.player.slot,q.player.generation,index,now,ms);
    else packet[0]=0;
    if(serial!=sxGSerial||!G_Cod1PlayerLifetimeSameCompleted(&life))goto failed;
    if(index){
        memset(bank,0,sizeof(bank));trap_GetConfigstring(CS_SOUNDS,bank,sizeof(bank));
        if(serial!=sxGSerial||!GscTestShellshockMarkerText(&scene,sceneText))goto failed;
        selected.source.resource.version=C1SW_VERSION;selected.source.resource.bytes=sizeof(c1swRequest_t);selected.source.resource.result_bytes=sizeof(c1swResource_t);selected.source.resource.index=index;
        Q_strncpyz(selected.source.resource.bank,bank,sizeof(selected.source.resource.bank));Q_strncpyz(selected.source.resource.scene,sceneText,sizeof(selected.source.resource.scene));Q_strncpyz(selected.source.resource.name,scene.names[index],sizeof(selected.source.resource.name));Q_strncpyz(selected.source.record,packet,sizeof(selected.source.record));selected.source.spawn_count=life.spawn_count;
        if(!C1SX_SourceValid(&selected.source))goto failed;
    }
    if(serial!=sxGSerial||current(ctx)!=1||serial!=sxGSerial||!G_Cod1PlayerLifetimeSameCompleted(&life)||level.time!=now||!GscTestShellshockCurrent(&scene)||memcmp(input,&q,sizeof(q)))goto failed;
    trap_SetConfigstring(CS_COD1_PLAYER_SHOCK,packet);
    trap_GetConfigstring(CS_COD1_PLAYER_SHOCK,actual,sizeof(actual));
    if(serial!=sxGSerial||!G_Cod1EntitySameAllocation(&q.player)||strcmp(actual,packet)||!G_Cod1PlayerLifetimeSameCompleted(&life)||!GscTestShellshockCurrent(&scene)||level.time!=now||memcmp(input,&q,sizeof(q)))goto failed;
    if(index){selected.active=1;selected.player=life;selected.session=scene.session;selected.id=scene.id;selected.map=scene.map_epoch;selected.incarnation=scene.incarnation;sxGSelection=selected;}
    memset(out,0,sizeof(*out));
    if(g_debugMove.integer>1)G_Printf("[shellshock GAME] player=%u effect=%d start=%d duration=%d\n",q.player.slot,index,index?now:0,ms);
    return 1;
failed:
    GscTestError(error,cap,"shellshock requires the current player and effect table");return 0;
}

static GscPlayerNativeRequest setup_request(void){GscPlayerNativeRequest q;GscEntityRef ref=issue(0);char bank[49];memset(&q,0,sizeof(q));q.player=ref;q.kind=GSC_PLAYER_SHELLSHOCK;q.number=.5f;strcpy(q.weapon,"test");memset(&sessionSnapshot,0,sizeof(sessionSnapshot));sessionSnapshot.session_id=gscTestId;sessionSnapshot.state=GSC_SESSION_RUNNING;sessionSnapshot.has_runtime=1;sessionSnapshot.origin_host_ms=50;sessionSnapshot.last_host_ms=level.time;sessionSnapshot.logical_ms=level.time-50;
 memset(&gscTestShellshock,0,sizeof(gscTestShellshock));gscTestShellshock.session=gscTestSession;gscTestShellshock.id=gscTestId;gscTestShellshock.map_epoch=mapEpoch;gscTestShellshock.incarnation=3;gscTestShellshock.mode=43;gscTestShellshock.owned=1;strcpy(gscTestShellshock.names[1],"test");strcpy(storage[CS_COD1_SCRIPT_SHELLSHOCK+1],"test");C1NS_Marker(bank,mapEpoch,7,9);strcpy(storage[CS_SOUNDS],bank);closed=1;gscTestBusy=0;trapFault=nested=0;return q;}
static int publish(GscPlayerNativeRequest*q){GscPlayerNativeResult out;char error[128];playerInput=q;return G_Cod1PlayerShellshock(q,&out,error,sizeof(error),current,NULL);}
int main(void){GscPlayerNativeRequest q;SXGSelection old;int groups=0;
 q=setup_request();assert(publish(&q)&&sxGSelection.active&&G_Cod1ShockSourceCurrent(&sxGSelection.source,sizeof(c1sxSource_t)));++groups;
 old=sxGSelection;G_Cod1PlayerLifetimeActivity(g_entities);g_entities[0].health=0;g_clients[0].ps.pm_type=PM_DEAD;g_entities[0].r.linked=0;assert(G_Cod1ShockSourceCurrent(&old.source,sizeof(old.source)));++groups;
 q.kind=GSC_PLAYER_STOP_SHELLSHOCK;assert(publish(&q)&&!sxGSelection.active&&!storage[CS_COD1_PLAYER_SHOCK][0]&&!G_Cod1ShockSourceCurrent(&old.source,sizeof(old.source)));++groups;
 q=setup_request();G_Cod1PlayerLifetimeRetire(g_entities);assert(!publish(&q));++groups;
 q=setup_request();assert(publish(&q));old=sxGSelection;(void)issue(0);assert(!G_Cod1ShockSourceCurrent(&old.source,sizeof(old.source)));++groups;
 q=setup_request();trapFault=1;assert(!publish(&q)&&nested&&sxGSelection.active);assert(G_Cod1ShockSourceCurrent(&sxGSelection.source,sizeof(c1sxSource_t))&&!strcmp(storage[CS_COD1_PLAYER_SHOCK],sxGSelection.source.record));++groups;
 q=setup_request();trapFault=2;assert(!publish(&q)&&!sxGSelection.active);++groups;
 q=setup_request();assert(publish(&q));old=sxGSelection;closed=0;assert(!G_Cod1ShockSourceCurrent(&old.source,sizeof(old.source)));closed=1;assert(G_Cod1ShockSourceCurrent(&old.source,sizeof(old.source)));++groups;
 sessionSnapshot.busy=1;assert(!G_Cod1ShockSourceCurrent(&old.source,sizeof(old.source)));sessionSnapshot.busy=0;sessionSnapshot.last_host_ms++;assert(!G_Cod1ShockSourceCurrent(&old.source,sizeof(old.source)));sessionSnapshot.last_host_ms--;assert(G_Cod1ShockSourceCurrent(&old.source,sizeof(old.source)));++groups;
 gscTestShellshock.incarnation++;assert(!G_Cod1ShockSourceCurrent(&old.source,sizeof(old.source)));++groups;
 q=setup_request();assert(publish(&q));old=sxGSelection;SXG_Retire();assert(!G_Cod1ShockSourceCurrent(&old.source,sizeof(old.source)));++groups;
 q=setup_request();sxGSerial=UINT64_MAX;assert(!publish(&q));++groups;
 assert(groups==12);printf("SHOCK_GAME groups=%d passed; actual publisher/private lifetime/scene identity/current query; authored Session/configstring/map/allocation and outer lifecycle leaves\n",groups);return 0;
}
