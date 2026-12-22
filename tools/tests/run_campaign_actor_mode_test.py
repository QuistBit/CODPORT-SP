"""Verify the MAIN and resumed mode dispatch with the actual R232 call pair."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
VM = ROOT / "tools/source-revisions/campaign/src/game/cod1_gsc/gsc_vm_r232_actor_animations.inc"
CHECK = r"""
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
enum {GSC_ACTOR_ANIMATION_ANIM_MODE=10};
typedef struct { uint64_t serial,map_path_main; } Task;
typedef struct {
 int map_actor_animations_enabled,r237_frame_open,r243_controller_busy,r243_source_step_active;
 uint64_t r237_frame_generation;
 void*r243_controller_capture;
 Task*executing_task;
 int advancing;
} GscRuntime;
typedef struct { int method;char notify[32]; } GscActorAnimationRequest;
typedef struct { GscRuntime*runtime;Task*task;int checking; } R232ActorAnimationLease;
typedef struct {
 const GscActorAnimationRequest *request,*expected;
 int(*current)(void*);void*context;
 R232ActorAnimationLease*lease;
} MapValidationInput;
static MapValidationInput *mapValidationInput;
static int actor_animation_current(void*x){assert(0);return 0;}
static int actor_animation_scope(const R232ActorAnimationLease*l){
 return l->task&&l->runtime->executing_task==l->task;
}
/* actual */
int main(void){
 int n=0;
 for(int open=0;open<=1;open++)for(int k=0;k<=18;k++){
  Task t={26,26},other={27,26};
  GscRuntime r={1,open,!open,0,20,open?NULL:&t,&t,1},copy=r;
  GscActorAnimationRequest q={10,"nogravity"},saved;
  R232ActorAnimationLease l={&r,&t,0};
  MapValidationInput m={&q,&saved,actor_animation_current,&l,&l};
  if(open)strcpy(q.notify,"gravity");
  saved=q;mapValidationInput=&m;
  switch(k){
  case 1:r.map_actor_animations_enabled=0;break;
  case 2:r.r237_frame_generation=0;break;
  case 3:r.r243_source_step_active=1;break;
  case 4:r.r243_controller_busy^=1;break;
  case 5:r.r243_controller_capture=open?&t:NULL;break;
  case 6:m.lease=NULL;break;
  case 7:l.runtime=&copy;break;
  case 8:l.checking=1;break;
  case 9:r.executing_task=&other;break;
  case 10:m.context=&copy;break;
  case 11:m.current=NULL;break;
  case 12:m.expected=NULL;break;
  case 13:m.request=&saved;break;
  case 14:q.notify[0]='x';break;
  case 15:q.method=saved.method=2;break;
  case 16:mapValidationInput=NULL;break;
  case 17:if(open)t.map_path_main=0;else r.r243_controller_busy=0;break;
  case 18:if(open)r.advancing=0;else r.r243_controller_capture=NULL;break;
  }
  assert(R232MapPathMode(&r,&q,actor_animation_current,&l)==(k==0));
  ++n;
 }
 printf("PASS %d MAIN and resumed animMode calls, request and owner changes\n",n);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    src = VM.read_text(encoding="utf-8")
    a = src.index("int R232MapPathMode(")
    b = src.index("\n}", a) + 2
    fixture = CHECK.replace("/* actual */", src[a:b])
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "mode.c").write_text(fixture, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "mode.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "mode.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
