"""Verify declared MG42 row widths using local, unmodified generic_human clips."""
import argparse
from pathlib import Path
import re
import struct
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = r"""
#include <assert.h>
#include <stdio.h>
#include <fcntl.h>
#include <io.h>
#include "cod1_actor_source_pose_profile14.h"
#include "cod1_actor_turret_tree14.h"

static const unsigned roots[6]={1340,1359,1378,1397,1422,1447};
static unsigned cases,statics,marks;
static void validate(unsigned g){
 unsigned width=g<3?5:7,count=3*width,i,y,h,k;
 c1ar14Root_t*clips[21]={0};
 c1att14Tree_t t={0};
 float step=g<3?20.f:15.f;
 t.magic=C1ATT14_MAGIC;
 t.node[0].currentWeight=t.node[0].goalWeight=t.node[0].rate=1;
 for(i=0;i<count;i++){
  unsigned n,bytes,row=roots[g]+1+(2-i/width)*(1+width);
  void*data;
  assert(fread(&n,4,1,stdin)==1&&n==row+width-i%width);
  assert(c1asp14Definition[n].parent==row&&c1asp14Definition[row].parent==roots[g]);
  assert(c1asp14Definition[row].children==width&&c1asp14Definition[n].leaf>=0);
  assert(fread(&bytes,4,1,stdin)==1&&bytes&&bytes<16000000);
  data=malloc(bytes);
  assert(data&&fread(data,1,bytes,stdin)==bytes&&C1AR14_Decode(data,bytes,&clips[i]));
  free(data);t.bank[i]=clips[i];marks+=clips[i]->noteCount;statics+=!clips[i]->intervals;
  assert(clips[i]->flags&2);
 }
 for(i=1;i<4+count;i++)t.node[i].rate=1;
 for(i=4+count;i<25;i++)memset(t.node+i,0xa9,sizeof(*t.node));
 for(k=0;k<5;k++)for(y=0;y<21;y++){
  float yaw=(int)(y*7)-70.f;
  c1att14Selection_t s={0};
  c1att14Tree_t a=t,b;
  float mid,values[5];
  a.node[0].phase=clips[0]->intervals?k*.25f:0;
  b=a;
  assert(!C1ATT14_SelectWidth(6,&b,yaw,step,10,&s)&&!memcmp(&a,&b,sizeof(a)));
  b.bank[count-1]=NULL;
  assert(!C1ATT14_SelectWidth(width,&b,yaw,step,1000,&s));
  b=a;
  if(!C1ATT14_SelectWidth(width,&b,yaw,step,1000,&s)){
   printf("group=%u phase=%g yaw=%g failed\n",g,a.node[0].phase,yaw);
   fflush(stdout);exit(1);
  }
  assert(s.queriedRows==3&&s.endpoint==1&&s.upperRow==2&&s.yaw.lower<width);
  for(i=0;i<3;i++){
   c1ar14Sample_t lo,hi;
   unsigned leaf=i*width+s.yaw.lower;
   assert(C1AR14_SampleShort(clips[leaf],a.node[0].phase,&lo));
   hi=lo;
   if(s.yaw.fraction){
    assert(s.yaw.lower+1<width);
    assert(C1AR14_SampleShort(clips[leaf+1],a.node[0].phase,&hi));
   }
   mid=lo.translation[2]*(1-s.yaw.fraction)+hi.translation[2]*s.yaw.fraction;
   assert(fabsf(mid-s.rowHeight[i])<.00006f);
  }
  values[0]=s.rowHeight[0]-1;values[1]=(s.rowHeight[0]+s.rowHeight[1])*.5f;
  values[2]=s.rowHeight[1];values[3]=(s.rowHeight[1]+s.rowHeight[2])*.5f;values[4]=s.rowHeight[2]+1;
  for(h=0;h<5;h++){
   c1att14Tree_t v=a;
   c1att14Selection_t p;
   assert(C1ATT14_SelectWidth(width,&v,yaw,step,values[h],&p));
   assert(p.endpoint==(h==0?-1:h==4?1:0));
   assert(!memcmp(v.node+4+count,a.node+4+count,(21-count)*sizeof(*a.node)));
   if(h==1||h==3)assert(fabsf(p.heightFraction-.5f)<.0001f);
   if(width==7){
    c1att14Tree_t orig=a;
    c1att14Selection_t ref;
    assert(C1ATT14_Select(&orig,yaw,step,values[h],&ref));
    assert(!memcmp(&ref,&p,sizeof(ref))&&!memcmp(&orig,&v,sizeof(v)));
   }
   assert(!memcmp(&v.node[0],&a.node[0],sizeof(a.node[0])));
   for(i=0;i<count;i++)if(v.node[4+i].goalWeight>0){
    unsigned col=i%width;
    assert(col==p.yaw.lower||(p.yaw.fraction&&col==p.yaw.lower+1));
    assert(v.node[4+i].phase==a.node[0].phase);
   }
   ++cases;
  }
 }
 for(i=0;i<count;i++)C1AR14_Free(clips[i]);
}
int main(void){
 unsigned i;
 _setmode(_fileno(stdin),_O_BINARY);
 for(i=0;i<6;i++)validate(i);
 assert(fgetc(stdin)==EOF);
 printf("PASS %u MG42 selections, 108 roots, %u static, %u marks\n",cases,statics,marks);
 return 0;
}
"""


def payload(path):
    catalog = (ROOT / "src/qcommon/cod1_actor_source_pose_profile14.h").read_text(encoding="utf-8")
    index = catalog.split("c1asp14Source[C1ASP14_RESOURCES]={")[1].split("};")[0]
    clips = catalog.split("c1asp14Name[C1ASP14_RESOURCES]={")[1].split("};")[0]
    names = dict(zip(map(int, re.findall(r"\d+", index)), re.findall(r'"([^"]+)"', clips), strict=True))
    out = bytearray()
    with zipfile.ZipFile(path) as pak:
        files = {f.lower(): f for f in pak.namelist()}
        for root in (1340, 1359, 1378, 1397, 1422, 1447):
            width = 5 if root < 1397 else 7
            for y in (2, 1, 0):
                for x in range(width, 0, -1):
                    n = root + 1 + y * (width + 1) + x
                    data = pak.read(files["xanim/" + names[n].lower()])
                    out.extend(struct.pack("<II", n, len(data)) + data)
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    parser.add_argument("--pak", type=Path, required=True, help="Local original pak0.pk3")
    args = parser.parse_args()
    buf = payload(args.pak)
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        (path / "work.c").write_text(FIXTURE, encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/std:c11", "/MT", "/W3", "/fp:precise",
                        "/I" + str(ROOT / "src/qcommon"), *flags, "work.c",
                        "/link", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "work.exe"], cwd=path, input=buf, check=True)


if __name__ == "__main__":
    main()
