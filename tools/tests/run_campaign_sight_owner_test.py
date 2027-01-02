"""Check the read-only, path-bound sight owner and every callback boundary."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
typedef struct {int interrupt,cover,firstInit,returned;} Path;
typedef struct {int owner;Path*path;} C1MapPerception;
typedef int cod1ActorLease_t;
typedef struct {int valid,direction,tick,lease;float origin[3],forward[3];} C1ActorEyeCache;
typedef struct {struct {int serial;} avoidance77c;struct {int mounted;} turretMount;int alive;} Observer;
typedef struct {
 struct {int open;} clock;
 void*prior;int reading,*ref;
 Observer actor;
 C1ActorEyeCache cache;
} Pair;
typedef Pair C1SightPeer;
typedef struct {
 int sourcePose,scripted,jumper,poseRead;
 struct {int used;} genericBefore;
 int(*current)(void*);
 void*context;
 int buildingComposition;
} C1FActorTagCall;
static C1FActorTagCall*cod1FaceTagOperation;
static int cod1NativeDObjEnabled;
typedef struct {
 int checking,cancelled,initial,observer;
 C1MapPerception*update;
 Pair*pair;
 Observer actor;
 int now,target;
 C1ActorEyeCache cache;
 int*script;
 void*prior;
} C1ActorSight;
static C1ActorSight*cod1Sight;
static struct {int base;} cod1TurretWatches[2];
static int cod1SpawnControllerScope;
static int ready,moving,snapshot,scans,reads,providers,behavior,scopes,valid;
static int ActorSightCurrent(void*);
static int provider(void){
 ++providers;
 if(behavior==1)return 0;
 if(behavior==2)++moving;
 if(behavior==3)assert(!ActorSightCurrent(cod1Sight));
 if(behavior==6)valid=0;
 return 1;
}
static int ActorLookFence(void*p){int*query=p;return query&&*query==12&&provider()&&valid;}
static int ActorTargetScanCurrent(int init,int*observer){return init&&observer&&provider();}
static int ActorSpawnControllerCurrent(int*scope){return scope&&provider();}
static int ActorControllerScope(int owner){++scopes;return owner&&valid;}
static int ActorControllerCurrent(int owner){
 int ok;
 if(!ActorControllerScope(owner))return 0;
 ok=provider();return ActorControllerScope(owner)&&ok;
}
static int ActorMapPerceptionSnapshot(const C1MapPerception*p){
 ++scans;
 if(behavior==7&&p->path&&(p->path->interrupt||p->path->cover)){
  p->path->interrupt=p->path->cover=0;ready=0;return 1;
 }
 return (p->path?!p->owner:!!p->owner)&&ready;
}
static int ActorSightSame(const C1ActorSight*o,int returned){
 if(returned)assert(o->update&&o->update->owner&&!o->update->path&&!o->script&&!o->initial&&scopes>=2);
 ++reads;
 return !o->cancelled&&ready&&moving==snapshot&&
  (o->initial?!o->update:!o->update||ActorMapPerceptionSnapshot(o->update));
}
static int matrix,attack,watchOnRead;
static int ActorFaceTagMatrixRead(const int*ptr,const char*name,int now,float*m,int(*current)(void*),void*ctx,void*prior){
 int ref=*ptr;
 C1ActorSight*o=ctx;
 assert(o==cod1Sight&&now==o->now&&current==ActorSightCurrent);
 assert(!strcmp(name,"BIP01 HEAD")&&ref==(o->pair&&o->pair->reading?2:1));
 assert(prior==(ref==2?o->pair->prior:0));++matrix;
 if(attack==1)++moving;
 if(attack==2)o->cancelled=1;
 if(attack==3)return 0;
 if(watchOnRead)cod1TurretWatches[1].base=1;
 m[0]=(float)ref;return 1;
}
static int ActorEyeMatrixOrigin(const float*m,float*out){out[0]=m[0];return 1;}
static int ActorEyeHeading(const float*m,float*out){out[0]=-m[0];return 1;}
static unsigned statusReads,generation;
static int ActorFaceTagCurrent(const C1FActorTagCall*c){
 ++statusReads;
 return c==cod1FaceTagOperation&&generation==17;
}
/* A sight-only call cannot use the GetEye owner. */
static int ActorMapEyeTagStep(C1FActorTagCall*c){(void)c;assert(0);return 0;}
/* production */
static int eyes(C1ActorSight*o,int local,int*observed){
 int ref=1;
 const int*l=&ref;
 float matrix[16];
 C1ActorEyeCache eye,other={0};
 int held=local&&ActorSightSynchronous(o);
 if(!ActorSightCurrent(o))return 0;
 if(o->pair&&!ActorSightPeerEye(o,&other,&held))goto done;
 /* observer */
 *observed=(int)(eye.origin[0]+other.origin[0]);return 1;
done:
 return 0;
}
static void eyeCases(void){
 int count=0,saved=0;
 for(int route=0;route<11;route++)for(int peer=0;peer<2;peer++)
 for(int miss=0;miss<25;miss++)for(attack=0;attack<4;attack++){
  Path path={0};
  C1MapPerception p={0,&path};
  Pair pair={0};
  int query=12,readCount[2],matrixCount[2],providerCount[2],hit[2],value[2]={0};
  C1ActorSight o={0};
  o.now=100;o.target=2;o.update=&p;o.pair=peer?&pair:NULL;cod1Sight=&o;
  pair.ref=&o.target;pair.actor.alive=1;
  path.interrupt=route==1;path.cover=route==2;cod1TurretWatches[0].base=route==3;
  o.actor.avoidance77c.serial=route==4;o.actor.turretMount.mounted=route==5;
  pair.actor.turretMount.mounted=route==6;pair.prior=route==7?&path:NULL;pair.actor.alive=route!=8;
  if(route==9){o.script=&query;o.update=NULL;}
  if(route==10){p.owner=1;p.path=NULL;}
  int local=route==0||(!peer&&route>=6&&route<=8);
  assert(ActorSightSynchronous(&o)==local);
  for(int which=0;which<2;which++){
   int bad=which?miss/5:miss%5;
   C1ActorEyeCache*c=which?&pair.cache:&o.cache;
   c->valid=bad!=1;c->direction=bad!=2;c->tick=o.now-(bad==3);c->lease=which+1+(bad==4);
   c->origin[0]=(float)(which+1);
  }
  for(int mode=0;mode<2;mode++){
   o.cancelled=matrix=moving=snapshot=reads=providers=scans=behavior=0;valid=ready=1;
   hit[mode]=eyes(&o,mode,value+mode);
   assert(!pair.reading&&!o.checking);
   readCount[mode]=reads;matrixCount[mode]=matrix;providerCount[mode]=providers;
  }
  assert(hit[0]==hit[1]&&value[0]==value[1]&&matrixCount[0]==matrixCount[1]);
  assert(providerCount[0]==providerCount[1]&&readCount[1]<=readCount[0]);
  assert(local||readCount[1]==readCount[0]);
  assert(hit[1]==(!attack||!matrixCount[1]));
  if(hit[1])assert(value[1]==1+peer*2&&matrixCount[1]==!!(miss%5)+(peer&&miss/5));
  if(local&&!matrixCount[1])assert(readCount[1]==1&&readCount[0]==2+peer);
  if(local&&peer&&!attack&&miss>=5&&!(miss%5))assert(readCount[1]==2);
  saved+=readCount[0]-readCount[1];++count;
 }
 cod1TurretWatches[0].base=0;
 assert(saved>0);
 /* A previously local peer may install a watch during a matrix read. */
 {
  Path path={0};
  C1MapPerception p={0,&path};
  Pair pair={0};
  C1ActorSight o={0};
  C1ActorEyeCache eye={0};
  int held=1;
  o.now=100;o.update=&p;o.pair=&pair;o.target=2;cod1Sight=&o;
  pair.ref=&o.target;pair.actor.alive=1;
  ready=valid=watchOnRead=1;attack=moving=snapshot=reads=behavior=0;
  assert(ActorSightSynchronous(&o)&&ActorSightCurrent(&o));
  assert(ActorSightPeerEye(&o,&eye,&held)&&!held&&!pair.reading&&reads==3);
  watchOnRead=cod1TurretWatches[1].base=0;
 }
 for(int edit=0;edit<16;edit++){
  Path path={0};C1MapPerception p={0,&path};C1ActorSight o={0};
  C1FActorTagCall c={2,1,0,0,{1},ActorSightCurrent,&o};
  cod1FaceTagOperation=&c;o.update=&p;cod1Sight=&o;
  if(edit==1)c.sourcePose=3;
  if(edit==2)c.scripted=0;
  if(edit==3)c.jumper=1;
  if(edit==4)c.poseRead=1;
  if(edit==5)c.genericBefore.used=0;
  if(edit==6)c.current=NULL;
  if(edit==7)c.context=NULL;
  if(edit==8)cod1FaceTagOperation=NULL;
  cod1NativeDObjEnabled=edit==9;
  o.cancelled=edit==10;o.checking=edit==11;o.initial=edit==12;
  path.interrupt=edit==13;path.cover=edit==14;
  cod1TurretWatches[1].base=edit==15;
  assert(ActorMapSightEnclosed(&c)==(edit==0));
 }
 cod1TurretWatches[1].base=0;cod1FaceTagOperation=NULL;cod1Sight=NULL;
 printf("PASS %d cached and fresh eyes, matrix mutations, owner changes, provider counts and enclosed pose guards\n",count);
}
static int external(void*ctx){
 ++providers;
 if(behavior==1)return 0;
 if(behavior==2)++generation;
 if(behavior==3)cod1FaceTagOperation=NULL;
 return 1;
}
static int referenceFence(C1FActorTagCall*c){
 return ActorFaceTagCurrent(c)&&c->current(c->context)==1&&ActorFaceTagCurrent(c);
}
static int tagSequence(C1FActorTagCall*c,int cold,int change,int reference){
 int(*fence)(C1FActorTagCall*)=reference?referenceFence:ActorFaceTagFence;
 if(!fence(c))return 0;
 if(cold){
  c->buildingComposition=1;
  if(change==1)++generation;
  if(change==2)++moving;
  if(change==3)cod1FaceTagOperation=NULL;
 }
 if((reference||!ActorFaceTagStartHeld(c))&&!fence(c))return 0;
 if(change==4)++generation;
 if(change==5)++moving;
 if(change==6)cod1FaceTagOperation=NULL;
 return fence(c);
}
static void tagFences(void){
 int count=0,skipped=0;
 for(int route=0;route<15;route++)for(int cold=0;cold<2;cold++)
 for(int change=0;change<7;change++)for(behavior=0;behavior<4;behavior++){
  Path path={0};
  C1MapPerception p={0,&path};C1ActorSight o={0};Pair pair={0};
  C1FActorTagCall c={2,1,0,0,{1},ActorSightCurrent,&o};
  int ok[2],calls[2],checks[2],same[2],q=12;
  cod1Sight=&o;o.update=&p;
  path.cover=route==1;path.interrupt=route==2;cod1TurretWatches[0].base=route==3;
  o.actor.avoidance77c.serial=route==4;o.actor.turretMount.mounted=route==5;
  if(route==6){p.owner=1;p.path=NULL;}
  if(route==7){o.script=&q;o.update=NULL;}
  if(route==8){o.initial=1;o.update=NULL;}
  if(route==9){c.current=external;}
  if(route>=10&&route<=13){
   o.pair=&pair;pair.actor.alive=route!=10;pair.prior=route==11?&path:NULL;
   pair.actor.turretMount.mounted=route==12;
  }
  c.poseRead=route==14;
  int local=route==0||route==13;
  for(int m=0;m<2;m++){
   o.cancelled=o.checking=moving=snapshot=scans=reads=providers=statusReads=0;
   valid=ready=1;generation=17;c.buildingComposition=0;cod1FaceTagOperation=&c;
   assert(ActorMapSightEnclosed(&c)==local);
   ok[m]=tagSequence(&c,cold,change,m);
   calls[m]=providers;checks[m]=statusReads;same[m]=reads;
   assert(!o.checking);
   if(local)assert(ok[m]==(!change||(!cold&&change<4)));
   if(route==9&&behavior)assert(!ok[m]);
  }
  assert(ok[0]==ok[1]&&calls[0]==calls[1]);
  if(!local)assert(checks[0]==checks[1]&&same[0]==same[1]);
  else if(cold)assert(checks[0]<=checks[1]&&same[0]==same[1]);
  else if(!change){
   assert(!calls[0]&&checks[0]==2&&same[0]==2&&checks[1]==6&&same[1]==3);
   ++skipped;
  }
  ++count;
 }
 cod1TurretWatches[0].base=0;cod1FaceTagOperation=NULL;cod1Sight=NULL;
 assert(skipped>0);
 printf("PASS %d tag fences, cold loads, owner mutations and callback counts\n",count);
}
int main(void){
 int count=0,controller=0;
 eyeCases();tagFences();
 for(unsigned mask=0;mask<128;mask++)for(unsigned source=0;source<6;source++)
 for(int mutate=0;mutate<6;mutate++){
  Path path={mask&1,mask&2,mask&4,mask&8};
  Pair pair={{mask&16},(mask&32)?&path:NULL};
  C1MapPerception p={source==1||source==5,source==1?NULL:&path};
  C1ActorSight o={0};
  int callback=source==1||source==2||source==3;
  o.initial=source==2||source==4;
  o.update=source==2||source==3?NULL:&p;
  o.pair=(mask&64)?&pair:NULL;cod1Sight=&o;
  valid=1;scopes=0;behavior=mutate;ready=mutate!=4;moving=mutate==5;snapshot=0;reads=scans=providers=0;
  {int expected=source<=3&&ready&&!moving&&(!callback||!mutate);
   assert(ActorSightCurrent(&o)==expected);}
  assert(!o.checking);
  assert(providers==(source<=3&&mutate<4&&callback));
  if(!source&&mutate<4){
   if(path.interrupt||path.cover)assert(reads==2&&scans==3);
   else assert(reads==1&&scans==1);
  }
  if(source==1&&mutate<4){
   assert(reads==(mutate==1?1:2)&&scans==(mutate?1:2));
   assert(scopes==2);
   ++controller;
  }
  ++moving;
  assert(!ActorSightCurrent(&o)&&!o.checking);
  o.checking=1;assert(!ActorSightCurrent(&o)&&o.cancelled);o.checking=0;
  cod1Sight=NULL;assert(!ActorSightCurrent(&o)&&!ActorSightCurrent(NULL));++count;
 }
 /* A provider that drops its path role is still fenced on return. */
 for(int i=0;i<2;i++){
  Path path={i,!i};
  C1MapPerception p={0,&path};
  C1ActorSight o={0};
  o.update=&p;cod1Sight=&o;reads=scans=moving=snapshot=0;ready=1;behavior=7;
  assert(!ActorSightCurrent(&o)&&!o.checking&&reads==1&&scans==2);
 }
 behavior=0;
 for(int i=0;i<4;i++){
  Path path={0};
  C1MapPerception p={0,&path};
  C1ActorSight o={0};
  o.update=&p;cod1Sight=&o;reads=scans=providers=moving=snapshot=0;ready=valid=1;
  if(i<2)cod1TurretWatches[i].base=1;
  o.actor.avoidance77c.serial=i==2;
  assert(ActorSightCurrent(&o)&&!o.checking&&!providers);
  assert(i==3?(reads==1&&scans==1):(reads==2&&scans==3));
  ++moving;
  assert(!ActorSightCurrent(&o)&&!o.checking);
  cod1TurretWatches[0].base=cod1TurretWatches[1].base=0;
 }
 for(int edit=0;edit<7;edit++){
  C1ActorSight o={0};int query=12;
  o.script=&query;cod1Sight=&o;valid=1;providers=reads=scans=0;
  ready=edit!=4;behavior=edit;moving=edit==5;snapshot=0;
  assert(ActorSightCurrent(&o)==(edit==0));
  assert(providers==(edit!=4&&edit!=5)&&!scans&&!o.checking);
  assert(o.cancelled==(edit==3));cod1Sight=NULL;
 }
 puts("PASS CanSee owner checks around the VM provider, mutations and reentry");
 for(int i=0;i<256;i++){
  C1MapPerception p={i+1,NULL};
  C1ActorSight o={0};
  o.update=&p;cod1Sight=&o;moving=snapshot=i;ready=1;
  for(behavior=0;behavior<=6;behavior+=6){
   valid=1;scopes=scans=providers=0;
   assert(ActorSightCurrent(&o)==!behavior);
   assert(scopes==2&&providers==1&&scans==(behavior?1:2));
   valid=1;scopes=scans=providers=0;
   assert(ActorMapPerceptionCurrent(&p)==!behavior);
   assert(scopes==2&&providers==1&&scans==(behavior?1:2));
   valid=0;scopes=scans=providers=0;
   assert(!ActorSightCurrent(&o)&&scopes==1&&!providers);
   assert(!ActorMapPerceptionSame(&p)&&scopes==2&&!providers);
   valid=1;
   assert(ActorMapPerceptionSame(&p)&&scopes==3&&!providers);
  }
 }
 puts("PASS standalone reads and 1024 provider calls with two live controller checks each");
 printf("PASS %d path and provider cases, %d controller calls, post-callback mutations and reentry\n",count,controller);
 return 0;
}
"""


def function(text, name):
    start = text.index("static int " + name + "(")
    return text[start:text.index("\n}", start) + 2]


def check_pose_callers(pose, tags):
    """A local sight sample may reuse only the enclosing matrix checks."""
    overlay = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
    source = (overlay / "g_cod1_actor_source_tags.inc").read_text(encoding="utf-8")
    direct = function(pose, "ActorMapPhysicalPose")
    alternate = function(pose, "ActorFacePhysicalPose")
    assert direct.index("c->sourcePose=3") < direct.index("ActorMapSightPose(")
    assert alternate.index("c->sourcePose>1") < alternate.index("ActorFaceModelPose(")
    assert "ActorSourceTagSample(" in function(tags, "ActorFaceModelPose")
    route = function(source, "ActorSourceTagSample")
    assert route.index("c->sourcePose==2&&ActorMapSightUpdate()") < route.index("ActorMapSightPose(")
    # Any additional caller of this private chain needs its own review.
    names = (b"ActorFaceModelPose", b"ActorSourceTagSample", b"ActorMapSightPose")
    token = rb"(" + b"|".join(names) + rb")"
    hosts = {p.name: p for folder in (HOST, overlay) for p in folder.iterdir()
             if p.suffix in (".inc", ".c", ".h")}
    calls = []
    for path in hosts.values():
        data = path.read_bytes()
        if not any(n in data for n in names):
            continue
        data = re.sub(rb"/\*.*?\*/|//[^\n]*", b"", data, flags=re.DOTALL)
        data = re.sub(rb"\bstatic\s+int\s+" + token + rb"\s*\(", b"", data)
        calls.extend(re.findall(rb"\b" + token + rb"\b", data))
    assert sorted(calls) == [b"ActorFaceModelPose"] * 2 + [b"ActorMapSightPose"] * 2 + [b"ActorSourceTagSample"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    sight = (HOST / "g_cod1_actor_spawn_sight.inc").read_text(encoding="utf-8")
    sense = (HOST / "g_cod1_actor_map_perception.inc").read_text(encoding="utf-8")
    controller = (ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_scripted_controller.inc").read_text(encoding="utf-8")
    pose = (HOST / "g_cod1_actor_map_sight_pose.inc").read_text(encoding="utf-8")
    tags = (ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_face_tags.inc").read_text(encoding="utf-8")
    check_pose_callers(pose, tags)
    before, after = function(tags, "ActorFaceTagMatrixRead").split("ActorFaceModelPose(c,r,facial,&pose)")
    assert before.index("ActorFaceTagStart(c,facial)") < before.index("ActorFaceTagResource(c)")
    assert "if(!r||(!ActorFaceTagStartHeld(c)&&!ActorFaceTagLookupFence(c))||" in before
    assert before.index("ActorFaceTagResource(c)") < before.index("!ActorFaceTagLookupFence(c)")
    lookup = function(tags, "ActorFaceTagLookupFence")
    assert "!c->buildingComposition&&c->sourcePose==3&&c->current==ActorLookFence" in lookup
    assert lookup.index("ActorMapEyeTagInputsHeld(c)){") < lookup.index("return ActorMapEyeTagStep(c);")
    assert "return ActorFaceTagFence(c);" in lookup
    assert tags.count("ActorFaceTagLookupFence(") == 2
    assert function(tags, "ActorFaceTagStart").rstrip().endswith("if(!ActorFaceTagFence(c))return 0;\n return 1;\n}")
    resource = tags[tags.index("static C1FActorTagResource *ActorFaceTagResource("):]
    resource = resource[:resource.index("\n}")]
    assert resource.index("!c->actorBefore.modelComposition.descriptorCount") < resource.index("for(i=0;")
    assert resource.index("c->models[i]=ActorFaceTagRead(") < resource.index("if(!c->models[i]||")
    assert resource.index("if(!c->models[i]||") < resource.index("ActorFaceTagAssemble(")
    assert resource.index("return slot;") < resource.index("c->buildingComposition=1;")
    assert resource.index("c->buildingComposition=1;") < resource.index("ActorFaceTagPart(")
    assert resource.index("ActorFaceTagAssemble(") < resource.index("!ActorFaceTagFence(c)")
    assert resource.count("c->models[i]=") == 1
    assert after.index("!ActorFaceTagFence(c)") < after.index("memcpy(out,matrix,64)")
    sample = function(sight, "ActorSightSample")
    assert sample.index("held=ActorSightSynchronous(o)") < sample.index("if(!ActorSightCurrent(o)")
    assert sample.index("if(!ActorSightCurrent(o)") < sample.index("ActorSightPeerEye(o,&other,&held)")
    observer = sample[sample.index(" eye=o->cache;"):sample.index(' why="fog";')]
    assert observer.index("held=0") < observer.index("ActorFaceTagMatrixRead")
    assert "ActorSightCurrent(o)" in sample[sample.index(' why="fog";'):]
    core = function(pose, "ActorMapSightPose")
    assert core.count("!enclosed&&!ActorFaceTagFence(c)") == 2
    assert "enclosed=ActorMapSightEnclosed(c)" in core
    before, after = function(controller, "ActorControllerCurrent").split("o->current(o->context)")
    assert "ActorControllerScope(o)" in before and "ActorControllerScope(o)" in after
    same = function(sight, "ActorSightSame")
    assert same.index("ActorMapPerceptionSnapshot(o->update)") < same.index("ActorSightObserverClock(o,c,returned)")
    check = function(sight, "ActorSightCurrent")
    assert check.index("ActorSightSame(o,0)") < check.index("ActorControllerCurrent(o->update->owner)") < check.index("ActorSightSame(o,controller)")
    assert sight.count("ActorSightSame(") == 3
    code = "\n".join((function(sense, "ActorMapPerceptionSame"),
                      function(sense, "ActorMapPerceptionCurrent"),
                      function(sight, "ActorSightLocalPath"), function(sight, "ActorSightSpawnReadOnly"),
                      function(sight, "ActorSightCurrent"),
                      function(sight, "ActorSightSynchronous"), function(sight, "ActorSightPeerEye"),
                      function(pose, "ActorMapSightEnclosed"),
                      function(tags, "ActorFaceTagFence"), function(tags, "ActorFaceTagStartHeld")))
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "owner.c").write_text(CHECK.replace("/* production */", code).replace("/* observer */", observer), encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "owner.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "owner.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
