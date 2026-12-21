"""Exercise the moving-parent path for a scripted Actor's world pose."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"

FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include "bg_cod1_entity_link_math.h"

static void close3(const float *a,const float *b){
    for(int k=0;k<3;k++)assert(fabsf(a[k]-b[k])<.001f);
}

static void fixed_reference(void){
    const float start[3]={100,20,7},destination[3]={-500,341,93},zero[3]={0};
    const float source[3]={105,18,8},desired[3]={-498,346,94},turn[3]={0,90,0};
    float parent[12],initial[12],reference[12],prior[12],local[12],world[12];
    float pos[3],angles[3],base[3]={0,30,0};
    assert(C1EL_Frame(start,zero,initial)&&C1EL_Inverse(initial,reference));
    memcpy(prior,reference,sizeof(prior));
    for(int i=0;i<1200;i++){
        memcpy(pos,source,12);memcpy(angles,base,12);
        assert(C1EL_Frame(i%2?destination:start,i%2?turn:zero,parent));
        assert(C1EL_Record(reference,parent,pos,angles,local));
        assert(!memcmp(reference,prior,sizeof(prior)));
        close3(pos,i%2?desired:source);
        assert(fabsf(angles[1]-(i%2?120.f:30.f))<.001f);
        assert(C1EL_Multiply(local,parent,world));
        close3(world+9,pos);
    }
    parent[0]=NAN;
    memcpy(prior,local,sizeof(prior));
    memcpy(pos,source,12);memcpy(angles,base,12);
    assert(!C1EL_Record(reference,parent,pos,angles,local));
    assert(!memcmp(pos,source,12)&&!memcmp(angles,base,12)&&!memcmp(prior,local,sizeof(prior)));
}

static void tagged_seat(void){
    const float tag[4][3]={{0,1,0},{-1,0,0},{0,0,1},{5,2,4}};
    const float a[3]={0,90,0},b[3]={0,180,0},zero[3]={0};
    const float o[3]={20,40,9},target[3]={18,45,13},final[3]={-5,-2,4};
    float parent[12],reference[12],pos[3],angles[3],local[12],pose[12],identity[12];
    assert(C1EL_Parent(o,a,1,tag,parent)&&C1EL_Angles(parent,angles));
    close3(parent+9,target);memcpy(pos,target,12);
    assert(C1EL_Bind(parent,1,zero,zero,local,reference));
    assert(C1EL_Parent(zero,b,1,tag,parent));
    assert(C1EL_Record(reference,parent,pos,angles,local));
    close3(pos,final);assert(fabsf(angles[1]-270)<.001f);
    assert(C1EL_Frame(zero,zero,identity));
    for(int i=0;i<12;i++)assert(fabsf(local[i]-identity[i])<.001f);
    assert(C1EL_Frame(pos,angles,pose));
    for(int i=0;i<12;i++)assert(fabsf(pose[i]-parent[i])<.001f);
    assert(!C1EL_Parent(zero,b,1,NULL,parent));
}

int main(void){
    fixed_reference();tagged_seat();
    puts("PASS actor moving parent, 1200 alternating transforms, named seat, local rebind and invalid frames");
    return 0;
}
"""

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "actorlink.c").write_text(FIXTURE, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I" + str(GAME), "/I" + str(ROOT / "src/game"),
                        *flags, "actorlink.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "actorlink.exe"], cwd=path, check=True)

if __name__ == "__main__":
    main()
