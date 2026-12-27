"""Exercise campaign scalar instructions in both VMs and at the x86 conversion boundary."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import CAMPAIGN, ROOT, stage

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include "gsc_fixture.c"
#include "gsc_session.h"

void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
static int trial,seen,live;
static int cert(uint64_t k){return k==77&&live;}
static int valid(void*u,const GscEntityRef*e){return e->slot==71&&e->epoch==101&&e->generation==2;}
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){
 *f=1;*e=(GscEntityRef){101,71,2};return 1;
}
static int publish(void*u,const GscEntityRef*e,const float*p,char*m,size_t n){
 const uint32_t expected[][3]={
  {0x358637c5u,0x36a7c5b6u,0x00000000u},
  {0x40000000u,0x40800000u,0x3f800000u},
  {0xbf800000u,0x00000000u,0x3f800000u}
 };
 assert(!trial&&valid(u,e)&&seen<3);
 assert(!memcmp(p,expected[seen],12));++seen;return 1;
}
static int player(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*r,char*err,size_t n,int(*f)(void*),void*c){abort();return 0;}
static int draw(void*u,uint64_t id,int t,GscRandomFloatRequest*r,char*m,size_t n){abort();return 0;}
static int rng(void*u,uint64_t id,int t,GscRandomIntRequest*r,char*m,size_t n){abort();return 0;}
static int gate(void*u,uint64_t id,int t,int k,int p,int*on,char*e,size_t n){*on=0;return 1;}
static int sink(void*u,uint64_t id,int t,const GscConsoleEvent*v,char*e,size_t n){abort();return 0;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*e){abort();return 0;}
static void release(void*u,const GscSessionSource*s){}
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 if(!strcmp(path,"maps/numbers.gsc")){
  text="main(){maps\\shared::work(100,100000000-100);wait .05;maps\\shared::more(16777217,16777219);}";
  if(trial==1)text="main(){x=0;v=(float)100000001 / x;}";
  if(trial==2)text="main(){x=2147483647;v=(int)((float)x);}";
  if(trial==3)text="main(){x=2000000000;v=(float)x*x;v=v*v;v=v*v;}";
 }
 if(!strcmp(path,"maps/shared.gsc"))text=
  "work(a,b){x=(float)a/b; save(x,x*5,((float)b-99999904));}"
  "more(a,b){x=(float)a;y=(float)b;save(x/8388608,(y-x),a-16777216);"
  "save((((int)x)-a),(((int)y)-16777220),((float)(-b)/-16777220));}"
  "save(a,b,c){e=getent(\"log\",\"targetname\");e setorigin((a,b,c));}";
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void verify(int stack,int bad){
 char error[512]={0};uint64_t id;
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,publish,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,sink,sink};
 GscPlayerNativeHost p={NULL,player};
 GscSessionRandomIntHost integers={NULL,rng};
 GscSessionRandomFloatHost fractions={NULL,draw};
 GscMapExecutionCertificate map={77,cert};
 GscSession*s;int ok;
 trial=bad;seen=0;live=1;controls.setorigin=publish;
 s=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,&integers,&fractions,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s mode=%d case=%d %s\n",#call,stack,bad,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
 MUST(gsc_session_select_map_source_float(s,error,sizeof(error)));
 MUST(gsc_session_load(s,"maps/numbers.gsc",1,&id,error,sizeof(error)));
 if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
 ok=gsc_session_start(s,id,700,error,sizeof(error));
 if(bad){
  assert(!ok&&!seen&&strstr(error,bad==2?"outside signed int32":"outside finite binary32"));
 }else{
  MUST(ok&&seen==1);
  MUST(gsc_session_advance(s,id,800,error,sizeof(error)));
  assert(seen==3);
 }
 MUST(gsc_session_destroy(s,error,sizeof(error)));
}
/* Independent x87 reference for the signed int materialization. */
static uint32_t reference(int32_t v){
 unsigned char state[108];const unsigned short nearest=0x027f;
 float stored;uint32_t bits;
 __asm fnsave state
 __asm fldcw nearest
 __asm fild v
 __asm fstp stored
 __asm frstor state
 memcpy(&bits,&stored,4);return bits;
}
static void arithmetic(void){
 const int32_t edge[]={INT32_MIN,INT32_MIN+1,-99999900,-16777219,-16777217,-1,0,
                       1,16777215,16777216,16777217,16777219,99999900,INT32_MAX};
 const uint32_t invalid[]={0x7f800000u,0xff800000u,0x7f800001u,0xffc00000u};
 uint32_t i,bits=0,seed=1;int32_t whole;Value n={0};
 n.kind=V_NUMBER;n.integer=n.integer_exact=1;n.number=42.f;
 for(i=0;i<65536;i++){
  seed=1664525u*seed+1013904223u;
  if(i<sizeof(edge)/sizeof(edge[0]))n.integer_value=edge[i];
  else memcpy(&n.integer_value,&seed,4);
  assert(r232_source_number(NULL,&n,1,1,&bits)&&bits==reference(n.integer_value));
 }
 assert(!r232_source_float_binary('/',0x42c80000,0x4cbebc14,&bits));
 assert(!r232_source_float_int(0x4cbebc14,&whole));
 assert(r232_source_binary('/',0x42c80000,0x4cbebc14,1,&bits)&&bits==0x358637c5u);
 assert(r232_source_binary('*',bits,0x40a00000,1,&bits)&&bits==0x36a7c5b6u);
 assert(r232_source_binary('/',0,0xbf800000,1,&bits)&&bits==0x80000000u);
 assert(!r232_source_binary('/',0x3f800000,bits,1,&bits)&&bits==0x80000000u);
 assert(!r232_source_binary('*',0x7f7fffff,0x40000000,1,&bits)&&bits==0x80000000u);
 assert(r232_source_truncate(0xcf000000,1,&whole)&&whole==INT32_MIN);
 assert(!r232_source_truncate(0xcf000001,1,&whole)&&whole==INT32_MIN);
 assert(!r232_source_truncate(0x4f000000,1,&whole)&&whole==INT32_MIN);
 assert(r232_source_truncate(0x4effffff,1,&whole)&&whole==INT32_MAX-127);
 for(i=0;i<sizeof(invalid)/sizeof(invalid[0]);i++){
  assert(!r232_source_truncate(invalid[i],1,&whole)&&whole==INT32_MAX-127);
  assert(!r232_source_binary('+',invalid[i],0x3f800000,1,&bits)&&bits==0x80000000u);
  assert(!r232_source_binary('-',0x3f800000,invalid[i],1,&bits)&&bits==0x80000000u);
 }
 puts("PASS 65536 signed x87 comparisons, large finite values, legacy limits and refused overflow");
}
int main(void){
 arithmetic();
 for(int stack=0;stack<=1;stack++)for(int k=0;k<4;k++)verify(stack,k);
 puts("PASS two linked modules in both VMs, mixed arithmetic across wait, 6 invalid operations");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        (path / "numbers.c").write_text(CHECK, encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", CAMPAIGN / "src/game", "/I", ROOT / "src/game", "numbers.c",
                        "src/game/cod1_gsc/gsc_native_imports.c", "src/game/cod1_gsc/gsc_session.c",
                        "/link", "/opt:ref", "/incremental:no"], cwd=path, check=True)
        subprocess.run([path / "numbers.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
