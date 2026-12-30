/* VM/session and the allocation source are controlled. Use the real
 * post-selection commit, GAME request, trap, dispatch case and ENGINE. */
#include <stdio.h>
#include <stdlib.h>
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "bg_cod1_script_entity.h"
#define CHECK(c) do{if(!(c)){fprintf(stderr,"bridge failed line %d\n",__LINE__);exit(1);}}while(0)
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
static int entered=1;
static int ActorOwnerAllowed(const GscEntityRef *ref,int mode){return ref&&mode==0;}
int G_Cod1ScriptFrameEntered(void){return entered;}
extern int route(int, const cod1ScriptTagRequest_t *,cod1ScriptTagResult_t *);
static int fault;
#include <stdarg.h>
static int QDECL syscall(int command,...);
#include "game_body.inc"
static ScriptModelThreadOwner *at;
static int QDECL syscall(int command,...){
 va_list ap;va_start(ap,command);
 const cod1ScriptTagRequest_t *in=va_arg(ap,const cod1ScriptTagRequest_t*);
 cod1ScriptTagResult_t *out=va_arg(ap,cod1ScriptTagResult_t*);
 va_end(ap);
 int status=route(command,in,out);
 if(fault){
   CHECK(status==COD1_DOBJ_OK);
   switch(fault){
    case 1:at->tree.revision++;break;
    case 2:at->playback.space.catalog++;break;
    case 3:at->playback.cursor++;break;
    case 4:at->loading=1;break;
    case 5:level.framenum++;break;
    case 6:out->frame=0;break;
    case 7:out->index++;break;
    case 8:entered=0;break;
    case 9:g_entities[in->model.key.slot].model="xmodel/bogus";break;
    default:abort();
   }
 }
 return status;
}
static GscEntityRef owner;
void modelChange(const cod1ScriptModelRequest_t *r){
 unsigned slot=r->key.slot;
 ScriptModelThreadOwner *t=scriptModelThreads+slot;
 owner.epoch=r->key.epoch;owner.slot=slot;owner.generation=r->key.generation;
 if(!t->born || memcmp(&owner,&t->owner,sizeof(owner))){
  memset(t,0,sizeof(*t));t->owner=owner;t->born=t->kind=1;
  t->tree.script=1;t->tree.key=r->key;
  ScriptPlayingSet(slot,0);
 }
 gentity_t *ent=g_entities+slot;
 ent->classname="script_model";ent->s.density=COD1_SCRIPT_MODEL_NET_MARKER;
 ent->s.eType=ET_GENERAL;ent->s.modelindex=r->modelIndex;
 ent->model=(char*)r->path;
 t->tree.topology=r->topology;t->tree.revision=r->expected;
 CHECK(G_Cod1ScriptTreeCurrent(&owner,&t->tree));
}
void selected(const cod1ScriptModelRequest_t *r,unsigned nodes,uint64_t revision){
 ScriptModelThreadOwner *t=scriptModelThreads+r->key.slot;
 GscEntityTreeRequest q={0};
 q.entity=t->owner;q.compiled_count=nodes;
 if(nodes){
  q.definition_identity=17;q.tree_index=nodes==2?20:2;
  q.runtime_identity=21;q.program_identity=22;q.catalog_identity=23;
 }
 CHECK(GscTreeCommit(&t->tree,&q,revision));
 CHECK(!t->playback.cursor&&!t->playback.pending&&t->playback.space.nodes==nodes);
 if(nodes){
   q.catalog_identity++;
   CHECK(!GscTreeCommit(&t->tree,&q,revision)&&t->playback.space.catalog==23);
 }
}
void bridgeCursor(unsigned slot,uint64_t cursor){
 scriptModelThreads[slot].playback.cursor=cursor;
}
int bridge(const cod1ScriptModelRequest_t *r,int want,int fail,cod1ScriptTagResult_t *result){
 at=scriptModelThreads+r->key.slot;
 ScriptModelThreadOwner old=*at;
 gentity_t *ent=g_entities+r->key.slot;
 const char *path=ent->model;
 level.time=r->gameTime;level.framenum=7;entered=1;
 fault=fail;
 int ok=G_Cod1ScriptTag(&at->owner,&at->tree,"TAG_player",want,result);
 fault=0;
 if(fail){*at=old;ent->model=(char*)path;entered=1;}
 return ok;
}
