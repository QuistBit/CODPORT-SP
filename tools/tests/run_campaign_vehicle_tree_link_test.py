"""Exercise vehicle tree commit, linked passengers and the occupied player seat."""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_vehicle_tag_owner_test as owner

ROOT = owner.ROOT
GAME = owner.GAME


def source():
    def part(text, begin, end):
        start = text.index(begin)
        return text[start:text.index(end, start + len(begin))]

    game = (GAME / "gsc_host/g_cod1_gsc_test.c").read_text(encoding="utf-8")
    links = (GAME / "gsc_host/g_cod1_entity_links.inc").read_text(encoding="utf-8")
    vehicle = (GAME / "gsc_host/g_cod1_vehicle_host.inc").read_text(encoding="utf-8")
    delete = (GAME / "gsc_host/g_cod1_vehicle_delete.inc").read_text(encoding="utf-8")
    before = owner.source()
    head = before[:before.index("int trap_Cod1DObjScriptTag(")]
    head = head.replace("return q&&!memcmp(&car,q,sizeof(car));",
                        "return q&&q->epoch==51&&q->generation==1&&q->slot<MAX_GENTITIES;")
    prepare = part(before, "static void setup(unsigned method,", " memset(&session,0,")
    prepare = prepare.replace("memset(&scriptTagCache,0,sizeof(scriptTagCache));", "") + "}\n"
    body = {
        "HEAD": head,
        "RETAINED": (part(vehicle, "/* The vehicle pool can be reused", "static int GscVehicleNotifyOwner(")
                     + part(vehicle, "static int GscVehicleBodyMatches(", "static int GscVehicleReturnedBody(")
                     + part(vehicle, "static int GscVehicleRetainedHull(", "\n}\n") + "\n}\n"
                     + part(delete, "int G_Cod1VehicleBodyTag(", "static int GscVehicleTransfer(")),
        "HANDOFF": part(delete, "e->nextthink=0;e->think=NULL;", "l->detached=*b;").replace("l->bodies[0]=*e;", ""),
        "PREPARE": prepare,
        "LINKS": (part(links, "typedef struct {GscEntityRef owner,parent;", "static int EntityLinkLookup(")
                  + part(links, "static int EntityLinkParentFrame(", "/* Map-local visit state.")
                  + part(links, "static int EntityLinkSame(", "static int ScriptMotionParent(")),
        "CHECK": part(links, "static int EntityLinkScripted(", "static int EntityLinkScriptedFrame("),
        "RELINK": (part(links, "/* GAME 450C0", "void G_Cod1EntityLinkPlayerBorn(")
                   + part(links, "int G_Cod1EntityLinkPlayerBound(", "/* Free can unlink")
                   + part(links, "uint64_t G_Cod1PassengerVehicleLink(", "\n}\n") + "\n}\n"
                   + part(links, "uint64_t G_Cod1VehicleSeatBinding(", "\n}\n") + "\n}\n"),
        "SELECT": (part(game, "static int GscVehicleTreeCurrent(", "static int GscTreeCommit(")
                   + part(game, "static int GscTreeModelSelect(", '#include "g_cod1_record_replace.inc"')),
    }
    text = TEST
    for name, value in body.items():
        text = text.replace("@" + name + "@", value)
    return text


TEST = r"""
@HEAD@
@PREPARE@
vmCvar_t g_gametype;
typedef struct {GscTreeModel tree;GscEntityRef owner;int broken;} ScriptModelThreadOwner;
static ScriptModelThreadOwner scriptModelThreads[MAX_GENTITIES];
#define G_Cod1ScriptTreeCurrent(...) (abort(),0)
#define ScriptTagRead(...) (abort(),0)
#define G_Cod1LinkReadStamp(...) (abort(),0)
#define ScriptTagQuery(...) (abort(),0)
#define EntityLinkDetach(...) (abort(),0)
@RETAINED@
@LINKS@
enum {FRESH_LINK_UNATTACHED=1,FRESH_LINK_ATTACHED,SLOT_LEFT=CAR+1,SLOT_RIGHT,SLOT_ORIGIN};
typedef struct {int link;uint64_t actorSerial,revision;} cod1ActorScriptedAux_t;
typedef struct {
 GscEntityRef owner;
 uint64_t serial;
 cod1ActorScriptedAux_t scriptedAux;
} LinkActor;
#define cod1ActorRecord_t LinkActor
static LinkActor actors[2];
static cod1ActorScriptedAux_t *EntityLinkActorAux(const GscEntityRef*r,uint64_t serial){
 if(r->slot!=SLOT_LEFT&&r->slot!=SLOT_RIGHT)return NULL;
 LinkActor *a=actors+(r->slot-SLOT_LEFT);
 return serial&&serial==a->serial&&serial==a->scriptedAux.actorSerial&&
        EntityLinkSame(&a->owner,r)?&a->scriptedAux:NULL;
}
static int EntityLinkCapable(const GscEntityRef*r){
 return G_Cod1EntitySameAllocation(r)&&EntityLinkOwner(r)&&
        (!r->slot||r->slot==SLOT_LEFT||r->slot==SLOT_RIGHT||r->slot==SLOT_ORIGIN);
}
@CHECK@
@RELINK@
#define GscTreeCommit(...) (abort(),0)
#define gsc_session_entity_tree_physical(s,q,f,c,t,a) ((s)&&(f)&&(c)&&(t)==level.time&&(q)->now_ms==(t))
@SELECT@
static unsigned char token[8];
static int current(void *ctx,const GscEntityTreeRequest *q){
 return ctx==token&&G_Cod1EntitySameAllocation(&q->entity);
}
static int choose(unsigned definition){
 GscTreeModel model={0};
 GscEntityTreeRequest q={0};
 q.entity=car;q.now_ms=level.time;q.program_identity=61;
 if(definition){
  q.definition_identity=definition;q.tree_index=3;q.compiled_count=4;
  q.runtime_identity=67;q.catalog_identity=66;
 }
 if(!G_Cod1VehicleScriptTree(&car,&model))return 0;
 return GscTreeModelSelect(&model,gscVehicles,(const GscSession*)token,&q,current,token,NULL);
}
/* Stand in for the two SERVER syscalls. Resolve the name even on a matrix
 * read and keep playback selection, bone identity and the pose distinct. */
int trap_Cod1DObjTree(const cod1TreeSelect_t *q,cod1TreeResult_t *out){
 assert(q->key.slot==CAR&&q->topology==6&&q->expected==serverRevision);
 if(q->definition!=serverSpace.definition){
  memset(&serverSpace,0,sizeof(serverSpace));
  if(q->definition){
   serverSpace.definition=q->definition;serverSpace.nodes=q->nodes;
   serverSpace.runtime=67;serverSpace.program=61;serverSpace.catalog=66;serverSpace.index=3;
  }
  serverCursor=0;serverRevision+=5;
 }
 out->version=q->version;out->bytes=sizeof(*out);out->frame=9;out->revision=serverRevision;
 return COD1_DOBJ_OK;
}
int trap_Cod1DObjScriptTag(const cod1ScriptTagRequest_t*q,cod1ScriptTagResult_t*out){
 int index=!strcmp(q->name,"tag_player")?2:!strcmp(q->name,"tag_left")?3:
           !strcmp(q->name,"tag_right")?4:-1;
 assert(q->model.key.slot==CAR&&q->model.key.lease==37&&q->model.topology==6);
 if(index>=0&&!strcmp(q->model.path,"xmodel/shifted"))--index;
 if(index<0||q->model.expected!=serverRevision||q->cursor!=serverCursor||
    memcmp(&q->space,&serverSpace,sizeof(serverSpace)))return COD1_DOBJ_STALE;
 ++probes;
 out->version=q->version;out->bytes=sizeof(*out);out->frame=9;
 out->topology=q->model.topology;out->revision=serverRevision;out->index=index;
 if(q->expectedIndex!=-1){
  float offset[3]={5,7,(float)serverRevision},angles[3]={0},matrix[12];
  if(q->expectedIndex!=index)return COD1_DOBJ_STALE;
  assert(C1EL_Frame(offset,angles,matrix));memcpy(out->matrix,matrix,sizeof(matrix));
  out->hasMatrix=1;
 }
 if(!strcmp(q->name,"tag_right"))switch(bad){
 case 1:return COD1_DOBJ_UNAVAILABLE;
 case 2:out->index++;break;
 case 3:out->revision++;break;
 case 4:out->topology++;break;
 case 5:++gscVehicles->serial;break;
 case 6:++gscVehicles->treeRevision;break;
 case 7:cod1EntityLinkCancelled=1;break;
 case 8:out->index=-1;return COD1_DOBJ_TAG_ABSENT;
 case 9:if(!strcmp(q->model.path,"xmodel/shifted"))return COD1_DOBJ_STALE;break;
 case 31:++gscVehicleBodies[CAR].treeCursor;break;
 case 32:gscVehicleBodies[CAR].freeing=1;break;
 case 33:g_entities[CAR].r.currentOrigin[1]++;break;
 case 34:++gscVehicleBankEpoch;break;
 case 35:gscVehicles->present=1;gscVehicles->owner=car;break;
 }
 return COD1_DOBJ_OK;
}
static void child(unsigned slot,unsigned next,const char*name,int index){
 C1EntityLink *edge=cod1EntityLinks+slot;
 C1LinkTag *tag=cod1LinkTags+slot;
 edge->owner=(GscEntityRef){51,slot,1};edge->parent=car;edge->next=next;
 edge->local[0]=edge->local[4]=edge->local[8]=1;
 if(!name)return;
 edge->named=1;
 if(slot){
  LinkActor *a=actors+(slot-SLOT_LEFT);
  a->owner=edge->owner;a->serial=a->scriptedAux.actorSerial=edge->actorSerial=slot+100;
  a->scriptedAux.link=FRESH_LINK_ATTACHED;
  edge->actorBinding=a->scriptedAux.revision=41;
  edge->local[9]=(float)index;edge->reference[11]=(float)slot;
 }
 tag->vehicle=1;tag->index=index;strcpy(tag->name,name);
 assert(G_Cod1VehicleScriptTree(&car,&tag->model));
}
static void prepare(void){
 setup(0,0);g_gametype.integer=GT_SINGLE_PLAYER;
 memset(cod1EntityLinks,0,sizeof(cod1EntityLinks));memset(cod1LinkTags,0,sizeof(cod1LinkTags));
 cod1EntityLinkBusy=cod1EntityLinkCancelled=0;
 cod1PlayerBinding[0]=19;cod1EntityLinkParents[CAR]=car;cod1EntityLinkHeads[CAR]=1;
 child(0,SLOT_LEFT+1,"tag_player",2);child(SLOT_LEFT,SLOT_ORIGIN+1,"tag_left",3);
 child(SLOT_ORIGIN,SLOT_RIGHT+1,NULL,0);child(SLOT_RIGHT,0,"tag_right",4);
}
static void check(void){
 float frame[12];
 GscTreeModel model={0};
 assert(G_Cod1VehicleScriptTree(&car,&model)&&model.revision==serverRevision);
 assert(!cod1EntityLinkBusy&&!cod1EntityLinkCancelled);
 assert(G_Cod1VehicleSeatBinding(&cod1EntityLinks[0].owner,&car,&model,2)==19);
 {
  GscEntityRef parent={0};
  assert(G_Cod1PassengerVehicleLink(&cod1EntityLinks[0].owner,&parent)==19&&EntityLinkSame(&car,&parent));
  assert(G_Cod1PassengerVehicleLink(&actors->owner,&parent)==41&&EntityLinkSame(&car,&parent));
  actors->scriptedAux.link=FRESH_LINK_UNATTACHED;
  assert(!G_Cod1PassengerVehicleLink(&actors->owner,&parent));
  actors->scriptedAux.link=FRESH_LINK_ATTACHED;
  ++actors->scriptedAux.revision;
  assert(G_Cod1PassengerVehicleLink(&actors->owner,&parent)==41);
  ++cod1EntityLinks[SLOT_LEFT].actorBinding;
  assert(G_Cod1PassengerVehicleLink(&actors->owner,&parent)==42);
  --actors->scriptedAux.revision;
  assert(!G_Cod1PassengerVehicleLink(&actors->owner,&parent));
  --cod1EntityLinks[SLOT_LEFT].actorBinding;
  ++cod1EntityLinks[SLOT_LEFT].actorSerial;
  assert(!G_Cod1PassengerVehicleLink(&actors->owner,&parent));
  --cod1EntityLinks[SLOT_LEFT].actorSerial;
  assert(!G_Cod1PassengerVehicleLink(&cod1EntityLinks[SLOT_ORIGIN].owner,&parent));
  ++cod1EntityLinkParents[CAR].generation;
  assert(!G_Cod1PassengerVehicleLink(&actors->owner,&parent));
  assert(!G_Cod1PassengerVehicleLink(&cod1EntityLinks[0].owner,&parent));
  --cod1EntityLinkParents[CAR].generation;
  assert(EntityLinkSame(&parent,&car));
 }
 assert(EntityLinkScripted(actors)&&EntityLinkScripted(actors+1));
 assert(!cod1EntityLinks[SLOT_ORIGIN].named&&!cod1LinkTags[SLOT_ORIGIN].vehicle);
 assert(EntityLinkParentFrame(&actors[1].owner,&car,cod1LinkTags+SLOT_RIGHT,0,frame));
 assert(fabsf(frame[11]-30.0f-(float)serverRevision)<0.001f);
}
static C1EntityLink prior[MAX_GENTITIES];
static C1LinkTag tags[MAX_GENTITIES];
static void retained(int tree){
 const GscEntityRef *ref=&car;
 GscVehicleRow*r=gscVehicles;
 GscVehicleBodyReceipt*b=gscVehicleBodies+CAR,saved;
 gentity_t*e=g_entities+CAR;
 GscTreeModel model;
 C1LinkTag *tag=cod1LinkTags+SLOT_RIGHT;
 float frame[12],unchanged[12];
 int i;
 prepare();
 if(tree){assert(choose(41));r->treeCursor=serverCursor=101;}
 e->health=0;
 @HANDOFF@
 b->published=1;memset(r,0,sizeof(*r));
 assert(!G_Cod1VehicleScriptTree(ref,&model));
 assert(EntityLinkParentFrame(&actors[1].owner,ref,tag,0,frame));
 assert(fabsf(frame[11]-30.0f-(float)serverRevision)<0.001f);
 assert(!G_Cod1VehicleBodyTag(ref,&tag->model,tag->name,-1,NULL));
 assert(!G_Cod1VehicleBodyTag(ref,&tag->model,tag->name,b->boneCount,NULL));
 saved=*b;
 memset(unchanged,0x55,sizeof(unchanged));
 for(i=1;i<=19;i++){
  memcpy(frame,unchanged,sizeof(frame));
  switch(i){
  case 1:b->published=0;break;
  case 2:b->owner.generation++;break;
  case 3:b->treeRevision++;break;
  case 4:b->topology++;break;
  case 5:b->serial++;break;
  case 6:b->modelIndex++;break;
  case 7:b->treeCursor++;break;
  case 8:b->model[0]=0;break;
  case 9:b->treeSpace.definition++;break;
  case 10:bad=8;break;
  case 11:case 12:case 13:case 14:bad=i-10;break;
  default:bad=i+16;break;
  }
  assert(!EntityLinkParentFrame(&actors[1].owner,ref,tag,0,frame));
  assert(!memcmp(frame,unchanged,sizeof(frame)));
  bad=0;*b=saved;memset(r,0,sizeof(*r));
  memcpy(e->r.currentOrigin,b->origin,12);gscVehicleBankEpoch=car.epoch;
 }
 r->present=1;r->serial=98;r->owner=car;r->owner.generation++;
 assert(EntityLinkParentFrame(&actors[1].owner,ref,tag,0,frame));
 memset(b,0,sizeof(*b));
}
int main(void){
 int i;
 _set_error_mode(_OUT_TO_STDERR);
 _set_abort_behavior(0,_WRITE_ABORT_MSG|_CALL_REPORTFAULT);
 prepare();check();
 memcpy(prior,cod1EntityLinks,sizeof(prior));memcpy(tags,cod1LinkTags,sizeof(tags));
 probes=0;assert(choose(41)&&serverRevision==5);
#ifdef CHECK_OLD_LINKS
 assert(!EntityLinkScripted(actors)&&!EntityLinkScripted(actors+1));
 assert(!memcmp(tags,cod1LinkTags,sizeof(tags))&&!probes);
 puts("Reproduced stale parent revision on first tree selection");
 return 0;
#endif
 assert(probes==3);check();
 gscVehicles->treeCursor=serverCursor=101;
 probes=0;assert(choose(41)&&!probes&&serverRevision==5&&gscVehicles->treeCursor==101);check();
 assert(choose(42)&&serverRevision==10&&!gscVehicles->treeCursor);check();
 assert(choose(0)&&serverRevision==15&&!gscVehicles->treeSpace.definition);check();
 assert(choose(43)&&serverRevision==20);check();
 assert(!memcmp(prior,cod1EntityLinks,sizeof(prior)));
 tags[0].model.revision=tags[SLOT_LEFT].model.revision=tags[SLOT_RIGHT].model.revision=20;
 assert(!memcmp(tags,cod1LinkTags,sizeof(tags)));
 for(i=1;i<=21;i++){
  C1LinkTag*t=cod1LinkTags+SLOT_RIGHT;
  prepare();
  switch(i){
  case 9:t->vehicle=0;break;
  case 10:t->model.key.generation++;break;
  case 11:t->model.key.lease++;break;
  case 12:t->model.topology++;break;
  case 13:t->model.revision++;break;
  case 14:t->index++;break;
  case 15:memset(t->name,'X',sizeof(t->name));break;
  case 16:cod1EntityLinks[SLOT_RIGHT].owner.generation++;break;
  case 17:cod1EntityLinks[SLOT_RIGHT].parent.generation++;break;
  case 18:cod1EntityLinkParents[CAR].epoch++;break;
  case 19:cod1EntityLinks[SLOT_RIGHT].next=MAX_GENTITIES+1;break;
  case 20:cod1EntityLinks[SLOT_ORIGIN].next=SLOT_ORIGIN+1;break;
  case 21:cod1EntityLinks[SLOT_RIGHT].owner.slot--;break;
  default:bad=i;break;
  }
  memcpy(prior,cod1EntityLinks,sizeof(prior));memcpy(tags,cod1LinkTags,sizeof(tags));
  assert(!choose(44)&&!cod1EntityLinkBusy&&!cod1EntityLinkCancelled);
  assert(!memcmp(prior,cod1EntityLinks,sizeof(prior))&&!memcmp(tags,cod1LinkTags,sizeof(tags)));
 }
 prepare();cod1EntityLinkHeads[CAR]=0;
 assert(choose(41)&&!probes);
 retained(0);retained(1);
 puts("PASS passenger links, player seat, tree changes, 21 failed transactions, retained bodies and 38 stale tag reads");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--before", action="store_true", help="reproduce stale bindings on the old host")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    if args.before:
        flags.append("/DCHECK_OLD_LINKS")
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path/"gate.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DGAMEDLL", "/DCOD1_GSC_TEST_WIP=1",
                        "/DCOD1_GSC_R216_GAMEPLAY_WIP=1", "/I", GAME, "/I", GAME/"cod1_gsc",
                        "/I", ROOT/"src/game", "/I", ROOT/"src/game/cod1_gsc",
                        "gate.c", "/link", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path/"gate.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
