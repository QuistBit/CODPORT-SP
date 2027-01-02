"""Differential publication checks for current GetEye and synchronous sight tags."""
import argparse
from pathlib import Path
import runpy
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
DEFAULT = ROOT / "src/game/gsc_host"


def between(text, start, end):
    a = text.index(start)
    return text[a:text.index(end, a)]


def fixture(read):
    eye = runpy.run_path(str(ROOT / "tools/tests/run_campaign_actor_eye_fence_test.py"))
    base = eye["fixture"](read)
    face = read(HOST / "g_cod1_actor_face_tags.inc")
    look = read(HOST / "g_cod1_actor_look_host.inc")
    goal = read(HOST / "g_cod1_actor_goal.inc")
    registry = read(HOST / "g_cod1_actor_registry.inc")
    sight = read(DEFAULT / "g_cod1_actor_spawn_sight.inc")
    pose = read(DEFAULT / "g_cod1_actor_map_sight_pose.inc")
    # Keep the actual nested eye provider, frame, cancellation and ownership checks.
    base = base[:base.index(" ok=patched?ActorFaceTagFence(&tag):original(&tag);")] + " return 1;\n}\n"
    base = base.replace(" int ok;\n memset(a,0", " memset(a,0")
    base = base.replace("} C1FActorTagCall;", " void*models[8];\n} C1FActorTagCall;")
    # The eye fixture already owns edits 1..60. Use a distinct publication edit.
    assert base.count("case 1:return 0;") == 1 and "case 101:" not in base
    base = base.replace("case 1:return 0;", "case 101:extra=target;break;\n  case 1:return 0;")
    base = base.replace("static int ActorMapSightEnclosed(const C1FActorTagCall*c){return c->sourcePose==2;}",
                        SIGHT + between(sight, "static int ActorSightLocalPath(", "static int ActorSightCurrent(")
                        + between(sight, "static int ActorSightSynchronous(", "static int ActorSightDeathTagLease(")
                        + between(pose, "static int ActorMapSightEnclosed(", "\n}") + "\n}\n")
    # Replace both test macros with the real storage implementation.
    macros = between(base, "#define ActorGoalBuffers(", "#define ActorLookPrivate(")
    assert macros.count("#define ActorGoalRanges(") == 1 and base.count(macros) == 1
    base = base.replace(macros,
                        STORAGE + between(registry, "static inline int ActorOverlap(",
                                          '#include "g_cod1_actor_scripted_lifecycle.inc"')
                        + between(goal, "static int cod1ActorGoalBusy", "static int ActorClockLease(") + "\n")
    base += between(look, "static int ActorMapEyeTagInputsHeld(", "\n}") + "\n}\n"
    base += "\n#undef ActorGoalRanges\n"
    base += between(face, "static int ActorFaceTagInputsHeld(", "static int ActorFaceTagMatrixRead(")
    matrix = between(face, "static int ActorFaceTagMatrixRead(", "int G_Cod1ActorFaceTagMatrix(")
    code = between(matrix, " if(!ActorFaceTagFence(c))goto done;", " if(c->sourcePose&&c->jumper&&g_debugMove.integer>1)")
    assert "ActorFaceTagInputsHeld" in code and "case 101:extra=target;" in base
    return base + CASES.replace("@PUBLICATION@", code)


SIGHT = r"""
typedef struct {int interrupt,cover;} Route;
typedef struct {int owner;Route*path;} C1MapPerception;
typedef struct {struct {int mounted;}turretMount;struct {int serial;}avoidance77c;int alive;} Observer;
typedef struct {int prior,reading;Observer actor;} Peer;
typedef struct {int cancelled,script,initial,checking;C1MapPerception*update;Observer actor;Peer*pair;} C1ActorSight;
static C1ActorSight sight,*cod1Sight;
static C1MapPerception update;
static Route path;
static Peer peer;
static int ActorSightCurrent(void*ctx){assert(ctx==cod1Sight);++providerCalls;return 1;}
"""
STORAGE = r"""
static int cod1Sentients[2],g_clients[2];
typedef struct {int unused;} GscActorGoalHost;
static GscActorGoalHost host;
static GscActorGoalHost*G_Cod1ActorGoalHost(void){return &host;}
static const void *extra,*target;
static int inspections;
static int G_Cod1EntityStorageProtected(const void *p,size_t n){
 if(!n)return 0;
 ++inspections;
 return extra&&(uintptr_t)extra>=(uintptr_t)p&&(uintptr_t)extra-(uintptr_t)p<n;
}
"""
CASES = r"""
static float outData[16];
static unsigned publishedBatches;
static int counted(const GscEntityRef*actor,const char*name,size_t n,float*out){
 ++publishedBatches;return ActorFaceTagBuffers(actor,name,n,out);
}
#define ActorFaceTagBuffers counted
static char nameData[16];
static GscEntityRef refData;
static int result(int candidate,const GscEntityRef*actor,const char*name,float*out,
 int(*current)(void*),void*context,const C1ActorPoseRead*read){
 C1FActorTagCall*c=&tag;size_t n;int ok=0;
 float matrix[16]={1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16};
 if(!candidate){
  if(!ActorFaceTagFence(c))goto done;
  n=strlen(c->copiedName)+1;
  if(!ActorGoalBuffers(actor,sizeof(*actor),out,64,NULL,0)||
     ActorGoalPrivate(name,n)||ActorOverlap(name,n,out,64))goto done;
  memcpy(out,matrix,64);ok=1;
 }else{
@PUBLICATION@
 }
done:return ok;
}
static int check(int candidate,int route,int edit,int hide,int byte,int alias){
 const GscEntityRef*a;const char*n;float*out=outData;
 int(*f)(void*);void*ctx;const C1ActorPoseRead*read;
 int isSight=route>=20&&route!=31;
 memset(outData,0,sizeof(outData));extra=target=NULL;
 assert(runCase(isSight?0:(route>=15?0:route),edit,1));
 memcpy(nameData,tag.copiedName,sizeof(nameData));tag.name=nameData;
 if(isSight){
  memset(&sight,0,sizeof(sight));memset(&peer,0,sizeof(peer));memset(&path,0,sizeof(path));
  update.owner=0;update.path=&path;sight.update=&update;sight.pair=&peer;peer.actor.alive=1;
  cod1Sight=&sight;tag.sourcePose=2;tag.current=ActorSightCurrent;tag.context=&sight;
  switch(route){
   case 21:path.interrupt=1;break;
   case 22:path.cover=1;break;
   case 23:peer.prior=1;break;
   case 24:peer.actor.alive=0;break;
   case 25:sight.actor.avoidance77c.serial=1;break;
   case 26:cod1TurretWatches[1].base=1;break;
   case 27:cod1NativeDObjEnabled=1;break;
   case 28:tag.models[0]=&tag;break;
   case 29:peer.actor.turretMount.mounted=1;break;
  }
 }
 if(route==15)tag.models[0]=&tag;
 /* A miss also builds a new composition when every part is already
  * registered. No raw model bytes are needed on routes 30 and 31. */
 if(tag.models[0]||route==30||route==31)tag.buildingComposition=1;
 a=tag.borrowed;n=tag.name;f=tag.current;ctx=tag.context;read=tag.poseRead;
 if(route==16){refData=*a;a=&refData;}
 if(route==17)n="BIP01 HEAD";
 if(route==18)read=&prior;
 if(route==19)ctx=NULL;
 if(alias==1)out=(float*)a;
 if(alias==2)out=(float*)n;
 if(alias==3)out=(float*)&level;
 if(alias==4)out=(float*)(UINTPTR_MAX-3);
 if(hide==1)target=(const char*)a+byte;
 if(hide==2)target=n+byte;
 if(hide==3)target=(const char*)out+byte;
 if(isSight)extra=target;
 inspections=0;publishedBatches=0;
 return result(candidate,a,n,out,f,ctx,read);
}
static int total,elided;
static void pair(int route,int edit,int hide,int byte,int alias){
 int before=check(0,route,edit,hide,byte,alias),calls=providerCalls,count=inspections;
 float expected[16];int now;
 memcpy(expected,outData,sizeof(expected));
 now=check(1,route,edit,hide,byte,alias);
 assert(!memcmp(expected,outData,sizeof(expected)));
 assert(before==now&&providerCalls==calls);
 if(hide||alias)assert(!now);
 if(!edit&&!hide&&!alias){
  /* Grouping depends on stack alignment. Check the actual branch,
   * not how many address blocks the compiler happened to use. */
  if(route==0||route==2||route==20){assert(now&&!publishedBatches&&count>=inspections);++elided;}
  else if(now)assert(publishedBatches==1);
 }
 ++total;
}
int main(void){
 int r,k,i,h;
 for(r=0;r<=31;++r){
  pair(r,0,0,0,0);
  if(r<15)for(k=1;k<=40;++k)pair(r,k,0,0,0);
 }
 for(r=0;r<=20;r+=2)if(!r||r==2||r==20){
  for(k=1;k<=4;++k)pair(r,0,0,0,k);
  for(h=1;h<=3;++h)for(i=0;i<(h==1?(int)sizeof(refData):h==2?11:64);++i)
   pair(r,r==20?0:101,h,i,0);
 }
 printf("%d publication checks, %d current routes retained an independent output check\n",total,elided);
 return elided==3?0:1;
}
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Zi", "/Od", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        folder = Path(work)
        (folder / "test.c").write_text(fixture(lambda p: p.read_text(encoding="utf-8")), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/W3", "/I", ROOT / "src/game",
                        *flags, "test.c"], cwd=folder, check=True)
        subprocess.run([folder / "test.exe"], cwd=folder, check=True)
