"""Compare forced Actor selection and the order of its visibility requests with local GAME receipts."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]

# 4C6D0 of GAME 27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577.
# Only synthetic inputs. Eye and visibility replies were supplied by the harness.
# The receipt records the death/release slot, loading refusal or protected pool,
# followed by all 6AC50 queries in order. The real trace is a separate test.
INPUT = "16b1841187313e65b5cd2d0e354e868f013230a3faa2a004d2693fd9604a1e18"
OUTPUT = "4221408109a1b946221ffbba9c61d841b28ef3aa04b888a9acd9e2090068b8bc"

C = r"""
#include <assert.h>
#include <stdio.h>
#include "bg_cod1_actor_eviction.h"

typedef struct {
    int hidden[32], fail;
    unsigned order[32], count;
    const c1EvictionActor *pool;
    const float *eye;
} Test;

static c1TeleportResult sight(void *context, unsigned i, const float *eye, const float *p) {
    Test *t=context;
    assert(i<32 && t->count<32 && !(t->pool[i].flags&4));
    assert(eye==t->eye && p==t->pool[i].point);
    t->order[t->count++]=i;
    if (t->fail) return C1_TELEPORT_UNAVAILABLE;
    return t->hidden[i]?C1_TELEPORT_REFUSED:C1_TELEPORT_ACCEPTED;
}

int main(void) {
    int loading,n;
    float eye[3],angles[3];
    unsigned hist[5]={0},total=0;
    while (scanf("%d%d",&loading,&n)==2) {
        c1EvictionActor pool[32]={0};
        c1EvictionChoice pick={41,99};
        Test t={0};
        int i,status;
        t.pool=pool;t.eye=eye;
        assert(n>=0 && n<=32);
        for (i=0;i<3;i++) assert(scanf("%f",angles+i)==1);
        for (i=0;i<3;i++) assert(scanf("%f",eye+i)==1);
        for (i=0;i<n;i++) {
            float *p=pool[i].point;
            assert(scanf("%f%f%f%u%d",p,p+1,p+2,&pool[i].flags,&t.hidden[i])==5);
        }
        for (;i<32;i++) pool[i].flags=4;
        status=C1EvictionSelect(loading,pool,eye,angles,sight,&t,&pick);
        if (status==1) {
            assert(pick.index<32 && !(pool[pick.index].flags&4));
            assert(pick.pass>=1 && pick.pass<=4);
            ++hist[pick.pass];
            printf("%u",pick.index);
        } else {
            assert(status==(loading?-2:0) && pick.index==41 && pick.pass==99);
            printf("%d",loading?-2:-1);
        }
        for (i=0;i<(int)t.count;i++) printf(" %u",t.order[i]);
        puts("");
        ++total;
        if (t.count) {
            t.fail=1;t.count=0;pick.index=51;pick.pass=9;
            assert(C1EvictionSelect(0,pool,eye,angles,sight,&t,&pick)==-1 && t.count==1);
            assert(pick.index==51 && pick.pass==9);
        }
    }
    assert(total==538 && hist[1] && hist[2] && hist[3] && hist[4]);
    return 0;
}
"""


def run(rows, look=(0,0,0), view=(0,0,0), loading=0):
    return [rows,look,view,loading]


def scenarios():
    yield run([])
    yield run([],loading=1)
    for xyzs in [
        [(0,0,0)],[(1,0,0),(2,0,0),(2,0,0)],[(1,0,0),(1,1,0),(10,0,0)],[(1,0,0),(1,2,0),(10,0,0)],
        [(-1,0,0),(0,100,0)], [(-1,0,0),(-1,0,0),(90,0,0)],[(0,1,0),(0,-1,0)],
        [(1,0,0),(1,4,0),(11,0,5),(100,0,0)], [(4,12,8),(-1,0,0),(0,19,33),(28,0,0)]]:
        for view in [(0,0,0),(0,90,0),(0,-90,0),(30,14,0)]:
            for j in range(len(xyzs)+1):
                yield run([(*p,0,int(k==j))for k,p in enumerate(xyzs)],look=view)
    rng=random.Random(2003)
    for t in range(400):
        rows=[(*[rng.randint(-2000,2000)+0.25*rng.randint(0,3)for _ in range(3)],rng.choice([0,2,4,16,6]),int(t%4==0 and rng.random()<0.45)) for _ in range(32)]
        yield run(rows,(rng.randint(-70,70),rng.randint(-360,360),rng.randint(-60,60)),[rng.randint(-500,500)for _ in range(3)])


def digest(value):
    return hashlib.sha256(json.dumps(value,separators=(',',':')).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    cases = list(scenarios())
    assert len(cases)==538 and digest(cases)==INPUT
    lines = []
    for rows, angles, eye, loading in cases:
        fields = [loading,len(rows),*angles,*eye]
        fields.extend(v for row in rows for v in row)
        lines.append(' '.join(map(str,fields)))
    with tempfile.TemporaryDirectory(prefix="actor-eviction-") as work:
        d=Path(work)
        (d/"choice.c").write_text(C,encoding="ascii")
        opts = ["/Zi","/fsanitize=address","/O1"] if args.asan else ["/O2"]
        subprocess.run(["cl","/nologo","/W3","/MT","/std:c11","/fp:precise",
                        "/D_CRT_SECURE_NO_WARNINGS","/I"+str(ROOT/"src/game"),
                        *opts,"choice.c","/link","/incremental:no"],cwd=d,check=True)
        result = subprocess.run([str(d/"choice.exe")],cwd=d,check=True,text=True,
                                input="\n".join(lines)+"\n",stdout=subprocess.PIPE)
    selected = [list(map(int,l.split())) for l in result.stdout.splitlines()]
    assert len(selected)==538 and sum(len(r)-1 for r in selected)==6816
    assert digest(selected)==OUTPUT, digest(selected)
    print("PASS 538 Actor selections, 6816 visibility queries in GAME order and failed reads")


if __name__ == "__main__":
    main()
