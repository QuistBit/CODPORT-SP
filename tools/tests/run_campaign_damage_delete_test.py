"""Generation-owned trigger_damage through script delete and the unlink fence."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"

CHECK = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
enum {MAX_CLIENTS=1,MAX_GENTITIES=32,ENTITYNUM_MAX_NORMAL=30,MAX_INLINE_MODELS=4096,
      CONTENTS_TRIGGER=8,ET_INVISIBLE=5,SVF_NOCLIENT=1,qtrue=1,qfalse=0};
typedef struct { uint64_t epoch; unsigned slot,generation; } GscEntityRef;
enum {ET_ITEM=2,IT_HEALTH=1};
typedef struct {int giType;const char*classname;} gitem_t;
static const gitem_t bg_itemlist[2]={{0},{IT_HEALTH,"item_health"}};
static int bg_numItems=2;
typedef struct entity_s {
 const char *classname,*model;
 const gitem_t*item;
 int client,touch,use,spawnflags,takedamage,nextthink;
 void (*think)(struct entity_s*);
 struct {int number,eType,modelindex;} s;
 struct {int linked,bmodel,contents,svFlags;} r;
} gentity_t;
typedef struct {int selected,actor,threadModel;} cod1NativeDamageTrigger_t;
static gentity_t g_entities[MAX_GENTITIES];
static cod1NativeDamageTrigger_t nativeDamageTriggers[MAX_GENTITIES];
static int cod1DamageTriggerOwned[MAX_GENTITIES],allowed,live;
static GscEntityRef cod1DamageTriggerRefs[MAX_GENTITIES];
static struct { int trigger;gentity_t runtimeBody; } cod1DeleteFreeFence;
static void G_Cod1NativeDamageTriggerThink(gentity_t*e){assert(0);}
static void foreign(gentity_t*e){assert(0);}
static int G_Cod1EntitySameAllocation(const GscEntityRef*ref){
 return live&&ref&&ref->epoch==17&&ref->generation==3&&ref->slot==9;
}
static int EntityDeleteOwnerAllowed(const GscEntityRef*ref){
 return allowed&&G_Cod1EntitySameAllocation(ref);
}
static int EntityTriggerOriginEligible(const gentity_t*e){return 0;}
static int EntityVisibilityEligible(const gentity_t*e){return 0;}
static int G_Cod1ItemLifecycleOwns(const GscEntityRef*r){return 0;}
static int ScriptItemBody(const GscEntityRef*r){assert(0);return 0;}
@BRIDGE@
int main(void){
 int i;
 for(i=0;i<27;i++){
  GscEntityRef ref={17,9,3};
  gentity_t*e=g_entities+9;
  cod1NativeDamageTrigger_t*s=nativeDamageTriggers+9;
  memset(e,0,sizeof(*e));e->classname="trigger_damage";e->model="*29";
  e->s.number=9;e->s.modelindex=29;e->s.eType=ET_INVISIBLE;
  e->r.linked=e->r.bmodel=1;e->r.contents=CONTENTS_TRIGGER;e->r.svFlags=SVF_NOCLIENT;
  cod1DamageTriggerOwned[9]=live=allowed=1;cod1DamageTriggerRefs[9]=ref;
  s->actor=1;s->selected=0;s->threadModel=29;
  switch(i){
   case 0:break;
   case 1:e->think=G_Cod1NativeDamageTriggerThink;e->nextthink=12100;break;
   case 2:e->think=G_Cod1NativeDamageTriggerThink;e->spawnflags=3;e->takedamage=1;break;
   case 3:ref.epoch++;break;
   case 4:ref.generation++;break;
   case 5:ref.slot=10;break;
   case 6:s->actor=0;break;
   case 7:s->selected=1;break;
   case 8:s->threadModel++;break;
   case 9:e->model="*30";break;
   case 10:e->s.number++;break;
   case 11:e->r.bmodel=0;break;
   case 12:e->s.eType++;break;
   case 13:e->r.svFlags=0;break;
   case 14:e->r.contents=0;break;
   case 15:e->r.linked=0;break;
   case 16:e->touch=1;break;
   case 17:e->use=1;break;
   case 18:e->client=1;break;
   case 19:e->item=bg_itemlist+1;break;
   case 20:e->think=foreign;break;
   case 21:e->classname="trigger_multiple";break;
   case 22:cod1DamageTriggerOwned[9]=0;break;
   case 23:cod1DamageTriggerRefs[9].generation++;break;
   case 24:live=0;break;
   case 25:allowed=0;break;
   case 26:e->model="*29x";break;
  }
  assert(EntityDeleteEligible(&ref)==(i<3));
  if(i>=3)continue;
  cod1DeleteFreeFence.trigger=1;cod1DeleteFreeFence.runtimeBody=*e;
  assert(!DeleteTransactionOrdinaryCurrent(&ref));
  e->r.linked=qfalse;assert(!EntityDeleteEligible(&ref)&&DeleteTransactionOrdinaryCurrent(&ref));
  e->nextthink++;assert(!DeleteTransactionOrdinaryCurrent(&ref));e->nextthink--;
  allowed=0;assert(!DeleteTransactionOrdinaryCurrent(&ref));allowed=1;
  s->threadModel++;assert(!DeleteTransactionOrdinaryCurrent(&ref));s->threadModel--;
  cod1DamageTriggerRefs[9].generation++;assert(!DeleteTransactionOrdinaryCurrent(&ref));
 }
 puts("PASS 27 damage-trigger ownership cases and exact unlink for three timer states");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    pieces = []
    for path, names in [
        ("g_cod1_trigger_damage.inc", ["static int Cod1DamageTriggerBody", "int G_Cod1DamageTriggerDeleteBody"]),
        ("gsc_host/g_cod1_entity_host.c", ["static int EntityControlInlineModel"]),
        ("gsc_host/g_cod1_entity_delete.inc", ["static int EntityDeleteTriggerEligible", "static int EntityDeleteEligible"]),
        ("gsc_host/g_cod1_entity_delete_transaction.inc", ["static int DeleteTransactionOrdinaryCurrent"]),
    ]:
        source = (GAME / path).read_text(encoding="utf-8")
        for name in names:
            start = source.index("\n" + name + "(") + 1
            pieces.append(source[start:source.index("\n}", start) + 2])
    code = CHECK.replace("@BRIDGE@", "\n".join(pieces))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "cases.c").write_text(code, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "cases.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "cases.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
