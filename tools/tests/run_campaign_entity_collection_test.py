"""Verify GAME -> Session -> VM collection size, key range and atomic rollback."""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile

from campaign_bsp_census import campaign_index, entity_rows
from run_campaign_vehicle_event_test import CAMPAIGN, stage

SESSION = r"""
#include "gsc_session.c"
static GscSession session;
GscEntityCollectionHost collection(GscEntityCollectionHost host){
 GscEntityCollectionHost result={&session,session_collection_lookup};
 session.busy=session.arrays_enabled=1;session.view.state=GSC_SESSION_RUNNING;
 session.abort_requested=0;session.collections=host;
 return result;
}
"""

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <fcntl.h>
#include <io.h>
#include "gsc_fixture.c"
void G_Printf(const char*fmt,...){(void)fmt;}
extern GscEntityCollectionHost collection(GscEntityCollectionHost);

enum {MAX_GENTITIES=COD1_ENTITY_SLOTS,GT_SINGLE_PLAYER=2,C1CP47_F_ENABLE=1,C1CP47_F_MODE};
typedef struct {int inuse;const char*classname,*target,*targetname;} gentity_t;
typedef struct {int present;const char*text;} cod1NativeStaticText_t;
typedef struct {
 GscEntityRef owner;
 int extrasPresent,bspNames,spawnNames;
 struct {cod1NativeStaticText_t exportName,scriptNoteworthy;} stored;
} cod1EntityNativeStaticRecord_t;
static struct {int consumed,receipt;} cod1OrdinaryBsp;
static cod1EntityNativeStaticRecord_t cod1EntityNativeStatic[MAX_GENTITIES];
static uint32_t cod1EntityGeneration[MAX_GENTITIES];
static gentity_t g_entities[MAX_GENTITIES];
static uint64_t cod1EntityEpoch=13;
static struct {int spawning,num_entities,restarted;} level;
static struct {int integer;} g_gametype={GT_SINGLE_PLAYER};
static int cod1EntityReady=1,cod1EntityActive=1,checks,ready,staleAt,drift,limit;
static int NativeStaticTextValid(const cod1NativeStaticText_t*x){return 1;}
static int OrdinaryBspCurrent(uint64_t a,int b){return 1;}
static int G_Cod1MapEntities(void){return 1;}
static int G_Cod1GscFeature47(int key){return key==C1CP47_F_MODE?43:1;}
static int trap_Cvar_VariableIntegerValue(const char*k){
 if(drift)g_entities[0].classname="changed";
 return 0;
}
static uint32_t EntityScriptGeneration(unsigned i){return cod1EntityGeneration[i];}
static void EntityError(char*s,size_t n,const char*m){snprintf(s,n,"%s",m);}
static int EntityValidate(void*u,const GscEntityRef*q){
 return q->epoch==cod1EntityEpoch&&q->slot<MAX_GENTITIES&&
   q->generation==cod1EntityGeneration[q->slot]&&g_entities[q->slot].inuse;
}
/* Real GAME collection */
static int validate(void*u,const GscEntityRef*q){
 checks++;
 if(checks==staleAt)cod1EntityGeneration[q->slot]++;
 return EntityValidate(u,q);
}
static int lookup(void*u,const char*name,const char*field,GscEntityRef*out,size_t cap,size_t*n,char*err,size_t size){
 assert(cap==limit);
 if(!ready){*n=cap+1;return 1;}
 return EntityLookupArray(u,name,field,out,cap,n,err,size);
}
static void query(unsigned count,int profile,int fault){
 GscRuntime*r=calloc(1,sizeof(*r));
 GscEntityCollectionHost host={NULL,lookup};
 Value args[2]={0},result={0},sentinel;
 int ok,expect;
 assert(r&&count<=MAX_GENTITIES);
 limit=profile==3?GSC_VEHICLE_NODE_CAPACITY:profile?GSC_MAP_ENTITY_SLOTS:GSC_ARRAY_NUMERIC_KEY_MAX+1;
 level.num_entities=count;
 for(unsigned i=0;i<count;i++){
  g_entities[i].inuse=1;g_entities[i].classname="trigger_multiple";cod1EntityGeneration[i]=i+7;
 }
 r->arrays_enabled=r->entities_enabled=1;
 if(profile==1)r->sparse_numeric_arrays_enabled=r->owned_numeric_delete_enabled=r->r238_array_value_cow_enabled=1;
 if(profile==2)r->node_queries_enabled=1;
 if(profile==3)r->vehicle_nodes_enabled=1;
 r->entities.validate=validate;
 r->collections=collection(host);
 args[0].kind=args[1].kind=V_STRING;
 strcpy(args[0].str,"trigger_multiple");strcpy(args[1].str,"classname");
 checks=0;staleAt=fault==1?count:fault==2?2*count:0;ready=fault!=3;drift=fault==4;
 result.kind=V_NUMBER;result.number=-39;sentinel=result;
 ok=array_getentarray(r,args,2,242,&result);expect=!fault&&count<=(unsigned)limit;
 assert(ok==expect);
 if(!expect){
  assert(r->error[0]&&!r->array_count&&!r->array_entry_count&&!memcmp(&sentinel,&result,sizeof(result)));
  if(fault==2)assert(checks==2*count&&r->array_lookup_entries==0&&!r->array_lookup_head[0]);
 }else{
  assert(checks==2*count&&result.kind==V_ARRAY&&r->array_count==1&&r->array_entry_count==count);
  assert(result.array==1&&r->arrays[0].count==count&&r->arrays[0].numeric_count==count);
  for(unsigned i=0;i<count;i++){
   Value key={0},value={0};key.kind=V_NUMBER;key.integer=1;key.number=(float)i;
   assert(array_index_read(r,&result,&key,242,&value)&&value.kind==V_ENTITY);
   assert(value.entity.slot==i&&value.entity.generation==7+i&&value.entity.epoch==cod1EntityEpoch);
  }
 }
 free(r);
}
int main(void){
 unsigned count,n,maximum=0,touched=0;
 int cases[]={0,1,255,256,257,407,1022,1024,1025,1499,1500,1501,MAX_GENTITIES-2,MAX_GENTITIES};
 for(int profile=0;profile<4;profile++){
  for(int i=0;i<sizeof(cases)/sizeof(*cases);i++)query(cases[i],profile,0);
  for(int fault=1;fault<=4;fault++)query(profile?407:256,profile,fault);
 }
 _setmode(_fileno(stdin),_O_BINARY);
 assert(fread(&count,4,1,stdin)==1);
 for(unsigned i=0;i<count;i++){
  assert(fread(&n,4,1,stdin)==1);
  if(n>maximum)maximum=n;
  if(n>256)touched++;
  query(n,1,0);
 }
 printf("PASS %u map query sizes, max %u, %u over 256, all keys, two stale checks, changed membership and overflow\n",count,maximum,touched);
 return 0;
}
"""


def corpus(paths):
    sizes = []
    if paths:
        maps, lookup = campaign_index(paths)
        for name in maps:
            fields = [values.get(b"classname", b"").lower() for _, values in entity_rows(lookup, name)]
            for kind in (b"trigger_multiple", b"trigger_once", b"trigger_use", b"trigger_damage"):
                sizes.append(fields.count(kind))
    return struct.pack("<" + "I" * (len(sizes) + 1), len(sizes), *sizes)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("archives", type=Path, nargs="*")
    args = parser.parse_args()
    source = (CAMPAIGN / "src/game/gsc_host/g_cod1_entity_host.c").read_text(encoding="utf-8")
    fields = source[source.index("typedef enum {\n    C1_LOOKUP_NONE"):source.index("static int EntityLookup( ")]
    body = source[source.index("static int cod1EntityCollectionBusy,"):source.index("const GscEntityCollectionHost *G_Cod1EntityCollectionHost(")]
    body = body.replace('#include "g_cod1_entity_number_host.inc"', '')
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        (path / "collection.c").write_text(CHECK.replace("/* Real GAME collection */", fields + body), encoding="utf-8")
        (path / "adapter.c").write_text(SESSION, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "collection.c", "adapter.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "collection.exe"], input=corpus(args.archives), cwd=path, check=True)


if __name__ == "__main__":
    main()
