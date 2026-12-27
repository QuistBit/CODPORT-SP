"""Check exact frame retention across controller and perception callbacks."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
HOST = ROOT / "src/game/gsc_host"
LIVE = ROOT / "tools/source-revisions/campaign/src/game/gsc_host"

FIXTURE = r"""
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "src/qcommon/cod1_exact_bytes_r242.h"
#define CHECK(x) do { if(!(x)){fprintf(stderr,"failed at %d: %s\n",__LINE__,#x);exit(81);} } while(0)
#define C1ASB14_COUNT 60
#define C1ANC14_MAX_NOTES 256
@FRAME@
@ZERO@
@STORAGE@

typedef struct {
    int busy,cancelled,checking,kind,now;
    uint64_t epoch;
    struct {struct {int program;}bank;}map;
    int *before,*stage,*recordPointerBefore,*expected;
    struct {int present,updated;}recordBefore;
    C1ControllerFrame frameBefore;
    int (*current)(void*);
    void *context;
} C1ControllerOperation;
typedef int C1MapPathOperation;
typedef struct C1MapPerception C1MapPerception;
@PERCEPTION@
enum {C1CTRL_UPDATE=3};
static C1ControllerOperation cod1ControllerOperation;
static struct {int active;} cod1SpawnControllerScope,cod1PlacedControllerScope;
static struct {int busy;} cod1GenericOperation,cod1NormalUpdate;
static struct {int parent,pending;} cod1ControllerProviderGate;
static int cod1PlacedInitBusy,cod1FaceFrameOperation;
static C1FaceFrame live,reference,restored;
static int ActorMapPathSightSame(const C1MapPathOperation*p){abort();}
static int ActorControllerScope(const C1ControllerOperation*o){
    return o==&cod1ControllerOperation&&o->busy&&!o->cancelled&&
           ActorControllerFrameSame(&o->frameBefore,&live);
}
@CALLS@

static int calls,edit;
static int callback(void*context){
    C1ControllerOperation*o=&cod1ControllerOperation;
    unsigned char*tail=(unsigned char*)&live+offsetof(C1FaceFrame,notes);
    const size_t last=sizeof(cod1ControllerNotes.bytes)-1;
    CHECK(context==o&&o->checking);
    ++calls;
    switch(edit){
        case 1:return 0;
        case 2:return -1;
        case 3:++o->epoch;break;
        case 4:live.tick++;break;
        case 5:tail[last]^=1;break;
        case 6:tail[0]^=1;break;
        case 7:CHECK(!ActorControllerCurrent(o));break;
        case 8:cod1ControllerNotes.bytes[last]^=1;break;
        case 9:
            tail[last]^=1;
            cod1ControllerNotes.bytes[last]^=1;
            break;
        case 10:
            live.selected++;
            memcpy(o->frameBefore.head,&live,sizeof(o->frameBefore.head));
            break;
    }
    return 1;
}

static unsigned checks;
static void modified(C1ControllerFrame*f,size_t i){
    unsigned char*p=(unsigned char*)&live+i;
    *p^=0x80;
    CHECK(!ActorControllerFrameSame(f,&live));
    *p^=0x80;
    ++checks;
}
static void compare(int mode){
    C1ControllerFrame f;
    const size_t head=sizeof(f.head),n=sizeof(cod1ControllerNotes.bytes);
    unsigned char*tail=(unsigned char*)&live+head;
    memset(&live,0,sizeof(live));live.tick=10;live.selected=mode+1;
    if(mode==1)tail[0]=1;
    if(mode==2)tail[n/2+17]=4;
    if(mode==3)tail[n-1]=0x80;
    if(mode==4)memset(tail,0x55,n);
    CHECK(!live.count&&!live.nextNote);
    memcpy(&reference,&live,sizeof(reference));
    ActorControllerFrameStore(&f,&live);
    CHECK(!!f.nonzero==!!mode&&ActorControllerFrameSame(&f,&live));
    CHECK(ActorControllerFrameSelected(&f)==live.selected);
    memset(&restored,0xaa,sizeof(restored));
    ActorControllerFrameRestore(&restored,&f);
    CHECK(!memcmp(&restored,&reference,sizeof(reference)));
    for(size_t i=0;i<head;i++)modified(&f,i);
    for(size_t i=0;i<n;i+=sizeof(live.notes[0])){
        modified(&f,head+i);
        modified(&f,head+i+sizeof(live.notes[0])-1);
    }
    modified(&f,head+n-1);
    if(f.nonzero){
        unsigned char*p=cod1ControllerNotes.bytes+f.nonzero-1;
        unsigned char held=*p;
        *p=tail[f.nonzero-1]=0;
        CHECK(!ActorControllerFrameSame(&f,&live));
        *p=tail[f.nonzero-1]=held;
    }
    CHECK(ActorControllerFrameSame(&f,&live));
    f.nonzero=n+1;
    CHECK(!ActorControllerFrameSame(&f,&live));
}
static void callbacks(int mode){
    static C1MapPerception p;
    C1ControllerOperation*o=&cod1ControllerOperation;
    int before=0,stage=0;
    for(edit=0;edit<=10;edit++){
        if(edit==8&&!mode)continue;
        memcpy(&live,&reference,sizeof(live));
        memset(o,0,sizeof(*o));o->busy=1;o->kind=C1CTRL_UPDATE;
        o->map.bank.program=o->recordBefore.present=1;
        o->before=&before;o->stage=&stage;o->recordPointerBefore=&before;
        o->context=o;o->current=callback;
        ActorControllerFrameStore(&o->frameBefore,&live);
        p.owner=o;p.path=NULL;
        ActorControllerHold(o,&p.seal,&p.notes);
        CHECK(ActorMapPerceptionSame(&p));
        calls=0;
        CHECK(ActorMapPerceptionCurrent(&p)==(edit==0));
        CHECK(calls==1&&!o->checking&&o->cancelled==(edit==7));
        if(edit==0){
            ++live.tick;
            CHECK(!ActorMapPerceptionCurrent(&p)&&calls==1);
            --live.tick;
            if(mode){
                p.notes.bytes[sizeof(p.notes.bytes)-1]^=1;
                CHECK(!ActorMapPerceptionCurrent(&p)&&calls==1);
            }
        }
        if(edit==9&&mode)CHECK(!ActorMapPerceptionSnapshot(&p));
        ++checks;
    }
}
int main(void){
    for(int i=0;i<=5;i++){compare(i%5);callbacks(i%5);}
    printf("PASS %u frame changes and callbacks, full notes, hidden bytes and reentry\n",checks);
    return 0;
}
"""


def function(code, start):
    i = code.index(start)
    return code[i:code.index("\n}", i)+2]


def fixture():
    controller = (LIVE / "g_cod1_actor_scripted_controller.inc").read_text(encoding="utf-8")
    perception = (HOST / "g_cod1_actor_map_perception.inc").read_text(encoding="utf-8")
    face = (LIVE / "g_cod1_actor_face_frame.inc").read_text(encoding="utf-8")
    note = (HOST.parent / "g_cod1_actor_face_frame.h").read_text(encoding="utf-8")
    sight = (HOST / "g_cod1_actor_spawn_sight.inc").read_text(encoding="utf-8")
    lease = (LIVE.parent / "g_cod1_actor.h").read_text(encoding="utf-8")
    ref = (LIVE.parent / "cod1_gsc/gsc_fixture.h").read_text(encoding="utf-8")

    def definition(code, name):
        end = code.index("} " + name + ";") + len(name) + 3
        return code[code.rindex("typedef struct {", 0, end):end]

    frame = "\n".join(definition(code, name) for code, name in (
        (ref, "GscEntityRef"), (lease, "cod1ActorLease_t"),
        (note, "cod1ActorFaceNote_t"), (face, "C1FaceFrame")))
    zero = sight[sight.index("/* A bitwise OR detects"):sight.index("static int ActorSightNotesEmpty(")]
    storage = controller[controller.index("typedef struct {\n unsigned char head[offsetof(C1FaceFrame,notes)]"):
                         controller.index("typedef struct {\n int busy,cancelled,checking,kind,now,replacing9;")]
    calls = [function(controller, "static void ActorControllerHold("),
             function(controller, "static int ActorControllerHoldSame("),
             function(controller, "static int ActorControllerCurrent(")]
    calls += [function(perception, "static int ActorMapPerception" + name + "(")
              for name in ("Snapshot", "Same", "Current")]
    assert "ActorOverlap(p,n,&cod1ControllerNotes," in function(controller, "static int ActorControllerPrivate(")
    assert "memset(&cod1ControllerNotes," in function(controller, "static void ActorControllerEnd(")
    assert "ActorControllerHold(o,&p.seal,&p.notes)" in function(perception, "static int ActorMapPerceptionRun(")
    structure = function(perception, "struct C1MapPerception {") + ";"
    return (FIXTURE.replace("@FRAME@", frame).replace("@ZERO@", zero).replace("@STORAGE@", storage)
            .replace("@PERCEPTION@", structure).replace("@CALLS@", "\n".join(calls)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as output:
        path = Path(output)
        (path / "clock.c").write_text(fixture(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", *flags, "/I", ROOT,
                        "clock.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "clock.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
