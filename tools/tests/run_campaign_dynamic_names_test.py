"""Verify native text cells across BSP, runtime spawn, projection and vehicle handoff."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"
SRC = ROOT / "src/game"

PRE = r"""
#include <assert.h>
#include <stdio.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include "g_local.h"
#include "g_cod1_entity_host.h"
#include "g_cod1_actor.h"

_Static_assert(sizeof(void*) == 4, "run x86");
level_locals_t level;
gentity_t g_entities[MAX_GENTITIES];
static uint64_t cod1EntityEpoch=13;
static uint32_t cod1ScriptReservation[MAX_GENTITIES],cod1EntityGeneration[MAX_GENTITIES];
static unsigned char cod1EntityRetired[MAX_GENTITIES];
static int cod1EntityReady,cod1EntityActive=1,errors,reads;
static GscEntityRef published;
static int ActorRefEqual(const GscEntityRef*a,const GscEntityRef*b){
 return a->epoch==b->epoch && a->slot==b->slot && a->generation==b->generation;
}
int G_Cod1VehicleBodyPublished(const GscEntityRef *q){return ActorRefEqual(q,&published);}
static int ActorOwnerAllowed(const GscEntityRef*q,int role){
 return !role&&G_Cod1EntitySameAllocation(q);
}
static int ActorOverlap(const void *p,size_t n,const void *q,size_t m){
 return (uintptr_t)p<(uintptr_t)q+m && (uintptr_t)q<(uintptr_t)p+n;
}
static int ActorArguments(const void*p,size_t n,const void*q,size_t m,char*error,size_t size){
 return p&&n&&(!m||q)&&(!size||(error&&!ActorOverlap(p,n,error,size)));
}
static void EntityError(char *error,size_t size,const char *reason){
 assert(reason&&*reason);++errors;
 if(size)snprintf(error,size,"%s",reason);
}
"""

CHECK = r"""
#include "g_cod1_entity_native_static.inc"
static struct { int consumed,receipt; } cod1OrdinaryBsp={1,9};
static int OrdinaryBspCurrent(uint64_t epoch,int receipt){
 return epoch==cod1EntityEpoch&&receipt==9;
}
static int EntityCollectionMode(uint64_t epoch,int count,int *mode){
 *mode=40;return epoch==cod1EntityEpoch&&count==level.num_entities;
}
#define G_Cod1MapEntities() 1
vmCvar_t g_gametype;
/* LOOKUPS */
static void findName(const char *field,const char *name,const GscEntityRef *expected){
 GscEntityRef out[2]={{0}},single={0};size_t count=99;int found=-1;
 assert(EntityLookup(NULL,name,field,&single,&found,NULL,0));
 assert(EntityLookupArray(NULL,name,field,out,2,&count,NULL,0));
 assert(found==(expected!=NULL)&&count==(size_t)found);
 if(expected)assert(ActorRefEqual(expected,&single)&&ActorRefEqual(expected,out));
}
static void check(const GscEntityRef *r,int accept,const char*note,const char*tag){
 for(int field=0;field<2;++field){
  const char *expected=field?tag:note;
  GscStringCastValue before,out;
  memset(&before,0x55,sizeof(before));out=before;
  int ok=NativeStaticReadTextField(r,&out,NULL,0,field);
  assert(ok==accept);
  if(!ok)assert(!memcmp(&before,&out,sizeof(out)));
  else if(!expected)assert(!out.type&&!out.string[0]);
  else assert(out.type==1&&!strcmp(expected,out.string));
  ++reads;
 }
}
int main(void){
 const int i=MAX_CLIENTS+8;
 gentity_t *e=&g_entities[i];
 cod1EntityNativeStaticRecord_t zero={0},*record=cod1EntityNativeStatic+i;
 cod1EntityNativeStaticSnapshot_t snap={0},source={0};
 cod1EntityNativeStaticExtras_t extras={0};
 GscEntityRef owner,body,old;
 g_gametype.integer=GT_SINGLE_PLAYER;
 level.num_entities=i+1;e->inuse=qtrue;e->s.number=i;cod1EntityGeneration[i]=1;
 assert(G_Cod1EntityCapture(e,&owner));
 NativeStaticSpawnNames(e);
 cod1EntityReady=1;
 check(&owner,0,NULL,NULL);
 assert(errors==2&&!record->owner.epoch);
 level.spawning=1;NativeStaticSpawnNames(e);level.spawning=0;
 level.restarted=1;NativeStaticSpawnNames(e);level.restarted=0;
 check(&owner,0,NULL,NULL);
 g_entities[0].inuse=qtrue;cod1EntityGeneration[0]=1;
 NativeStaticSpawnNames(&g_entities[0]);
 assert(!cod1EntityNativeStatic[0].owner.epoch);
 assert(NativeStaticTextCapture("placed",&record->stored.scriptNoteworthy));
 record->owner=owner;record->bspNames=1;
 NativeStaticSpawnNames(e);
 check(&owner,1,"placed",NULL);
 assert(!record->spawnNames);

 old=owner;
 ++cod1EntityGeneration[i];assert(G_Cod1EntityCapture(e,&owner));
 NativeStaticSpawnNames(e);check(&owner,0,NULL,NULL);
 assert(ActorRefEqual(&record->owner,&old));
 NativeStaticDetachAndRetire(&old);NativeStaticSpawnNames(e);
 assert(record->spawnNames&&ActorRefEqual(&record->owner,&owner));
 check(&old,0,NULL,NULL);check(&owner,1,NULL,NULL);
 assert(!G_Cod1EntityCaptureNativeStaticSource(&owner,&source,NULL,0));
 assert(G_Cod1EntityNativeStaticInitialAuthorityAvailable(&owner));
 assert(!record->bspNames&&!record->extrasPresent);
 NativeStaticDetachAndRetire(&owner);
 assert(!memcmp(record,&zero,sizeof(zero)));
 check(&owner,0,NULL,NULL);
 ++cod1EntityGeneration[i];assert(G_Cod1EntityCapture(e,&owner));
 NativeStaticSpawnNames(e);
 ActorNativeStaticInvalidateSource(&owner);
 assert(!G_Cod1EntityNativeStaticInitialAuthorityAvailable(&owner));
 check(&owner,1,NULL,NULL);
 NativeStaticDetachAndRetire(&owner);
 ++cod1EntityGeneration[i];assert(G_Cod1EntityCapture(e,&owner));
 NativeStaticSpawnNames(e);
 assert(NativeStaticTextCapture("whole",&snap.exportName));
 assert(NativeStaticTextCapture("fresh",&snap.scriptNoteworthy));
 assert(NativeStaticProject(&snap,&owner,NULL,0));
 check(&owner,1,"fresh","whole");
 NativeStaticDetachAndRetire(&owner);
 assert(!memcmp(record,&zero,sizeof(zero)));

 ++cod1EntityGeneration[i];assert(G_Cod1EntityCapture(e,&owner));
 NativeStaticSpawnNames(e);check(&owner,1,NULL,NULL);
 extras.modelByteAuthoritative=1;extras.modelByte=7;
 assert(NativeStaticTextCapture("from source",&extras.scriptNoteworthy));
 assert(G_Cod1EntityPublishNativeStaticExtras(&owner,&extras,NULL,0));
 NativeStaticSpawnNames(e);
 check(&owner,1,"from source",NULL);
 assert(G_Cod1EntityCaptureNativeStaticSource(&owner,&source,NULL,0));
 body=owner;cod1ScriptReservation[i]=++body.generation;
 check(&owner,0,NULL,NULL);check(&body,0,NULL,NULL);
 published=owner;
 check(&body,1,"from source",NULL);
 {
  GscStringCastValue v={0};
  v.type=1;strcpy(v.string,"truck");
  assert(!NativeStaticWriteTextField(&owner,&v,0));
  assert(NativeStaticWriteTextField(&body,&v,0));
  assert(record->everChanged&&!record->sourceCertified);
  strcpy(v.string,"column");assert(NativeStaticWriteTextField(&body,&v,1));
  check(&body,1,"truck","column");
  memset(v.string,'a',sizeof(v.string));assert(!NativeStaticWriteTextField(&body,&v,0));
  v.type=5;assert(!NativeStaticWriteTextField(&body,&v,0));
  check(&body,1,"truck","column");
  v.type=0;assert(NativeStaticWriteTextField(&body,&v,0));
  check(&body,1,NULL,"column");
 }
 check(&owner,0,NULL,NULL);
 NativeStaticDetachAndRetire(&owner);
 cod1EntityGeneration[i]=body.generation+1;cod1ScriptReservation[i]=0;
 assert(G_Cod1EntityCapture(e,&owner));
 NativeStaticSpawnNames(e);
 check(&body,0,NULL,NULL);check(&owner,1,NULL,NULL);
 {
  GscStringCastValue v={0};
  v.type=1;strcpy(v.string,"new");
  assert(!NativeStaticWriteTextField(&body,&v,0));
  assert(NativeStaticWriteTextField(&owner,&v,0));
  check(&owner,1,"new",NULL);
  findName("script_noteworthy","new",&owner);
  findName("script_noteworthy","truck",NULL);
  findName("script_noteworthy","NEW",NULL);
  body=owner;cod1ScriptReservation[i]=++body.generation;published=owner;
  strcpy(v.string,"axis_tank");assert(NativeStaticWriteTextField(&body,&v,0));
  strcpy(v.string,"tank");assert(NativeStaticWriteTextField(&body,&v,1));
  assert(record->spawnNames&&!record->extrasPresent&&!record->bspNames);
  findName("script_noteworthy","new",NULL);
  findName("script_noteworthy","axis_tank",&body);
  findName("export","tank",&body);
  ++cod1EntityGeneration[i];
  findName("script_noteworthy","axis_tank",NULL);
  --cod1EntityGeneration[i];
  v.type=0;assert(NativeStaticWriteTextField(&body,&v,0));
  findName("script_noteworthy","axis_tank",NULL);
  findName("export","tank",&body);
  cod1ScriptReservation[i]=0;
 }
 cod1EntityRetired[i]=1;
 check(&owner,0,NULL,NULL);cod1EntityRetired[i]=0;
 NativeStaticMapReset();
 ++cod1EntityEpoch;
 check(&owner,0,NULL,NULL);
 assert(G_Cod1EntityCapture(e,&owner));check(&owner,0,NULL,NULL);
 assert(!memcmp(record,&zero,sizeof(zero)));
 printf("PASS %d type 4 reads, allocation retirement, projection, stale slot and vehicle handoff\n",reads);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    host = (GAME / "gsc_host/g_cod1_entity_host.c").read_text("utf8")
    lifecycle = host[host.index("int G_Cod1EntitySameAllocation( const"):
                     host.index('#include "g_cod1_damage_source.inc"')]
    validate = host[host.index("static int EntityValidate( void *user,"):
                    host.index("/* GAME 41EC0")]
    lookup = host[host.index("/* GAME 41EC0"):host.index("static int EntityBrushOrigin(")]
    generation = host[host.index("static uint32_t EntityScriptGeneration("):
                      host.index("int G_Cod1VehicleEntityHandoff(")]
    context = host[host.index("static int cod1EntityCollectionBusy,"):
                   host.index('/* R131 pure ready-map')]
    collection = host[host.index("static int EntityLookupArray("):
                      host.index("const GscEntityCollectionHost *G_Cod1EntityCollectionHost(")]
    lookups = "\n".join([generation, lookup, context, collection])
    source = "\n".join([PRE, lifecycle, validate, CHECK.replace("/* LOOKUPS */", lookups)])
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "names.c").write_text(source, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/DCOD1_GSC_TEST_WIP=1",
                        "/I", GAME, "/I", SRC, "/I", GAME / "gsc_host",
                        "/I", GAME / "cod1_gsc", "/I", SRC / "cod1_gsc",
                        "/I", GAME.parent / "qcommon", "/I", SRC.parent / "qcommon",
                        *flags, "names.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "names.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
