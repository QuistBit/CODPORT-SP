"""Stationary Actor pass, zero-direction discard and peer bounds on x86."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <math.h>
#include <string.h>
#include "bg_cod1_actor_stop14.h"

int main(void){
 static const float d[]={-80,-79.999f,-30,-29.999f,-24,-18,0,18,24,29.999f,30,79.999f,80};
 unsigned char path[C1PF_BYTES]={0},old[C1PF_BYTES];
 C1AS14Pool p={0};
 C1AF14Frame v={0},input;
 C1AF14Stage first;
 int i,j,k,n=sizeof(d)/sizeof(d[0]),scan=0,clear=0,bad=0;
 for(i=0;i<C1AS14_ROWS;i++)p.actors[i].state=C1AS14_FREE;
 p.owner=18;p.actors[18].state=C1AS14_LIVE;
 assert(C1AS14Scan(&p)==C1AS14_ROWS);
 p.actors[8].state=C1AS14_LIVE;
 for(i=0;i<n;i++)for(j=0;j<n;j++)for(k=0;k<n;k++){
  C1AS14Pool copy;
  double x=d[i],y=d[j],z=d[k];
  int far=x*x+y*y>=900.||z*z>=6400.;
  p.actors[8].position[0]=d[i];p.actors[8].position[1]=d[j];p.actors[8].position[2]=d[k];
  copy=p;
  assert(C1AS14Scan(&p)==(far?C1AS14_ROWS:8));
  assert(!memcmp(&copy,&p,sizeof(p)));
  clear+=far;++scan;
 }
 /* The three differences round separately to float. The squared sum
  * stays in double precision until the comparison. */
 for(i=0;i<3;i++){
  memset(p.actors[8].position,0,12);
  p.actors[8].position[i]=i==2?80.f:30.f;
  p.actors[18].position[i]=1.f/2097152.f;
  assert(C1AS14Scan(&p)==C1AS14_ROWS);
  p.actors[18].position[i]=1.f/32768.f;
  assert(C1AS14Scan(&p)==8);
  p.actors[18].position[i]=0;
 }
 p.actors[31].state=C1AS14_LIVE;
 assert(C1AS14Scan(&p)==31);
 p.actors[0].state=C1AS14_LIVE;
 assert(C1AS14Scan(&p)==0);
#define REJECT(x) do{assert(x);++bad;}while(0)
 p.actors[31].state=0;REJECT(C1AS14Scan(&p)<0);
 p.actors[31].state=C1AS14_LIVE;p.actors[31].position[0]=NAN;
 REJECT(C1AS14Scan(&p)<0);
 p.actors[31].state=C1AS14_FREE;
 p.owner=4;REJECT(C1AS14Scan(&p)<0);
 p.owner=-1;REJECT(C1AS14Scan(&p)<0);
 REJECT(C1AS14Scan(NULL)<0);
 for(i=0;i<C1AF14_ROWS;i++)v.members[i].kind=C1AF14_FREE;
 v.now=32500;v.category=1;v.owner=15;v.members[15].kind=C1AF14_ACTOR;v.empty778=1;
 C1PFSetShort(path,0x380,2);C1PFSetShort(path,0x382,7);C1PFSetShort(path,0x386,1);
 C1PFSetShort(path,0x38a,2047);C1PFSetFloat(path,0x3a4,1);
 memcpy(old,path,sizeof(old));input=v;
 assert(C1AS14Discard(path,&v)&&!C1AF14Resolve(path,&v,&first));
 assert(!memcmp(path,old,sizeof(path))&&!memcmp(&input,&v,sizeof(v)));
 v.delta[0]=.0499f;assert(C1AS14Discard(path,&v));
 v.delta[0]=.05f;REJECT(!C1AS14Discard(path,&v));
 v.delta[0]=.04f;v.delta[1]=.04f;REJECT(!C1AS14Discard(path,&v));
 v=input;C1PFSetFloat(path,0x398,1);REJECT(!C1AS14Discard(path,&v));
 C1PFSetFloat(path,0x398,0);C1PFSetFloat(path,0x39c,-.2f);REJECT(!C1AS14Discard(path,&v));
 C1PFSetFloat(path,0x39c,-0.f);assert(C1AS14Discard(path,&v));
 v.timeout=v.now+1;REJECT(!C1AS14Discard(path,&v));
 v.timeout=v.now;assert(C1AS14Discard(path,&v));
 v.nonzero11d0=1;REJECT(!C1AS14Discard(path,&v));
 v=input;v.empty778=0;REJECT(!C1AS14Discard(path,&v));
 v=input;v.members[35].kind=0;REJECT(!C1AS14Discard(path,&v));
 v=input;v.delta[1]=NAN;REJECT(!C1AS14Discard(path,&v));
 v=input;REJECT(!C1AS14Discard(NULL,&v));REJECT(!C1AS14Discard(path,NULL));
 C1PFSetShort(path,0x380,0);REJECT(!C1AS14Discard(path,&v));
 printf("PASS stationary actors=%d clear=%d refusals=%d\n",scan,clear,bad);
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        for name in ("bg_cod1_actor_stop14.h", "bg_cod1_actor_filter14.h"):
            (path / name).write_bytes((ROOT / "src/game" / name).read_bytes())
        (path / "stop.c").write_text(FIXTURE, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W2", "/fp:precise",
                        "/I" + str(ROOT / "tools/source-revisions/campaign/src/game"),
                        "/I" + str(ROOT / "src/game"), *flags, "stop.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "stop.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
