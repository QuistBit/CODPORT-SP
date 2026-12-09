/* Actual GAME allocation/collection/free + public Session VM.
 * One cold three-assignment GAME context cut, and actual map header prefix.
 * No private readiness flag/StateField/Task construction. Not a vehicle/BSP run. */
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_vehicle_nodes.h"
#include "gsc_host/g_cod1_campaign_config47.h"
#include "cod1_gsc/gsc_session.h"
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
void dllEntry(int(QDECL*)(int,...));
void G_RegisterCvars(void);
void component_map_prefix(void);
void component_node_intake(void);
static char node_text[]="{ \"classname\" \"info_vehicle_node\" \"targetname\" \"probe_node\" \"origin\" \"1 2 3\" \"speed\" \"2\" \"lookahead\" \"1\" } { \"classname\" \"info_vehicle_node_rotate\" \"targetname\" \"other_node\" \"origin\" \"4 5 6\" \"speed\" \"3\" \"lookahead\" \"1\" }";
static char*node_cursor;
GscRuntime *component_session_runtime(GscSession*);
int component_fields(GscRuntime*,const GscEntityRef*);
int component_roots(GscRuntime*,const GscEntityRef*,int*,int*);
static unsigned char header[8];static int unlinks,locates,reads,releases,action,registered;
static char shader_state[4096];
static GscEntityRef replacement_ref;static gentity_t *replacement;
#define CHECK(x) do{if(!(x)){fprintf(stderr,"GAME owner line%d: %s\n",__LINE__,#x);exit(1);}}while(0)
static int QDECL engine(int cmd,...){va_list v;va_start(v,cmd);
 if(cmd==G_CVAR_REGISTER){vmCvar_t*c=va_arg(v,vmCvar_t*);const char*n=va_arg(v,const char*),*value=va_arg(v,const char*);int flags=va_arg(v,int);char single[12];(void)flags;snprintf(single,sizeof(single),"%d",GT_SINGLE_PLAYER);if(!strcmp(n,"g_gametype"))value=single;if(c){memset(c,0,sizeof(*c));snprintf(c->string,sizeof(c->string),"%s",value);c->integer=atoi(value);c->value=(float)atof(value);c->handle=++registered;c->modificationCount=1;}}
 else if(cmd==G_SET_CONFIGSTRING){int n=va_arg(v,int);const char*t=va_arg(v,const char*);CHECK(n==CS_SHADERSTATE);snprintf(shader_state,sizeof(shader_state),"%s",t);}
 else if(cmd==G_GET_CONFIGSTRING){int n=va_arg(v,int);char*out=va_arg(v,char*);int cap=va_arg(v,int);CHECK(n==CS_FOGVARS&&cap>0);*out=0;}
 else if(cmd==G_CVAR_VARIABLE_STRING_BUFFER){const char*n=va_arg(v,const char*);char*out=va_arg(v,char*);int cap=va_arg(v,int);CHECK(!strcmp(n,"mapname")&&cap>9);strcpy(out,"training");}
 else if(cmd==G_FS_FOPEN_FILE){const char*n=va_arg(v,const char*);fileHandle_t*f=va_arg(v,fileHandle_t*);int mode=va_arg(v,int);CHECK(!strcmp(n,"maps/training.bsp")&&mode==FS_READ);*f=1;va_end(v);return 8;}
 else if(cmd==G_FS_READ){void*out=va_arg(v,void*);int n=va_arg(v,int),f=va_arg(v,int);CHECK(n==8&&f==1);memcpy(out,header,8);}
 else if(cmd==G_FS_FCLOSE_FILE){CHECK(va_arg(v,int)==1);}
 else if(cmd==G_CVAR_VARIABLE_INTEGER_VALUE){const char*n=va_arg(v,const char*);int result;
  if(!strcmp(n,C1CP47_FeatureName(C1CP47_F_ENABLE)))result=1;
  else if(!strcmp(n,C1CP47_FeatureName(C1CP47_F_MODE)))result=43;
  else if(!strcmp(n,"savegame_loading"))result=0;
  else{fprintf(stderr,"unexpected integer cvar %s\n",n);exit(1);}va_end(v);return result;}
 else if(cmd==G_LOCATE_GAME_DATA){gentity_t*e=va_arg(v,gentity_t*);int count=va_arg(v,int),stride=va_arg(v,int);playerState_t*ps=va_arg(v,playerState_t*);int cs=va_arg(v,int);
  CHECK(e==g_entities&&count==level.num_entities&&stride==sizeof(gentity_t)&&ps==&g_clients[0].ps&&cs==sizeof(gclient_t));++locates;}
 else if(cmd==G_UNLINKENTITY){gentity_t*e=va_arg(v,gentity_t*);CHECK(e>=g_entities+MAX_CLIENTS&&e<g_entities+level.num_entities&&!e->r.linked&&!e->neverFree);++unlinks;
  if(action==1){action=0;G_FreeEntity(e);replacement=G_Spawn();CHECK(replacement==e&&G_Cod1EntityCapture(e,&replacement_ref));e->classname=G_NewString("sound_blend");}
  else if(action==2){action=0;G_Cod1EntityMapEnd();}}
 else if(cmd==G_PRINT){const char*t=va_arg(v,const char*);fprintf(stdout,"GAME: %s",t);}
 else if(cmd==G_ERROR){fprintf(stderr,"GAME error: %s\n",va_arg(v,const char*));exit(1);}
 else if(cmd==G_COD1_NAVIGATION_RESOURCE){va_end(v);return 0; /* unavailable, no fabricated CM receipt */}
 else if(cmd==G_GET_ENTITY_TOKEN){char*out=va_arg(v,char*);int cap=va_arg(v,int);char*token=COM_Parse(&node_cursor);CHECK(cap>0);Q_strncpyz(out,token,cap);va_end(v);return token[0]!=0;}
 else{fprintf(stderr,"unexpected import %d\n",cmd);exit(1);}va_end(v);return 0;
}
static const char script[]=
 "main(){ a=getentarray(\"sound_blend\",\"classname\"); level.saved=[]; level.saved[0]=77; "
 "a[0].orphan=[]; a[0].orphan[0]=41; a[0].shared=level.saved; a[0].text=\"owned\"; "
 "a[1].other=29; level.held=a[0]; wait 0.05; level.done=1; wait 100; }";
static int read_source(void*u,const char*path,GscSessionSource*out,char*error,size_t cap){(void)u;(void)error;(void)cap;CHECK(!strcmp(path,"maps/owner_probe.gsc"));out->data=script;out->size=sizeof(script)-1;out->token=(void*)script;++reads;return 1;}
static void release_source(void*u,const GscSessionSource*s){(void)u;CHECK(s->data==script&&s->token==script);++releases;}
static int fog(void*u,uint64_t id,int ms,const GscFogEvent*e){(void)u;(void)id;(void)ms;(void)e;CHECK(0);return 0;}

static GscEntityRef child_ref;static gentity_t*child_body;
void game_child_boot(void){FILE*f=fopen("training.bsp","rb");CHECK(f&&fread(header,1,8,f)==8&&!fclose(f));dllEntry(engine);CHECK(!level.num_entities&&!G_Cod1MapEntities());G_RegisterCvars();CHECK(registered&&g_gametype.integer==GT_SINGLE_PLAYER);level.gentities=g_entities;level.clients=g_clients;level.num_entities=MAX_CLIENTS;component_map_prefix();CHECK(G_Cod1MapEntities());G_Cod1EntityMapBegin();G_Cod1EntityMapReady();child_body=G_Spawn();child_body->classname=G_NewString("sound_blend");CHECK(G_Cod1EntityCapture(child_body,&child_ref));}
GscEntityRef game_child_reference(void){return child_ref;}
int game_child_valid(const GscEntityRef*r){return G_Cod1EntityHost()->validate(NULL,r);}
const GscEntityCollectionHost*game_child_collection(void){return G_Cod1EntityCollectionHost();}
void game_child_free(void){CHECK(game_child_valid(&child_ref));G_FreeEntity(child_body);CHECK(!game_child_valid(&child_ref));}
void game_child_respawn(void){GscEntityRef old=child_ref;child_body=G_Spawn();child_body->classname=G_NewString("sound_blend");CHECK(G_Cod1EntityCapture(child_body,&child_ref)&&old.slot==child_ref.slot&&old.generation!=child_ref.generation);}
void game_child_finish(void){if(game_child_valid(&child_ref))G_FreeEntity(child_body);G_Cod1EntityMapEnd();CHECK(!G_Cod1EntityMapEpoch());}

int game_child_context_current(void){return G_Cod1EntityMapEpoch()==child_ref.epoch&&!level.restarted&&G_Cod1EntityCollectionReady(child_ref.epoch,level.num_entities);}
void game_child_end_epoch(void){G_Cod1EntityMapEnd();}

void game_vnodes_reload(void){node_cursor=node_text;component_node_intake();}
void game_vnodes_boot(void){game_child_boot();game_vnodes_reload();}
const GscVehicleNodeHost*game_vnodes_host(void){return G_Cod1VehicleNodeHost();}
int game_vnodes_current(void){return game_child_context_current();}
void game_vnodes_end(void){game_child_end_epoch();}
void game_vnodes_finish(void){game_child_finish();}

/* Isolated host phase entry, not a private catalog ready receipt. */
void game_vnodes_time(int now){CHECK(now>=level.time);level.previousTime=level.time;level.time=now;}
