"""Check map and course prediction rollback against the live Actor sources.

Use the small tree and note marker from E0392. The allocation, face frame,
clip lookup and physical phase are test inputs. Snapshot, sparse clocks,
map row review, journal application and restoration use campaign code.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, CAMPAIGN

GAME = Path("src/game")
HISTORY = ROOT / "docs/optimization/native-game-runtime/evidence/iteration-0390"

PHASE = r"""
static cod1ActorRecord_t cod1Actors[COD1_ACTOR_CAPACITY];
gentity_t g_entities[MAX_GENTITIES];
level_locals_t level;
static uint64_t cod1EntityEpoch=77;
static int cod1EntityReady=1,stale;
static cod1ActorReadPhase_t supplied;
static int ActorLeaseValid(const cod1ActorLease_t*l){return l->serial==19&&!stale;}
static int ActorOverlap(const void*p,size_t n,const void*q,size_t m){
 return p&&q&&n&&m&&(uintptr_t)p<(uintptr_t)q+m&&(uintptr_t)q<(uintptr_t)p+n;
}
int G_Cod1GscReservePhase(uint64_t runtime,uint64_t generation,cod1ActorReadPhase_t*out){
 if(runtime!=18||generation!=supplied.generation)return 0;
 *out=supplied;
 return 1;
}
"""
BANK = r"""
static struct {
 struct {uint64_t tree,record;} projection[COD1_ACTOR_CAPACITY];
 struct {int used;} deferred[COD1_ACTOR_CAPACITY];
 int closing,poseBusy,moving;
}cod1MapTrees;
typedef struct {int selected,scripted,poisoned,tick;uint64_t identity,runtime,catalog;cod1ActorLease_t lease;} C1FaceFrame;
static C1FaceFrame cod1FaceFrames[COD1_ACTOR_CAPACITY];
static int ActorDeathLifetime(const cod1ActorRecord_t*a){return !a->alive&&a->nativeDataInitialized;}
static const c1XAnimTree_t*ActorMapTreeForLease(const cod1ActorLease_t*l){
 C1ActorXAnim*x=&cod1ActorXAnim[l->actorIndex];
 return memcmp(&x->lease,l,sizeof(*l))?NULL:&x->tree;
}
typedef unsigned C1MapClipRead;
static int ActorMapClipRead(unsigned n,uint64_t epoch,C1MapClipRead*out){
 *out=n;return n>0&&n<C1GA_COUNT&&epoch==77;
}
static struct {const c1anm14Metadata_t*metadata[C1GA_COUNT];}cod1LocoResources;
"""
CASE = r"""
static void map_placement(void){
 c1XAnimTxn_t tx;
 o=cod1ActorXAnim;o->lease=r->lease;o->identity=notify.ownerIdentity;
 assert(C1XAnimInit(&o->tree,cod1GenericDefinitions,&cod1GenericTopology));
 assert(C1XAnimStart(&tx,&o->tree));
 assert(C1XAnimEnsure(&tx,1,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS));
 for(unsigned i=0;i<tx.count;i++){
  c1XAnimRow_t*row=&tx.changes[i].row;
  unsigned n=tx.changes[i].ordinal;
  row->server=nodes[n];row->flag=notify.flags[n];row->registrationGeneration=notify.generation[n];
 }
 assert(C1XAnimCommit(&tx));
 assert(o->tree.live==2&&C1XAnimPublish(&o->tree));
 cod1LocoResources.metadata[1]=&metadata;
 cod1GenericMapOwner.program=700;
 C1FaceFrame*f=cod1FaceFrames;
 f->selected=f->scripted=1;f->identity=o->identity;f->lease=o->lease;f->tick=r->tick;
 f->runtime=r->runtime;f->catalog=r->catalog;
 supplied.actorSerial=r->lease.serial;supplied.treeIdentity=o->identity;
 supplied.selection=5;supplied.selectedFrame=frame-1;
 ActorMapFaceProject(0);
 assert(!ActorXAnimAcquire(r)&&ActorMapFaceBound(0));
}
static void verify_owner(int map){
 assert(ActorPredictionTree(r)==o);
 if(map){
  assert(ActorMapFaceBound(0));
  assert(!o->importChecked&&!o->importedRevision&&!o->commandBaseValid&&!o->closureBaseValid);
  assert(cod1MapTrees.projection[0].tree==o->tree.revision);
  assert(cod1MapTrees.projection[0].record==r->revision);
 }else assert(o->importChecked&&o->importedRevision==r->revision);
}
static void rollback(int map){
 c1XAnimTxn_t tx;
 cod1ActorRecord_t*a=cod1Actors;
 cod1ActorReadPhase_t phase;
 uint64_t topology;
 c1XAnimHandle_t old,temp;
 memset(&supplied,0,sizeof(supplied));supplied.epoch=77;supplied.generation=frame;
 memset(nodes,0,sizeof(nodes));memset(&notify,0,sizeof(notify));memset(names,0,sizeof(names));
 memset(r,0,sizeof(*r));memset(a,0,sizeof(*a));
 a->nativeDataInitialized=a->dataInitialized=1;a->dobj.present=1;a->dobj.summary.topologySerial=321;
 a->nativeMode264=4;a->defaults.lifeWords[9]=177;
 g_entities[46].r.currentOrigin[1]=.25f;
 SetUp(map);
 verify_owner(map);
 assert(ActorReservePhysical(r,frame,&phase,&topology)&&topology==321);
 if(map){
  nodes[1].phase=.5f;assert(!ActorReserveBegin(r,o,&phase,topology));nodes[1].phase=.125f;
  notify.pendingTick[1]=2;assert(!ActorReserveBegin(r,o,&phase,topology));notify.pendingTick[1]=0;
 }
 assert(ActorReserveBegin(r,o,&phase,topology));
 assert(!ActorReserveBegin(r,o,&phase,topology)&&!ActorReserveEnd(r,frame+1));
 old=C1XAnimHandle(&o->tree,1);
 Step(1,.1925f);Step(0,.375f);verify_owner(map);
 assert(C1XAnimStart(&tx,&o->tree));
 assert(C1XAnimRemoveLeaf(&tx,1));
 for(unsigned i=2;i<26;i++){
  c1XAnimRow_t*row=C1XAnimEnsure(&tx,i,C1XANIM_SERVER,C1XANIM_ZERO_ANCESTORS);
  assert(row);row->server.rate=1;row->server.currentWeight=1;row->server.phase=.5f;
 }
 assert(ActorReserveClock(r,frame,&tx));C1XAnimDiscard(&tx);
 assert(o->tree.live==25&&cod1ActorReserve.count==26&&!notify.nameCount);
 temp=C1XAnimHandle(&o->tree,2);verify_owner(map);
 a->nativeMode264=6;a->defaults.lifeWords[9]=999;g_entities[46].r.currentOrigin[1]=91;
#define STALE(x) do{(x)++;assert(!ActorReserveEnd(r,frame));(x)--;assert(C1XAnimResolve(&o->tree,temp));}while(0)
 STALE(stale);STALE(a->dobj.summary.topologySerial);STALE(r->lease.serial);STALE(r->tick);
 STALE(notify.ownerIdentity);STALE(notify.pending[2]);STALE(cod1GenericReceipt);
 if(map){
  STALE(supplied.selection);STALE(supplied.selectedFrame);STALE(supplied.treeIdentity);
  STALE(cod1FaceFrames[0].poisoned);STALE(cod1MapTrees.projection[0].tree);
  STALE(cod1MapTrees.projection[0].record);STALE(o->importChecked);STALE(cod1MapTrees.moving);
 }
#undef STALE
 assert(ActorReserveEnd(r,frame));verify_owner(map);
 assert(!ActorReserveEnd(r,frame)&&G_Cod1ActorReserveSettled());
 assert(!C1XAnimResolve(&o->tree,old)&&!C1XAnimResolve(&o->tree,temp));
 assert(o->tree.live==2&&!memcmp(original,nodes,sizeof(nodes)));
 assert(notify.nameCount==1&&!strcmp(ActorGenericName(r,1),"saved")&&notify.generation[1]==42);
 assert(a->nativeMode264==4&&a->defaults.lifeWords[9]==177&&g_entities[46].r.currentOrigin[1]==.25f);
 assert(ActorReserveBegin(r,o,&phase,topology));
 ActorXAnimRetire(0);assert(!cod1ActorReserve.record&&cod1ActorReserve.revoked);
 ActorReserveClear();
}
int main(void){
 rollback(0);rollback(1);
 puts("PASS course and map tree rollback, partial and full clock, 26 ordinals, pose, notification, stale owners and retirement");
 return 0;
}
"""

def actor(name, first="", end=None):
    k = GAME / "gsc_host" / ("g_cod1_actor_" + name + ".inc")
    source = CAMPAIGN / k
    text = (source if source.is_file() else ROOT / k).read_text(encoding="utf-8")
    i = text.index(first)
    return text[i:text.index(end, i) if end else None]


def source():
    old = (HISTORY / "reserve_probe.c").read_text(encoding="utf-8")
    before, sample = old.split('#include "reserve_bodies.inc"')
    sample = sample[:sample.index("static void Reorder")]
    sample = sample.replace("SetUp(void)", "SetUp(int map)")
    sample = sample.replace("    o=ActorXAnimAcquire(r);",
                            "    if(map){cod1NativeAnimEnabled=0;map_placement();return;}\n    o=ActorXAnimAcquire(r);")
    return "\n".join((
        before, '#include "g_cod1_actor_read_phase.h"', '#include "g_cod1_actor_bootstrap.h"',
        actor("registry", "", "/* GAME 57230, 57550"),
        PHASE,
        actor("generic_host", "", '#include "g_cod1_actor_pose_read.h"'),
        actor("notify_names", "static const char actorGenericEmptyName", "static int ActorGenericNamesEqual"),
        actor("generic_host", "static C1GARecord cod1GenericActors", "static c1ago14Prepared_t"),
        actor("generic_host", "static c1agf14Topology_t cod1GenericTopology", "static GscAnimationCatalogEntry"),
        actor("generic_host", "static uint64_t cod1GenericEpoch", "static int cod1PlacedBankBusy"),
        actor("xanim", "", "/* A pure metadata publication"),
        actor("xanim", "static int ActorXAnimCommandNamesCurrent", '#include "g_cod1_actor_reserve.inc"'),
        actor("reserve", "", "/* LerpPosition owns"),
        actor("reserve", "static void ActorReserveRetire", "static int ActorReserveCommitCommand"),
        actor("face_frame", "static void ActorXAnimFrameMirror", "static int ActorXAnimFrameCommit"),
        BANK,
        actor("placed_init", "typedef struct {\n C1MapClipRead clip;", "static C1MapSetReview *cod1MapReview"),
        actor("placed_init", "static int ActorMapReviewRow(", "/* Map startup only."),
        actor("placed_init", "static int ActorMapFaceBound(", "static int ActorMapFaceCommand("),
        actor("map_clock", "static int ActorMapReserveBound(", "static int ActorMapClockRead("),
        "static void map_placement(void);", sample, CASE,
    ))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/O1", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "prediction.c").write_text(source(), encoding="utf-8")
        includes = [flag for src in (CAMPAIGN, ROOT)
                    for sub in ("", "gsc_host", "cod1_gsc") for flag in ("/I", src / GAME / sub)]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/DWIN32", "/D_CRT_SECURE_NO_WARNINGS", *includes, "prediction.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "prediction.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
