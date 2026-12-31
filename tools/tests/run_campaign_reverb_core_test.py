"""Compare the active x86 reverb math with the branch's archived C components.

Optional --game reads the installed room coefficients through the normal data
reader. No original library is loaded. Use --evidence when the archived
reference patches are stored outside the checkout.
"""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "docs/optimization/native-game-runtime/evidence"


def archived(evidence, folder, patch, name, expected):
    path = evidence / ("iteration-%04d" % folder) / ("proposed-" + patch + ".patch")
    delta = path.read_text(encoding="utf-8").split("diff --git a/src/client/snd_cod1_" + name, 1)[1]
    content = "\n".join(line[1:] for line in delta.split("\ndiff --git ", 1)[0].splitlines()
                        if line.startswith("+") and not line.startswith("+++ ")) + "\n"
    assert hashlib.sha256(content.encode()).hexdigest() == expected
    return content


def reference(evidence=EVIDENCE):
    controller = archived(evidence, 181, "shock-wet", "native_wet_math.h",
                          "c701b49ec7ff9d1492a0ec325d5a8e378151d4bb7dd590155499dfdfd98bf8df")
    levels = archived(evidence, 187, "native-dry", "native_levels.h",
                      "92f001f4f2dcbbad66aa8ea2a51f99933d9cdbd205f9bff8c01a7426673603e0")
    wet = archived(evidence, 189, "native-software-wet", "native_levels.h",
                   "663a1eb43d4fafdaa91f2731380b820ee0ecd3595eff221ed471f3b952f6d635")
    core = archived(evidence, 189, "native-software-wet", "software_core.h",
                    "2e95c2379c663af75498f544bd4b9a36bd61d38beda1375d46867544d762eb64")
    core = core.replace("C1SW", "Archive").replace("c1swDelay", "archiveDelay")
    core = core.replace("SND_COD1_SOFTWARE_CORE_H", "ARCHIVED_CORE_H")
    return controller + "\n#define C1N2_Finite C1RW_Finite\n" + levels + wet + core


CHECK = r"""
#include <assert.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#define MAX_OSPATH 1024
#include "snd_cod1_software_rooms.h"
#include "reference.h"

static unsigned frames, levels, steps, nonzero;
static void controller(void) {
    float a[3] = {0}, b[3] = {0};
    int i, j;
    static const int durations[] = {0, 1, -3, 5, 50, 100, 3000, 60000};
    static const int deltas[] = {0, -1, 3, 16, 51, 49, 997, 2001, 59999};
    for (i = 0; i < 80; i++) {
        float target = (i % 5 == 0) ? .7f : (i % 19) * .0625f;
        int ms = durations[i % 8];
        assert(C1SW_Set(a, target, ms) && C1RW_Set(b, target, ms));
        assert(!memcmp(a, b, sizeof(a)));
        for (j = 0; j < 9; j++) {
            assert(C1SW_Step(a, deltas[j]) && C1RW_Step(b, deltas[j]));
            assert(!memcmp(a, b, sizeof(a)));
            ++steps;
        }
    }
    assert(!C1SW_Set(a, INFINITY, 1) && !memcmp(a,b,sizeof(a)));
    for (i = 0; i < 80; i++) {
        float raw = i / 56.f;
        C1MSSSampleLevels stored;
        assert(C1MSS_Levels(raw, &stored));
        for (j = 0; j < 50; j++) {
            int value, prev;
            float w = j / 31.f;
            assert(C1SW_Level(1.f, .75f, w, raw, &value));
            assert(C1MSS_Wet(&stored,.75f,w,&prev) && value == prev);
            assert(C1SW_Level(.75f, 1.f, w, raw, &value) && value == prev);
            ++levels;
        }
    }
    {
        int value;
        assert(!C1SW_Level(1,1,1,-1,&value));
        assert(C1SW_Level(1,1,-.5f,1,&value) && value == -1024);
        assert(C1SW_Level(1,1,2,1,&value) && value == 2048);
    }
}
static void compare(const C1SWCore *a, const ArchiveCore *b) {
    _Static_assert(sizeof(C1SWCore) == sizeof(ArchiveCore),"core size");
    assert(!memcmp(a,b,offsetof(C1SWCore,data)));
    assert(!memcmp(a->data,b->data,a->total*sizeof(float)));
}
static void exercise(C1SWRoom *rooms,int rate,int room) {
    C1SWCore a;
    ArchiveCore b;
    ArchiveRoom copy[26];
    int i,j,left[2*128],right[2*128],mono[128];
    unsigned now = 111, random = 17 + 3*room;
    memcpy(copy,rooms,sizeof(copy));
    assert(C1SW_Init(&a,rate,64) && Archive_Init(&b,rate,64));
    a.wet=b.wet=1;
    C1SW_Room(&a,rooms,0,now);
    Archive_Room(&b,copy,0,now);
    compare(&a,&b);
    for (i=0;i<136;i++) {
        int n=(i%4==0)?127:(i%4==1?1:64);
        if (!i || i==96 || i==112) {
            C1SW_Room(&a,rooms+room,room,now);
            Archive_Room(&b,copy+room,room,now);
        }
        C1SW_Before(&a,now,n);
        Archive_Before(&b,now,n);
        for (j=0;j<n;j++) {
            random=random*1664525u+1013904223u;
            mono[j]=((int)(random >> 16)-32768)*1024;
            left[2*j]=right[2*j]=j;
            left[2*j+1]=right[2*j+1]=-j;
        }
        if(i<64||i==104) {
            C1SW_Send(&a,mono,n,now);
            Archive_Send(&b,mono,n,now);
            if(i%3==0) {
                C1SW_Send(&a,mono,n,now);
                Archive_Send(&b,mono,n,now);
            }
        }
        C1SW_Process(&a,left,n);
        Archive_Process(&b,right,n);
        assert(!memcmp(left,right,2*n*sizeof(int)));
        for(j=0;j<n;j++)nonzero+=left[2*j]!=j;
        frames+=n;
        if(i%17==0)compare(&a,&b);
        now+=2;
    }
    compare(&a,&b);
    C1SW_Before(&a,a.deadline,64);
    Archive_Before(&b,b.deadline,64);
    compare(&a,&b);
    C1SW_Before(&a,a.deadline+1,64);
    Archive_Before(&b,b.deadline+1,64);
    assert(!a.active);
    C1SW_Arm(&a,now);
    Archive_Arm(&b,now);
    compare(&a,&b);
    free(a.data);free(b.data);
}
int main(int argc,char **argv){
    unsigned short initial,cw;
    C1SWRoom rooms[26],saved[26];
    int i,p,r;
    for(i=0;i<26;i++){
        rooms[i].wet=(i+1)/32.f;
        rooms[i].damping=.15f+i*.025f;
        rooms[i].time=.4f+i*.13f;
        rooms[i].predelay=.00075f*i;
    }
    memcpy(saved,rooms,sizeof(saved));
    assert(!C1SW_LoadRooms(".",rooms) && !memcmp(saved,rooms,sizeof(rooms)));
    assert(C1SW_RoomIndex("StONeRoom")==5 && C1SW_RoomIndex("05")==5);
    assert(C1SW_RoomIndex("25x")==25 && C1SW_RoomIndex("26")==0);
    assert(C1SW_RoomIndex("99999999999999")==0 && C1SW_RoomIndex("other")==0);
    if(argc==2)assert(C1SW_LoadRooms(argv[1],rooms));
    __asm {fnstcw initial}
    for(p=0;p<4;p++)if(p!=1)for(r=0;r<4;r++){
        cw=(initial&~0xf00)|(p<<8)|(r<<10);
        __asm {fldcw cw}
        controller();
        for(i=0;i<26;i++){
            exercise(rooms,22050,i);
            exercise(rooms,44100,i);
        }
    }
    __asm {fldcw initial}
    assert(nonzero>10000);
    printf("PASS %s 26 rooms, 12 x87 modes, %u levels, %u steps, %u stereo frames, %u nonzero\n",
           argc==2?"installed":"generated",levels,steps,frames,nonzero);
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence", type=Path, default=EVIDENCE, help="Archived native runtime evidence directory")
    parser.add_argument("--game", type=Path)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "reference.h").write_text(reference(args.evidence), encoding="utf-8")
        (path / "reverb.c").write_text(CHECK, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/I", ROOT / "src/client", "reverb.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "reverb.exe"], cwd=path, check=True)
        if args.game:
            subprocess.run([path / "reverb.exe", args.game.resolve()], cwd=path, check=True)


if __name__ == "__main__":
    main()
