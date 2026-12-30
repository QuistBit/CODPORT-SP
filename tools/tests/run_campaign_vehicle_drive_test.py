"""Exercise the 50 ms driver command before and after the physical sweep."""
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
#include "bg_cod1_vehicle_drive14.h"

static C1V14Definition d;
static C1V14Record fresh(void){
    int children[2]={2047,2047};
    float zero[3]={0};
    C1V14Record v;
    assert(C1V14_RecordInit(77,0,zero,zero,children,&v));
    return v;
}
static void straight(void){
    for(int dir=-1;dir<=1;dir+=2){
        C1V14Record v=fresh();C1VD14Motion m;
        C1VD14Input q={dir,0,0,0};
        float speed;
        for(int i=1;i<=40;i++){
            int steps=i<=12?i:i<=16?12:i<28?28-i:0;
            q.forward=i<=16?dir*127:0;
            assert(C1VD14_Begin(&d,&v,&q,&m));
            /* The 0.05f multiply can leave a nonzero sub-unit remainder
             * while braking. 3D82D tests the stored velocity, not epsilon. */
            assert(m.moving==(v.velocity[0]!=0)&&m.throttle==(i<=16)&&!m.follow);
            if(i==28)assert(m.moving&&fabs(v.velocity[0])<0.000001);
            assert(C1VD14_Finish(&m,&v,&speed)&&fabs(speed-steps*22)<.0001);
            assert(fabs(v.localVelocity[0]-speed*dir)<.0001&&v.velocity[1]==0&&v.velocity[2]==0);
            if(i==1)assert(v.soundBlend[0]==0&&v.soundBlend[1]==0.2f);
            if(i==17)assert(v.soundBlend[0]==.2f&&v.soundBlend[1]<.8f);
        }
    }
}
static void turn(void){
    C1VD14Input q={0,-1,0,0};C1VD14Motion m;
    C1V14Record v=fresh();
    for(int i=1;i<=18;i++){
        memcpy(v.oldAngles,v.angles,12);
        assert(C1VD14_Begin(&d,&v,&q,&m));
        assert(v.angularVelocity[1]==(i<12?5*i:60)&&!m.moving&&!m.follow);
    }
    q.right=127;
    assert(C1VD14_Begin(&d,&v,&q,&m)&&v.angularVelocity[1]==55);
    q.up=1;q.viewYaw=-175;v.oldAngles[1]=178;
    assert(C1VD14_Begin(&d,&v,&q,&m)&&m.follow&&v.angularVelocity[1]==60);
    assert(v.angles[1]< -178.99f&&v.angles[1]>= -179.01f);
    q.viewYaw=177;
    assert(C1VD14_Begin(&d,&v,&q,&m)&&fabs(v.angularVelocity[1]+20)<0.00001);
    q.up=0;q.right=0;
    assert(C1VD14_Begin(&d,&v,&q,&m)&&fabs(v.angularVelocity[1]+15)<0.00001);
}
static void pulse(void){
    C1V14Record v=fresh();
    C1VD14Input q={127,0,0,0};C1VD14Motion m;C1V14Jolt impulse;
    float point[3]={-20,0,0},body[3]={0},speed=220;
    v.velocity[0]=v.localVelocity[0]=speed;
    assert(C1VF14_Jolt(&d,&v,speed,point,1,.5f,12.5f,&impulse));
    v.jolt=impulse;
    for(int i=1;i<=21;i++){
        float expected=i<10?220.0f-11.0f*i:i<=20?110.0f:132.0f;
        assert(C1VD14_Begin(&d,&v,&q,&m)&&C1VD14_Finish(&m,&v,&speed));
        assert(fabs(speed-expected)<.0001);
        assert(C1VF14_BodyStep(&v.jolt,body));
    }
}
static void headings(void){
    C1VD14Input q={1,0,0,0};C1VD14Motion m;
    float speed;
    for(int yaw=-180;yaw<=180;yaw++){
        C1V14Record v=fresh(),other=v;
        v.oldAngles[1]=other.oldAngles[1]=(float)yaw;
        q.forward=1;
        assert(C1VD14_Begin(&d,&v,&q,&m));
        q.forward=127;
        assert(C1VD14_Begin(&d,&other,&q,&m));
        assert(!memcmp(&other,&v,sizeof(v)));
        assert(C1VD14_Finish(&m,&v,&speed));
        assert(fabs(speed-22)<.00001&&fabs(v.localVelocity[1])<.00001);
        /* Only the velocity after collision can supply the next sample. */
        memset(v.velocity,0,12);
        assert(C1VD14_Finish(&m,&v,&speed)&&speed==0);
    }
}
static void refuse(void){
    C1VD14Input q={0};C1V14Record v=fresh(),before;C1VD14Motion m={0},save;
    float speed=7;
    memset(&m,0x55,sizeof(m));save=m;
    for(int i=0;i<8;i++){
        C1V14Definition cfg=d;
        v=fresh();memset(&q,0,sizeof(q));
        if(i==0)q.forward=128;
        if(i==1)q.right=-129;
        if(i==2)q.up=128;
        if(i==3)q.viewYaw=NAN;
        if(i==4)v.velocity[1]=NAN;
        if(i==5)v.localVelocity[2]=INFINITY;
        if(i==6)cfg.rotRate=-1;
        if(i==7)cfg.type=4;
        before=v;
        assert(!C1VD14_Begin(&cfg,&v,&q,&m));
        assert(!memcmp(&v,&before,sizeof(v))&&!memcmp(&m,&save,sizeof(m)));
    }
    assert(!C1VD14_Finish(&m,&v,&speed)&&speed==7);
    memset(&m,0,sizeof(m));m.axis[1][1]=NAN;
    assert(!C1VD14_Finish(&m,&v,&speed)&&speed==7&&!memcmp(&before,&v,sizeof(v)));
    assert(!C1VD14_Finish(&m,&v,v.velocity));
}
int main(void){
    uint32_t mx,reset,seen;
    unsigned short cw,orig,got;
    d.type=1;d.maxSpeed=264;d.accel=440;d.rotRate=60;d.rotAccel=100;
    straight();turn();pulse();headings();refuse();
    __asm fnstcw orig
    __asm stmxcsr reset
    cw=0x077f;mx=0x3f80;
    __asm fldcw cw
    __asm ldmxcsr mx
    straight();turn();pulse();headings();
    __asm stmxcsr seen
    __asm fnstcw got
    __asm ldmxcsr reset
    __asm fldcw orig
    assert((seen&~63u)==mx&&got==cw);
    puts("PASS 361 headings, throttle, braking, dual steering, collision velocity, jolt and 2 rounding modes");
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "drive.c").write_text(FIXTURE, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I", GAME, "/I", ROOT / "src/game", *flags,
                        "drive.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "drive.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
