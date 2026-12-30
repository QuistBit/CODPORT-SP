"""Replay the private course cursor with a change of animation mode in VM.

Reuse the recorded E0301 harness. Its entity lookups, note sinks, time budget,
movement and VM callbacks are test doubles. Extract the campaign dispatch,
suspension, cadence and metadata publication directly from current source.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"
HISTORY = ROOT / "docs/optimization/native-game-runtime/evidence/iteration-0299"

BRIDGE = r"""
typedef struct {
 C1FaceFrame frame; C1GARecord saved,*tree;
 cod1ActorLease_t lease; int (*current)(void*); void *ctx;
} C1FaceFrameCall;
static C1FaceFrameCall holder;
static int activeRead,readFailure,published;
static struct {struct {uint64_t record;}projection[COD1_ACTOR_CAPACITY];}cod1MapTrees;
static C1FaceFrameCall *ActorFaceFrameRead(const GscEntityRef*r,int now,int(*current)(void*),void*ctx){
 C1FaceFrameCall *c=&holder;
 CHECK(!activeRead&&current(ctx)==1&&now==level.time);
 if(readFailure==1||!ActorGoalLease(r,&c->lease))return NULL;
 c->tree=cod1GenericActors+c->lease.actorIndex;c->saved=*c->tree;
 c->frame=cod1FaceFrames[c->lease.actorIndex];c->current=current;c->ctx=ctx;
 if(readFailure==2)c->frame.nextNote++;
 if(readFailure==3)c->frame.done++;
 if(readFailure==4)c->lease.serial++;
 if(readFailure==5)c->saved.tick--;
 activeRead=1;return c;
}
static void ActorFaceFrameLeave(C1FaceFrameCall*c){CHECK(activeRead&&c==&holder);activeRead=0;}
static int ActorFaceFrameReadCurrent(C1FaceFrameCall*c){
 return readFailure!=6&&activeRead&&c->current(c->ctx)&&!memcmp(c->tree,&c->saved,sizeof(c->saved))&&
     !memcmp(cod1FaceFrames+c->lease.actorIndex,&c->frame,sizeof(c->frame));
}
static int ActorMapClockFrame(const C1FaceFrameCall*c){return 0;}
static int ActorReserveFrameMetadata(const C1GARecord*r,uint64_t frame){abort();return 0;}
static int ActorControllerMapFrame(const C1FaceFrameCall*c){return 0;}
static int ActorFaceFrameClosure(const C1GARecord*r){return readFailure!=7&&r==holder.tree;}
static void ActorXAnimAcceptMetadata(C1GARecord*r,uint64_t last){CHECK(r->revision==last+1);++published;}
"""
TESTS = r"""
static void skipCases(void){
 CourseClockCursor c;
 int count=0;
 for(unsigned index=0;index<3;++index)for(int yielded=0;yielded<2;yielded++)for(int first=0;first<2;first++){
  C1FaceFrame *f=cod1FaceFrames+index;
  C1GARecord *r=cod1GenericActors+index;
  Reset();memset(&c,0,sizeof(c));published=0;
  if(first)cod1Actors[index].nativeData.entity.nativeEntityFlags=0x10000u;
  else skipInVM=index+1;
  budgetTarget=yielded?(index?index==1?3:5:1):100;
  int ok=Run(&c);
  if(ok==2){
   if(!first){
    CHECK(c.continuation.active&&c.continuation.lease.actorIndex==index);
    CHECK(f->open&&!f->suppressed&&!f->done&&!f->count&&begins[index]==1);
   }
   budgetTarget=100;ok=Run(&c);
  }else CHECK(first||!yielded);
  CHECK(ok==1&&!c.continuation.active&&c.next==2&&published==1&&!activeRead);
  CHECK(!f->open&&!f->done&&f->suppressed&&!f->nextNote&&!f->count&&r->revision==1);
  CHECK(steps[index]==!first&&drains[index]==!first&&vms[index]==!first&&begins[index]==1);
  for(unsigned i=0;i<3;i++)if(i!=index)
   CHECK(begins[i]==1&&cod1FaceFrames[i].done&&!cod1FaceFrames[i].open&&steps[i]==parts[i]+1);
  CHECK(FoleyDispatchFrame(&r->lease.entity,1000,3,Current,&contextValue,0,NULL));
  CHECK(published==1&&steps[index]==!first&&begins[index]==1&&!samples[index]);
  level.previousTime=level.time;level.time+=50;level.framenum++;
  CHECK(ActorFrameCadence(f,level.time,4));
  ++count;
 }
 for(int k=1;k<=7;k++){
  Reset();memset(&c,0,sizeof(c));skipInVM=1;published=0;readFailure=k;
  CHECK(Run(&c)==2&&c.continuation.active&&cod1FaceFrames->open);
  budgetTarget=100;
  CHECK(!Run(&c)&&!c.continuation.active&&!activeRead&&!published);
  CHECK(!cod1FaceFrames->suppressed&&cod1FaceFrames->open&&steps[0]==1&&drains[0]==1&&vms[0]==1);
  ++count;
 }
 readFailure=0;Reset();memset(&c,0,sizeof(c));skipInVM=1;published=0;
 CHECK(Run(&c)==2&&c.continuation.active);
 cod1Actors[0].nativeData.entity.nativeEntityFlags=0;
 budgetTarget=100;
 CHECK(Run(&c)==1&&!published&&begins[0]==1&&steps[0]==3&&cod1FaceFrames->done);
 printf("PASS %d suppression cases with budget, same index, next actor, callbacks, cadence and cleared flag\n",count+1);
}
int main(void){int rc=history();if(!rc)skipCases();return rc;}
"""


def source():
    def read(name):
        return (GAME / f"g_cod1_{name}.inc").read_text(encoding="utf-8")

    def routine(text, signature):
        a = text.index(signature)
        return text[a:text.index("\n}", a) + 2] + "\n"

    def record(text, name):
        end = text.index(name) + len(name)
        return text[text.rindex("typedef struct {", 0, end):end] + "\n"

    host = read("turret_host")
    face = read("actor_face_frame")
    phase = (ROOT / "src/game/gsc_host/g_cod1_actor_phase_command.inc").read_text(encoding="utf-8")
    code = (HISTORY / "course_slice_test.c").read_text(encoding="utf-8")
    code = code.replace("} C1FaceFrame;", "unsigned nextNote;int suppressed;} C1FaceFrame;")
    code = code.replace("static int CourseClockBucket46(", "static unsigned skipInVM;\nstatic int CourseClockBucket46(")
    code = code.replace("*dead=0;", """*dead=0;
 if(skipInVM==i+1){cod1Actors[i].nativeData.entity.nativeEntityFlags|=0x10000u;skipInVM=0;}""")
    code = code.replace("int main(void)", "static int history(void)")
    dispatch = BRIDGE + routine(face, "static void ActorFaceFramePublish(")
    dispatch += routine(face, "static int ActorFaceFrameCommitMetadata(")
    dispatch += routine(face, "static int ActorFrameCadence(")
    dispatch += record(host, "} C1ActorClockContinuation;")
    dispatch += routine(phase, "static void ActorPhaseCommandResources(")
    for name in ("ActorClockContinuationCurrent", "ActorClockContinuationSave",
                 "ActorClockSuppressed", "ActorClockSuppress", "FoleyDispatchFrameSliceCore",
                 "FoleyDispatchFrameSlice", "FoleyDispatchFrame", "FoleyPrivateSelectedBeforeVm"):
        dispatch += routine(host, "static int " + name + "(")
    cursor = record(host, "} CourseClockCursor;")
    cursor += """
static int CourseClockRunner(CourseClockCursor*c,unsigned i,int n,uint64_t f,int(*cb)(void*),void*u){
 CHECK(n==1000&&f==3&&cb(u));
 if(i>0&&i<3){CHECK(c->count<COD1_ACTOR_CAPACITY);c->speaking[c->count++]=cod1GenericActors[i].lease;}
 return 1;
}
"""
    for name in ("static int TrainingCourseClockStepsCore(", "static int TrainingCourseClockSteps(",
                 "int TrainingCourseClocksBeforeVmSlice("):
        cursor += routine(host, name)
    return ('#include <limits.h>\n' + code.replace('#include "slice_dispatch.inc"', dispatch)
            .replace('#include "slice_course.inc"', cursor) + TESTS)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/fsanitize=address", "/Zi"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "clock.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/DSLICE_CANDIDATE=1",
                        "clock.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "clock.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
