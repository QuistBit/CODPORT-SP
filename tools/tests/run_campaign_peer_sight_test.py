"""Compare both Actor vision rows, goal and eye data against 4096 x86 observations."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile
from random import Random
import struct

def cases():
    r=Random(621718)
    for k in range(4096):
        loc=(r.randrange(-4096,4097),r.randrange(-4096,4097),r.randrange(-300,350))
        other=tuple(x+r.randrange(-450,451) for x in loc)
        if k%11==0:other=(loc[0]+100,loc[1],loc[2])
        directions=[r.choice(((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(3,4,0))) for j in range(2)]
        choices=lambda *a:tuple(r.choice(a) for j in range(2))
        yield dict(eyes=(loc,other),directions=directions,
             hit=r.choice((0,0,0,13,157,-1)),threshold=choices(0,0.5,1.0,1.25),
             fov=choices(0,.01,.5,.75,1.),limit=choices(0,10000,160000,20000000),
             fog=r.choice((9999,10000,10001,200000,16000000)),now=r.choice((1,50,239550,81317)),
             goal=choices(0,1),enemy=choices(0,1),favorite=choices(0,1),stamp=(0,r.choice((0,1,74449,999999))))
def feed():
    for t in cases():
        v=t['eyes'][0]+t['eyes'][1]+t['directions'][0]+t['directions'][1]
        yield struct.pack('<19fi7iI',*v,*t['threshold'],*t['fov'],*t['limit'],t['fog'],t['hit'],
                          t['now'],*t['goal'],*t['enemy'],*t['favorite'],t['stamp'][1])

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <math.h>
#include "src/qcommon/cod1_actor_perception14.h"
typedef struct {float origin[3],forward[3];} C1ActorEyeCache;
@MEASURE@
typedef struct {
 float eye[2][3],heading[2][3],threshold[2],fov[2],limit[2],fog;
 uint32_t hit,now,goal[2],enemy[2],favorite[2],stamp;
} Input;
typedef struct {
 uint32_t count,time;C1ActorEyeCache eye;c1per14Row_t row;uint32_t goal[4];
} Output;
int main(void){
 Input q;
 int n=0,clear=0,blocked=0,culled=0,i,j,required,reciprocal;
 FILE*in=fopen("input.bin","rb"),*out=fopen("response.bin","wb");
 assert(in&&out&&sizeof(Input)==112&&sizeof(Output)==112);
 while(fread(&q,sizeof(q),1,in)==1){
  Output v[2]={0};
  c1per14Observation_t obs={0};
  float origin[2][3],matrix[16]={0};
  for(i=0;i<2;i++){
   Output*x=&v[i];
   x->count=4+i;x->time=q.now;
   memcpy(x->eye.origin,q.eye[i],12);memcpy(matrix+4,q.heading[i],12);
   assert(ActorEyeHeading(matrix,x->eye.forward));
   for(j=0;j<16;j++)x->row.word[j]=0x21343000+32*i+j;
   x->row.word[2]=i?q.stamp:0;
   x->goal[0]=0x5522aa00;x->goal[1]=0x111;x->goal[2]=0x222;x->goal[3]=0x333;
   origin[i][0]=q.eye[i][0]+2;origin[i][1]=q.eye[i][1]-3;origin[i][2]=q.eye[i][2]-61;
  }
  required=ActorSightRequired(&v[0].eye,v[1].eye.origin,q.fov[0],q.limit[0],q.fog,
                              q.enemy[0]||q.favorite[0]);
  assert(required>=0);
  v[0].count+=required;obs.time=q.now;obs.sentient54=14;obs.sentient58=0x72;
  memcpy(obs.observerOrigin,origin[0],12);memcpy(obs.targetOrigin,origin[1],12);
  ActorSightStore(&v[0].row,&obs,q.threshold[0],required?&q.hit:NULL,
                  q.goal[0]?v[0].goal:NULL,v[0].goal+1);
  reciprocal=ActorSightReciprocal(&v[1].row,&obs,13,0x71,q.threshold[1],required?&q.hit:NULL);
  assert(reciprocal==(required&&!q.hit));
  if(!required)culled++;else if(q.hit)blocked++;else clear++;
  assert(fwrite(v,sizeof(v),1,out)==1);n++;
 }
 assert(feof(in)&&n==4096);
 printf("clear=%d blocked=%d culled=%d\n",clear,blocked,culled);
 return fclose(in)||fclose(out);
}
"""
def source():
    s=(ROOT/'src/game/gsc_host/g_cod1_actor_spawn_sight.inc').read_text(encoding="utf-8")
    heading=s[s.index("static int ActorEyeHeading("):s.index("/* 732F0")]
    numeric=s[s.index("static int ActorSightRequired("):s.index("/* INIT and held normal")]
    return FIXTURE.replace("@MEASURE@",heading+numeric)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--asan",action="store_true")
    flags=["/Od","/Zi","/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    data=b"".join(feed())
    assert hashlib.sha256(data).hexdigest()=="cf972723475ed142483c44672520ec0f6077a5845f0d57309794f628b40b0272"
    with tempfile.TemporaryDirectory() as work:
        path=Path(work)
        (path/"input.bin").write_bytes(data)
        (path/"peer.c").write_text(source(),encoding="utf-8")
        subprocess.run(["cl","/nologo","/std:c11","/MT","/W3","/fp:precise",
                        "/D_CRT_SECURE_NO_WARNINGS","/I",ROOT,*flags,"peer.c",
                        "/link","/incremental:no"],cwd=path,check=True)
        subprocess.run([path/"peer.exe"],cwd=path,check=True)
        answer=(path/"response.bin").read_bytes()
        assert len(answer)==4096*224
        assert hashlib.sha256(answer).hexdigest()=="9748f1d492879a37de080b4d3b2ee1102adf1d6920fb698de7f663770c1bf040"
        print("PASS 4096 Actor pairs, 8192 rows, both head caches, reciprocal visibility and goal writes")

if __name__=="__main__":
    main()
