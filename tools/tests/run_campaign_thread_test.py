"""Run the real movement MAIN and VM thread lineage checks against distinct task births."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CAMPAIGN = ROOT / "tools/source-revisions/campaign/src/game/cod1_gsc"

FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
enum {TASK_READY, TASK_SLEEP, TASK_EVENT, TASK_DEAD};
enum {V_ENTITY=7};
typedef struct { uint64_t epoch; unsigned slot,generation; } Ref;
typedef struct {
 uint64_t serial,map_path_main;
 int status,depth,context_retired;
 unsigned retained_owner_refs,host_entry_pins;
 struct {int kind; Ref entity;} initial_self;
 struct {uint64_t serial;Ref owner;int(*current)(void);} certificate;
 struct {uint64_t receipt;int(*current)(void);} map_certificate;
} Task;
typedef struct { Task *executing_task; unsigned r243_thread_start_depth; Task *actors[3]; } GscRuntime;
static int valid(void){return 1;}
/* Keep a distinct target even with MSVC identical COMDAT folding. */
static int other(void){return 0;}
static int state_ref_equal(const Ref*a,const Ref*b){return !memcmp(a,b,sizeof(*b));}
static int task_member(GscRuntime*r,const Task*t){
 return t==r->actors[0]||t==r->actors[1]||t==r->actors[2];
}
/* checks */
static int mutations;
#define CHANGE(x,val) do{ \
 unsigned char saved[sizeof(x)];memcpy(saved,&(x),sizeof(x));(x)=(val);++mutations; \
 assert(!r243_map_path_executing(&r,&root));memcpy(&(x),saved,sizeof(x)); \
 assert(r243_map_path_executing(&r,&root)); \
}while(0)
int main(void){
 Task root={0},child,descendant,sibling;
 GscRuntime r={0};
 root.serial=root.map_path_main=3;root.depth=root.host_entry_pins=1;
 root.initial_self.kind=V_ENTITY;
 root.initial_self.entity.epoch=8;root.initial_self.entity.slot=11;root.initial_self.entity.generation=3;
 root.certificate.serial=9;root.certificate.owner=root.initial_self.entity;
 root.certificate.current=valid;root.map_certificate.receipt=5;root.map_certificate.current=valid;
 r.actors[0]=r.executing_task=&root;
 assert(r243_map_path_executing(&r,&root));
 CHANGE(root.host_entry_pins,0);CHANGE(root.retained_owner_refs,1);CHANGE(root.map_path_main,2);
 CHANGE(r.r243_thread_start_depth,1);
 child=root;child.serial=4;child.map_path_main=0;
 child.map_path_main=r243_map_path_child(&root,&child);
 assert(child.map_path_main==root.serial);
 r.r243_thread_start_depth=1;root.host_entry_pins=2;
 r.actors[1]=r.executing_task=&child;
 assert(r243_map_path_executing(&r,&root));
 CHANGE(root.host_entry_pins,1);CHANGE(root.status,TASK_SLEEP);CHANGE(root.status,TASK_DEAD);
 CHANGE(root.context_retired,1);CHANGE(root.initial_self.kind,1);CHANGE(root.map_path_main,4);
 CHANGE(root.map_certificate.receipt,0);CHANGE(root.map_certificate.current,other);
 CHANGE(root.certificate.current,NULL);CHANGE(root.certificate.serial,0);
 CHANGE(root.certificate.owner.slot,7);CHANGE(root.serial,5);CHANGE(r.r243_thread_start_depth,0);
 CHANGE(child.host_entry_pins,0);CHANGE(child.retained_owner_refs,1);CHANGE(child.context_retired,1);
 CHANGE(child.status,TASK_SLEEP);CHANGE(child.status,TASK_EVENT);CHANGE(child.depth,0);
 CHANGE(child.map_path_main,0);CHANGE(child.map_path_main,4);CHANGE(child.initial_self.kind,0);
 CHANGE(child.initial_self.entity.generation,5);CHANGE(child.initial_self.entity.epoch,9);
 CHANGE(child.certificate.serial,18);CHANGE(child.certificate.current,other);
 CHANGE(child.map_certificate.receipt,6);CHANGE(child.serial,0);CHANGE(child.serial,2);
 CHANGE(r.actors[1],NULL);CHANGE(r.executing_task,NULL);
 sibling=child;sibling.map_path_main=0;sibling.serial=7;
 r.actors[2]=r.executing_task=&sibling;
 assert(!r243_map_path_executing(&r,&root));
 descendant=sibling;descendant.serial=8;
 assert(!r243_map_path_child(&sibling,&descendant));
 descendant.map_path_main=r243_map_path_child(&child,&descendant);
 assert(descendant.map_path_main==root.serial);
 child.host_entry_pins=2;r.r243_thread_start_depth=2;r.actors[2]=r.executing_task=&descendant;
 assert(r243_map_path_executing(&r,&root));
 root.serial=root.map_path_main=12;
 assert(!r243_map_path_executing(&r,&root));
 printf("PASS root/child/grandchild, unrelated and reused tasks, mutations=%d\n",mutations);
 return 0;
}
"""

def read_function(path, name):
    text = path.read_text(encoding="utf-8")
    start = text.index(name)
    return text[start:text.index("\n}", start) + 2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    binding = read_function(CAMPAIGN / "gsc_vm_r243_thread_start.inc", "static uint64_t r243_map_path_child(")
    running = read_function(ROOT / "src/game/cod1_gsc/gsc_vm_map_main.inc", "static int r243_map_path_executing(")
    fixture = FIXTURE.replace("/* checks */", binding + "\n" + running)
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "thread.c").write_text(fixture, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3",
                        *flags, "thread.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "thread.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
