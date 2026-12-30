"""Verify the actual FrameRead layout, span checks and workspace reuse."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys
import types

import frame_read_sources as proposal

ROOT=proposal.ROOT
DOCS=proposal.DOCS
NATIVE_SOURCE='src/game/gsc_host/g_cod1_actor_generic_host.inc'
REGISTRY_SOURCE='src/game/gsc_host/g_cod1_actor_registry.inc'
TEST=r'''
static void check(int ok,const char*expr,int line){
 if(!ok){fprintf(stderr,"line %d: %s\n",line,expr);exit(1);}
}
#define CHECK(expr) check(!!(expr),#expr,__LINE__)

int main(void){
 static C1FaceFrame live,saved,untouched;
 C1FaceFrameCall *full,*pose,*other;
 unsigned char *liveBytes=(unsigned char*)&live;
 const unsigned char *savedBytes=(const unsigned char*)&saved;
 const size_t n=ActorFaceFrameSnapshotBytes(1),whole=sizeof(C1FaceFrame);
 size_t i;
 live.selected=live.scripted=live.done=1;
 live.tick=1050;live.gameFrame=17;live.frame=2;live.runtime=90;live.catalog=91;live.identity=92;
 memset(&saved,0xa7,whole);untouched=saved;
 live.count=1;
 CHECK(!ActorFaceFrameSnapshotTake(&saved,&live,1));
 CHECK(!memcmp(&saved,&untouched,whole));
 live.count=0;live.nextNote=1;
 CHECK(!ActorFaceFrameSnapshotTake(&saved,&live,1));
 CHECK(!memcmp(&saved,&untouched,whole));
 live.nextNote=0;
 CHECK(ActorFaceFrameSnapshotTake(&saved,&live,1)&&ActorFaceFrameSnapshotCurrent(&saved,&live,1));
 for(i=n;i<whole;i++)CHECK(savedBytes[i]==0xa7);
 for(i=0;i<n;i++){
  liveBytes[i]^=1;CHECK(!ActorFaceFrameSnapshotCurrent(&saved,&live,1));liveBytes[i]^=1;
 }
 memset(live.notes,0x33,sizeof(live.notes));
 CHECK(ActorFaceFrameSnapshotCurrent(&saved,&live,1));
 CHECK(!ActorFaceFrameSnapshotCurrent(&saved,&live,0));
 live.count=1;
 CHECK(ActorFaceFrameSnapshotTake(&saved,&live,0)&&ActorFaceFrameSnapshotCurrent(&saved,&live,0));
 live.notes[0].payload[0]^=1;
 CHECK(!ActorFaceFrameSnapshotCurrent(&saved,&live,0));

 full=ActorFaceFrameAllocate(0);CHECK(full&&!full->poseOnly);
 memset(full->frame.notes,0xb6,sizeof(full->frame.notes));
 full->frame.frame=25;
 ActorFaceFrameFree(full);
 pose=ActorFaceFrameAllocate(1);CHECK(pose==full&&pose->poseOnly&&pose->frame.frame==0);
 for(i=0;i<sizeof(pose->frame.notes);i++)CHECK(((unsigned char*)pose->frame.notes)[i]==0xb6);
 other=ActorFaceFrameAllocate(0);CHECK(other&&other!=pose&&!other->poseOnly);
 CHECK(ActorFaceFrameWorkspacePrivate(pose->frame.notes,sizeof(pose->frame.notes)));
 ActorFaceFrameFree(pose);ActorFaceFrameFree(other);
 full=ActorFaceFrameAllocate(0);CHECK(full==pose&&!full->poseOnly);
 for(i=0;i<sizeof(full->frame.notes);i++)CHECK(!((unsigned char*)full->frame.notes)[i]);
 ActorFaceFrameFree(full);ActorFaceFrameWorkspaceClear();
 CHECK(!actorFaceIdle45&&!actorFaceActive45);
 printf("FRAME_SNAPSHOT_RESULT metadata_bytes=%u full_bytes=%u byte_perturbations=%u queue_before_refusals=2 active_note_refusal=1 spare_tail_unchanged=1 reuse_switch=1 nested_workspace=1\n",
        (unsigned)n,(unsigned)whole,(unsigned)n);
 return 0;
}
'''


def pin(path):
    data=path.read_bytes()
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())


def make_source():
    candidate=proposal.all_sources()
    frame=candidate[proposal.FRAME]
    generic=(ROOT/NATIVE_SOURCE).read_text(encoding="utf-8")
    a=generic.index("typedef struct {c1afl14State_t flags")
    z=generic.index("#include \"g_cod1_actor_pose_read.h\"",a)
    layouts="#define C1GA_COUNT 2078u\n"+generic[a:z]
    registry=(ROOT/REGISTRY_SOURCE).read_text(encoding="utf-8").split("static cod1ActorCriticalState_t ActorStateQueueKernel",1)[0]
    a=frame.index("typedef struct {")
    z=frame.index("static int ActorLocomotionFrameAdvance(",a)
    metadata=frame[a:z]
    a=frame.index("typedef struct {\n GscEntityRef owner;cod1ActorLease_t lease;C1GARecord saved,stage;")
    z=frame.index('#include "g_cod1_face_frame_workspace45.h"',a)
    call=frame[a:z]
    return ('''#define COD1_GSC_TEST_WIP 1
#include "src/game/g_local.h"
#include "src/game/g_cod1_actor.h"
#include "src/game/g_cod1_actor_face_frame.h"
#define COD1_TOWER_GREETING
#include "src/qcommon/cod1_actor_scripted_bank14.h"
#include "src/qcommon/cod1_actor_frame_weights14.h"
#include "src/qcommon/cod1_actor_named_clock14.h"
#include "src/qcommon/cod1_actor_flagged_leaf14.h"
#include "src/qcommon/cod1_xanim_instance.h"
#include "src/qcommon/cod1_exact_bytes_r242.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int ActorOverlap(const void *p,size_t n,const void *q,size_t m){
 uintptr_t a=(uintptr_t)p,b=(uintptr_t)q;
 return p&&q&&n&&m&&(a<=b?b-a<n:a-b<m);
}
'''+registry+layouts+metadata+call+candidate[proposal.WORKSPACE]+TEST)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",required=True,type=Path)
    parser.add_argument("--asan",action="store_true")
    args=parser.parse_args()
    out=args.out.resolve()
    assert out.is_relative_to(ROOT/"build/native-game-runtime") and not out.exists()
    out.mkdir(parents=True)
    file=out/"frame_snapshot_test.c"
    file.write_text(make_source(),encoding="utf-8",newline="\n")
    sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=proposal.all_sources)
    source=runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"))
    source["msvc_environment"]()
    exe=out/"frame_snapshot_test.exe"
    dependencies=out/"dependencies.json"
    values=["cl","/nologo","/std:c11","/Od","/Gy","/Zi","/arch:SSE2","/D_CRT_SECURE_NO_WARNINGS",
            "/I"+str(ROOT),"/I"+str(ROOT/"src/game/gsc_host"),"/sourceDependencies",str(dependencies),str(file),"/Fe:"+str(exe),
            "/link","/OPT:REF","/STACK:8388608","/INCREMENTAL:NO"]
    if args.asan:
        values.insert(1,"/fsanitize=address")
    built=subprocess.run(values,cwd=out,capture_output=True)
    (out/"compile.log").write_bytes(built.stdout+built.stderr)
    if built.returncode:
        print((built.stdout+built.stderr).decode(errors="replace")[-4200:])
        built.check_returncode()
    run=subprocess.run([exe],cwd=out,capture_output=True)
    (out/"stdout.log").write_bytes(run.stdout)
    (out/"stderr.log").write_bytes(run.stderr)
    print(run.stdout.decode(errors="strict").strip())
    if run.returncode:
        print(run.stderr.decode(errors="replace"))
        run.check_returncode()
    rows=json.loads(dependencies.read_text(encoding="utf-8-sig"))["Data"]
    includes={}
    for name in rows["Includes"]:
        p=Path(name)
        if p.is_relative_to(ROOT/"src"):
            includes[p.relative_to(ROOT).as_posix()]=pin(p)
    includes[REGISTRY_SOURCE]=pin(ROOT/REGISTRY_SOURCE)
    includes[NATIVE_SOURCE]=pin(ROOT/NATIVE_SOURCE)
    result=dict(asan=args.asan,exit_code=run.returncode,output=run.stdout.decode().strip(),
        stderr=pin(out/"stderr.log"),compiled_inputs=includes,counted_fixture=pin(file),exe=pin(exe),
        scope="Actual MSVC x86 frame/call layouts, snapshot helpers and workspace; controlled frame inputs")
    (out/"receipt.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
