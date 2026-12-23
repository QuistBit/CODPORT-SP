"""Exercise the vehicle sweep in a controlled world, including interrupted trace calls."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_player_link_test import ROOT, GAME

FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <float.h>
#include "bg_cod1_vehicle14.h"
#include "bg_cod1_vehicle_move14.h"

enum {FLOOR,AIR,SLOPE,STEP,LEDGE,OVERHANG,SOLID,RECOVER,REPEATED};
typedef struct {int mode,calls,stop,cut,open,seen[27];float grade;} Site;
static int sweep(void *c,const float*s,const float*e,const float*lo,const float*hi,
                 int pass,uint32_t mask,C1APTrace*r){
    Site *site=c;
    int n=++site->calls,kind=site->mode;
    assert(pass==77&&mask==0x810211);
    assert(lo[0]==-75&&lo[1]==-75&&!lo[2]&&hi[0]==75&&hi[1]==75&&hi[2]==150);
    assert(n<40);
    r->fraction=1;r->entity=2047;memcpy(r->end,e,12);
    if(site->cut==n){
        switch(site->stop){
        case 0:return 0;
        case 1:((float*)s)[0]++;break;
        case 2:((float*)e)[1]++;break;
        case 3:((float*)hi)[2]--;break;
        case 4:((float*)lo)[1]--;break;
        case 5:r->fraction=NAN;break;
        case 6:r->normal[0]=INFINITY;break;
        case 7:r->end[1]=NAN;break;
        case 8:r->startsolid=2;break;
        }
        return 1;
    }
    if(n==1){
        assert(s[2]==0.25f&&e[2]==-0.25f);
        if(kind==AIR)return 1;
        r->entity=2046;r->end[2]=0;r->fraction=.5f;r->normal[2]=1;
        if(kind==SLOPE){
            r->normal[0]=-site->grade;
            r->normal[2]=sqrtf(1-site->grade*site->grade);
        }
        if(kind==SOLID||kind==RECOVER)r->startsolid=r->allsolid=1;
        return 1;
    }
    if((kind==RECOVER||kind==SOLID)&&!memcmp(s,e,12)){
        int k=(int)((s[0]+1)*9+(s[1]+1)*3+s[2]+1);
        assert(k>=0&&k<27&&k!=13&&!site->seen[k]++);
        if(kind==SOLID||n<=site->open){
            r->fraction=0;r->startsolid=1;
        }
        return 1;
    }
    if(kind==RECOVER&&n==site->open+2){
        assert(e[2]==s[2]-1);
        r->fraction=.5f;r->end[2]=s[2]-.5f;r->normal[2]=1;
        return 1;
    }
    if(kind==FLOOR||kind==SLOPE||kind==AIR||kind==RECOVER||kind==SOLID)return 1;
    if(kind==REPEATED&&n<=5){
        r->fraction=0;r->normal[2]=1;memcpy(r->end,s,12);
        return 1;
    }
    if(n==2){
        assert(s[2]==0&&e[0]==5);
        r->fraction=.2f;r->normal[0]=-1;r->end[0]=1;
    }else if(n==3){
        assert(s[0]==1&&e[0]<s[0]&&e[0]>.9f);
    }else if(n==4||kind==REPEATED){
        if(kind==REPEATED)return 1;
        assert(s[2]==0&&e[2]==-18);
        r->fraction=0;r->normal[2]=1;r->end[2]=0;
    }else if(n==5){
        assert(s[2]==0&&e[2]==18);
        if(kind==OVERHANG)r->startsolid=1;
        if(kind==LEDGE){r->fraction=.5f;r->end[2]=9;}
    }else if(n==6){
        assert(e[0]==5&&s[0]==0&&s[2]==(kind==STEP?18:9));
    }else{
        assert(n==7&&e[0]==5&&!e[2]);
        r->fraction=.5f;r->end[2]=s[2]*.5f;r->normal[2]=1;
    }
    return 1;
}
static C1V14Record fresh(void){
    C1V14Record v={0};v.entity=77;v.velocity[0]=100;
    return v;
}
static void check(void){
    for(int k=FLOOR;k<=REPEATED;k++){
        Site s={k};C1V14Record v=fresh();s.grade=.6f;s.open=26;
        assert(C1VD14_Move(&v,sweep,&s,0x810211));
        switch(k){
        case FLOOR:assert(s.calls==2&&v.origin[0]==5&&!v.origin[2]&&v.velocity[0]==100);break;
        case AIR:assert(s.calls==2&&v.origin[0]==5&&v.origin[2]==-1&&v.velocity[2]==-40);break;
        case SLOPE:assert(s.calls==2&&fabs(v.origin[0]-4)<.00001&&fabs(v.origin[2]-3)<.00001);break;
        case STEP:assert(s.calls==7&&v.origin[0]==5&&v.origin[2]==9);break;
        case LEDGE:assert(s.calls==7&&v.origin[0]==5&&v.origin[2]==4.5f);break;
        case OVERHANG:assert(s.calls==5&&v.origin[0]<1&&v.origin[0]>.9f&&v.velocity[0]<0);break;
        case SOLID:assert(s.calls==28&&v.origin[2]==-1);break;
        case RECOVER:assert(s.calls==29&&v.origin[0]==4&&v.origin[1]==1&&v.origin[2]==-1.5f);break;
        case REPEATED:assert(s.calls==6&&v.velocity[2]==4);break;
        }
        for(int i=1;i<=s.calls;i++)for(int j=0;j<9;j++){
            Site fail={k,0,j,i,26};C1V14Record before=fresh(),copy=before;
            fail.grade=.6f;
            assert(!C1VD14_Move(&copy,sweep,&fail,0x810211)&&fail.calls==i&&!memcmp(&copy,&before,sizeof(copy)));
        }
    }
}
static void profiles(void){
    for(int j=-700;j<=700;j++){
        Site s={SLOPE};
        C1V14Record v=fresh();
        s.grade=j/1000.f;
        assert(C1VD14_Move(&v,sweep,&s,0x810211));
        assert(s.calls==2&&fabs(v.origin[2]-s.grade*5.0)<0.00001);
        assert(fabs(v.origin[0]-5.0*sqrt(1.0-(double)s.grade*s.grade))<.00001);
    }
    for(int i=1;i<=26;i++){
        Site s={RECOVER};C1V14Record v=fresh();
        s.open=i;
        assert(C1VD14_Move(&v,sweep,&s,0x810211)&&s.calls==3+i);
    }
    {
        Site s={FLOOR};C1V14Record v=fresh();
        v.velocity[0]=0;
        assert(C1VD14_Move(&v,sweep,&s,0x810211)&&!s.calls);
        v.velocity[0]=100;v.velocity[2]=11;
        assert(C1VD14_Move(&v,sweep,&s,0x810211)&&s.calls==2&&v.velocity[2]==-29);
    }
}
int main(void){
    uint32_t mx,reset,seen;
    unsigned short cw,orig,got;
    check();profiles();
    __asm fnstcw orig
    __asm stmxcsr reset
    cw=0x077f;mx=0x3f80;
    __asm fldcw cw
    __asm ldmxcsr mx
    check();
    __asm stmxcsr seen
    __asm fnstcw got
    __asm ldmxcsr reset
    __asm fldcw orig
    assert((seen&~63u)==mx&&got==cw);
    puts("PASS 1401 grades, 26 recoveries, air, stairs, low ceiling, repeated planes and 9 failures per trace");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "move.c").write_text(FIXTURE, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I", GAME, "/I", ROOT / "src/game", *flags,
                        "move.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "move.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
