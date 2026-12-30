"""Verify the unoccupied GAME vehicle turret against independent local rays."""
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
#include "bg_cod1_vehicle_frame14.h"
#include "bg_cod1_vehicle_methods14.h"

#include "bg_cod1_vehicle_aim14.h"

static double diff(double x,double y){
    return fabs(remainder(x-y,360.));
}
static void rotate(double *x,double *y,double degrees){
    double rad=degrees*(3.14159265358979323846/180.),a=*x,b=*y;
    *x=a*cos(rad)-b*sin(rad);*y=a*sin(rad)+b*cos(rad);
}
static void ray(C1VA14Input *q,int pitch,int yaw){
    double x=125,y=0,z=0;
    rotate(&x,&z,-pitch);rotate(&x,&y,yaw);
    rotate(&y,&z,q->hull[2]);rotate(&x,&z,-q->hull[0]);rotate(&x,&y,q->hull[1]);
    q->target[0]=(float)(q->barrel[0]+x);
    q->target[1]=(float)(q->barrel[1]+y);
    q->target[2]=(float)(q->barrel[2]+z);
}
static void reject(C1V14Definition *d,C1VA14Input*q){
    C1VA14Result v,was;
    memset(&v,0xa7,sizeof(v));was=v;
    assert(!C1VA14_Aim(d,q,&v)&&!memcmp(&v,&was,sizeof(v)));
}
int main(void){
    C1V14Definition d={0};C1VA14Input q={0},before;C1VA14Result v;
    int a,b,c,p,y,n=0;uint32_t env,mx=0x5f80,after;
    d.turretVertSpanUp=90;d.turretVertSpanDown=90;
    d.turretHorizSpanLeft=d.turretHorizSpanRight=180;d.turretRotRate=120;
    q.target[0]=100;q.yaw=2;
    assert(C1VA14_Aim(&d,&q,&v)&&v.yaw==0&&v.turning==2&&!v.onTarget);
    q.yaw=1;q.turning=v.turning;
    assert(C1VA14_Aim(&d,&q,&v)&&v.yaw==0&&v.turning==1&&!v.onTarget);
    q.yaw=-.999f;q.pitch=.999f;q.turning=v.turning;
    assert(C1VA14_Aim(&d,&q,&v)&&v.pitch==0&&v.yaw==0&&!v.turning&&v.onTarget);
    q.yaw=0;q.pitch=-1;
    assert(C1VA14_Aim(&d,&q,&v)&&!v.onTarget);
    q.pitch=0;q.yaw=179;ray(&q,0,-175);
    assert(C1VA14_Aim(&d,&q,&v)&&diff(v.yaw,-175)<.006&&v.turning==2);
    q.yaw=-179;ray(&q,0,162);
    assert(C1VA14_Aim(&d,&q,&v)&&diff(v.yaw,175)<.006&&v.turning==2);
    d.turretHorizSpanLeft=10;d.turretHorizSpanRight=8;
    d.turretVertSpanUp=3;d.turretVertSpanDown=4;
    q.yaw=-8;q.turning=2;ray(&q,-40,-65);
    assert(C1VA14_Aim(&d,&q,&v)&&v.yaw==-8&&v.pitch==-3&&v.turning==1&&!v.onTarget);
    q.yaw=9;q.pitch=0;ray(&q,30,70);
    assert(C1VA14_Aim(&d,&q,&v)&&v.yaw==10&&v.pitch==4&&v.turning==1&&!v.onTarget);
    q.yaw=0;assert(C1VA14_Aim(&d,&q,&v)&&v.pitch==4&&v.turning==2&&!v.onTarget);
    q.barrel[0]=18;q.barrel[1]=-9;q.barrel[2]=64;
    __asm stmxcsr env
    __asm ldmxcsr mx
    for(a=-60;a<=60;a+=30)for(b=-360;b<=360;b+=60)for(c=-45;c<=45;c+=30)
    for(p=-75;p<=75;p+=25)for(y=-165;y<=165;y+=33){
        q.hull[0]=(float)a;q.hull[1]=(float)b;q.hull[2]=(float)c;
        ray(&q,p,y);before=q;
        assert(C1VA14_Aim(&d,&q,&v)&&!memcmp(&before,&q,sizeof(q)));
        __asm stmxcsr after
        assert((after&0xffc0)==(mx&0xffc0));
        assert(diff(v.wanted[0],p)<.00025&&diff(v.wanted[1],y)<.00025);
        assert(v.onTarget==(!p&&!y));
        assert(diff(v.pitch,p==0?0:p<0?-3:4)<.006&&diff(v.yaw,y==0?0:y<0?-6:6)<.006);
        n++;
    }
    __asm ldmxcsr env
    before=q;q.yaw=NAN;reject(&d,&q);q=before;q.hull[2]=INFINITY;reject(&d,&q);
    q=before;q.target[1]=FLT_MAX;reject(&d,&q);
    q=before;q.turning=3;reject(&d,&q);q=before;d.turretRotRate=-1;reject(&d,&q);
    d.turretRotRate=120;assert(!C1VA14_Aim(&d,&q,(C1VA14Result*)&q)&&!memcmp(&before,&q,sizeof(q)));
    puts("vehicle aim passed: 20020 hull rays, pre-step thresholds, arc, stops, decay, invalid input");
    assert(n==20020);return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "aim.c").write_text(FIXTURE, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I", GAME, "/I", ROOT / "src/game", *flags,
                        "aim.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "aim.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
