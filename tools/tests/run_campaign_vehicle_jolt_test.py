"""Check the GAME impact projections and the separate post-contact clock."""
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

static unsigned bits(float f){unsigned v;memcpy(&v,&f,4);return v;}
static C1V14Record r;
static C1V14Definition d;
static float hit[3]={-5,0,0};
static void clockTrace(void){
 /* Generated separately from sin(36*t*f32(pi)*f32(1/180)) and rounded gain. */
 static const unsigned expected[]={
  0,0x40d66c90,0x412457b2,0x411b3661,0x40b4914d,0xb5c57ea8,0xc09dff28,0xc0ed623a,
  0xc0db1f95,0xc07847c4,0x3603a9c4,0x404b237d,0x4092150e,0x407fa4d3,0x40076cf2,
  0xb5c57ea1,0xbfb4914f,0xbfdb1f8c,0xbf921500,0xbeb49121};
 C1V14Jolt j,last;C1V14Record frame,base;C1VC14Result ev;
 float body[3]={8,34,10};
 assert(C1VF14_Jolt(&d,&r,80,hit,2,.75f,11,&j));
 assert(j.pitch==12&&j.roll==0&&j.gain==1&&j.phase==0&&j.speed==60&&j.decel==(float)(11.*17.6f));
 base=r;base.jolt=j;
 assert(C1VF14_Frame(NULL,0,&d,&base,0,1,80,&frame,&ev)&&ev.speed==80);
 assert(!memcmp(&frame.jolt,&j,sizeof(j)));
 for(int i=0;i<20;i++){
  base=frame;
  assert(C1VF14_Frame(NULL,0,&d,&base,0,0,80,&frame,&ev)&&ev.speed==80);
  assert(!memcmp(&frame.jolt,&base.jolt,sizeof(j)));
  assert(C1VF14_BodyStep(&frame.jolt,body));
  assert(body[1]==34&&body[2]==0&&bits(body[0])==expected[i]);
  assert(frame.jolt.phase==36*(i+1)&&frame.jolt.speed==60);
 }
 last=frame.jolt;assert(bits(last.gain)==0xb4280000);
 for(int i=0;i<5;i++){
  assert(C1VF14_BodyStep(&frame.jolt,body));
  assert(!memcmp(&last,&frame.jolt,sizeof(last))&&bits(body[0])==expected[19]);
 }
 assert(C1VF14_Jolt(&d,&frame,123,hit,-1,0,0,&j));
 assert(!j.speed&&!j.decel&&!j.pitch&&!j.roll&&j.phase==0&&j.gain==1);
 assert(C1VF14_BodyStep(&j,body)&&!body[0]&&body[1]==34);
}
static void projection(void){
 C1V14Jolt j;float p[3]={0,0,64};C1V14Record q=r;
 assert(C1VF14_Jolt(&d,&q,20,p,1,0,0,&j)&&!j.pitch&&!j.roll);
 p[2]=0;
 assert(C1VF14_Jolt(&d,&q,20,p,1,0,0,&j)&&!j.pitch&&!j.roll);
 p[1]=7;
 assert(C1VF14_Jolt(&d,&q,20,p,.25f,1,0,&j)&&j.pitch==0&&j.roll==2&&j.speed==20);
 q.angles[1]=90;
 assert(C1VF14_Jolt(&d,&q,20,p,1,0,0,&j)&&fabs(j.pitch+12)<1e-5&&fabs(j.roll)<1e-5);
 for(int a=-85;a<=85;a+=5)for(int b=-180;b<=180;b+=15)for(int c=-90;c<=90;c+=15){
  double rad=3.14159265358979323846/180.,sy=sin(b*rad),cy=cos(b*rad),sp=sin(a*rad),cp=cos(a*rad);
  double sr=sin(c*rad),cr=cos(c*rad);
  double fx=cp*cy,fy=cp*sy,fz=-sp,rx=cr*sy-sr*sp*cy,ry=-cr*cy-sr*sp*sy,rz=-sr*cp;
  q.angles[0]=(float)a;q.angles[1]=(float)b;q.angles[2]=(float)c;
  /* Length 13, with 12 units orthogonal to the projection. */
  p[0]=(float)(-3*fx-4*rx-12*(fy*rz-fz*ry));
  p[1]=(float)(-3*fy-4*ry-12*(fz*rx-fx*rz));
  p[2]=(float)(-3*fz-4*rz-12*(fx*ry-fy*rx));
  assert(C1VF14_Jolt(&d,&q,100,p,1,.67f,11,&j));
  assert(fabs(j.pitch-7.2)<.00002&&fabs(j.roll-6.4)<.00002&&fabs(j.speed-67)<.00001);
 }
}
static void bad(void){
 C1V14Jolt j,z;C1V14Record q=r;C1VC14Result ev;float body[3]={9,8,7};
 memset(&z,0x55,sizeof(z));j=z;
 assert(!C1VF14_Jolt(&d,&r,1,hit,1,-1,0,&j));
 assert(!C1VF14_Jolt(&d,&r,1,hit,1,2,0,&j));
 assert(!C1VF14_Jolt(&d,&r,1,hit,1,1,-.01f,&j));
 assert(!C1VF14_Jolt(&d,&r,1,hit,1,1,FLT_MAX,&j));
 assert(!C1VF14_Jolt(&d,&r,NAN,hit,1,1,0,&j));
 assert(!C1VF14_Jolt(&d,&r,1,hit,NAN,1,0,&j));
 assert(!C1VF14_Jolt(&d,&r,1,hit,1,1,0,&r.jolt));
 q.angles[1]=FLT_MAX;
 assert(!C1VF14_Jolt(&d,&q,1,hit,1,1,0,&j)&&!memcmp(&z,&j,sizeof(j)));
 q=r;q.jolt.pitch=NAN;
 assert(!C1VF14_BodyStep(&q.jolt,body)&&body[0]==9&&body[2]==7);
 assert(!C1VF14_Frame(NULL,0,&d,&q,0,0,0,&r,&ev));
 q=r;q.values190[5]=.5f;
 assert(!C1VF14_Frame(NULL,0,&d,&q,0,0,0,&r,&ev));
 q.targetActive=1;q.targetEntity=2047;
 C1V14Record active;
 assert(C1VF14_Frame(NULL,0,&d,&q,0,0,0,&active,&ev)&&active.values190[5]==.5f);
 q.targetEntity=8;
 assert(C1VF14_Frame(NULL,0,&d,&q,0,0,0,&active,&ev)&&active.targetEntity==8);
 q.values190[5]=NAN;
 assert(!C1VF14_Frame(NULL,0,&d,&q,0,0,0,&active,&ev));
}
int main(void){
 int child[2]={2047,2047};float zero[3]={0};unsigned mx,reset,seen;
 unsigned short cw,orig,got;
 assert(C1V14_RecordInit(7,0,zero,zero,child,&r));
 d.maxBodyPitch=12;d.maxBodyRoll=8;
 clockTrace();projection();bad();
 __asm fnstcw orig
 __asm stmxcsr reset
 cw=0x077f;mx=0x3f80;
 __asm fldcw cw
 __asm ldmxcsr mx
 clockTrace();
 __asm stmxcsr seen
 __asm fnstcw got
 __asm ldmxcsr reset
 __asm fldcw orig
 assert((seen&~63u)==mx&&got==cw);
 puts("PASS 11375 oblique projections, 20 pulse samples under two rounding modes, restart and refusal");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "jolt.c").write_text(FIXTURE, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I", GAME, "/I", ROOT / "src/game", *flags,
                        "jolt.c", "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "jolt.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
