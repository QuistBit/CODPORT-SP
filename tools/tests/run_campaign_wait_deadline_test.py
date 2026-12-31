"""Verify wait deadlines separately from the physical frame that runs them."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_script_chain_test import CAMPAIGN, HOST, CHECK, DISPLAY, stage

# Added only to the fixture translation unit in the temporary test directory.
READER = r"""
int observed_deadlines(GscRuntime*r,int*values,int size){
 int n=0;
 for(int k=0;k<r->task_count;k++){
  Task *t=task_at(r,k);
  if(!t->r237_enqueued)continue;
  if(n==size)return -1;
  values[n++]=t->wake_ms;
 }
 return n;
}
"""
SCENARIOS = r"""
int observed_deadlines(GscRuntime*,int*,int);
static int command(void*u,const GscDamageRequest*q,GscDamageGate g,uintptr_t token){abort();return 0;}
static int shot_request(void*u,const GscShotRequest*q,GscShotGate g,uintptr_t token,char*e,size_t n){abort();return 0;}
static void due(Trial *t,int expected){
 int a[4];
 check(t,observed_deadlines(t->vm,a,4)==4,"pending threads");
 for(int i=0;i<4;i++)if(a[i]!=expected){
  fprintf(stderr,"mismatched deadline %d/%d/%d/%d wanted %d\n",a[0],a[1],a[2],a[3],expected);
  exit(1);
 }
}
static void run(int stack,int composed,int cadence){
 Trial t;
 observerCount=0;
 start(&t,stack,composed,
       "main(){thread jumpers(1);thread shared\\listener::jumpers(2);thread peer(3);thread jumpers(4);}"
       "jumpers(i){shared\\record::emit(i);wait .05;shared\\record::emit(10+i);wait .05;shared\\record::emit(20+i);}"
       "peer(i){shared\\record::emit(i);wait .05;shared\\record::emit(10+i);wait .05;shared\\record::emit(20+i);}",
       "jumpers(i){shared\\record::emit(i);wait .05;shared\\record::emit(10+i);wait .05;shared\\record::emit(20+i);}",
       "other(){}");
 check(&t,t.count==4,"inline prefixes");
 due(&t,50);
 if(cadence==0){
  bucket(&t,50);check(&t,t.count==4,"exclusive 50");due(&t,50);
  bucket(&t,100);check(&t,t.count==8,"exclusive 100");due(&t,100);
  bucket(&t,150);
 }else if(cadence==1){
  bucket(&t,35);bucket(&t,50);check(&t,t.count==4,"split exact boundary");due(&t,50);
  bucket(&t,51);check(&t,t.count==8,"one past boundary");due(&t,100);
  bucket(&t,100);check(&t,t.count==8,"second boundary");due(&t,100);
  bucket(&t,101);
 }else{
  bucket(&t,150);
 }
 check(&t,t.count==12&&observerCount==12,"all continuations");
 for(int i=0;i<4;i++){
  expect(&t,i,1+i);expect(&t,i+4,14-i);expect(&t,i+8,21+i);
  check(&t,!physical[i]&&!bucketAt[i]&&bucketAt[i+4]==50&&bucketAt[i+8]==100,"VM time");
  check(&t,physical[i+4]==(cadence==0?100:cadence==1?51:150)&&
           physical[i+8]==(cadence==1?101:150),"host time");
 }
 finish(&t,12);
}
int main(void){
 int n=0;
 for(int stack=0;stack<2;stack++)for(int composed=0;composed<2;composed++)
 for(int carbine=0;carbine<2;carbine++)for(int name=0;name<2;name++)
 for(int cadence=0;cadence<3;cadence++){
  selectCarbine=carbine;moduleName=name?"maps/training":"maps/other";
  run(stack,composed,cadence);++n;
 }
 printf("PASS %d schedules, 4 threads, 2 modules, 50/100 ms deadlines, 3 host cadences, both VMs\n",n);
 return 0;
}
"""


def source():
    prefix = CHECK[:CHECK.index("static void lifecycle(")]
    prefix = prefix.replace("static int staleTruck;", """
static int staleTruck,selectCarbine,observerCount,physical[12],bucketAt[12];
static const char *moduleName;""")
    prefix = prefix.replace("t->calls[t->count++]", """
    GscR237FrameView v;
    assert(observerCount<12&&gsc_runtime_r237_frame_view(t->vm,&v));
    physical[observerCount]=v.host_now_ms;bucketAt[observerCount++]=v.vm_bucket_ms;
    t->calls[t->count++]""")
    prefix = prefix.replace('check(t,gsc_module_compile(g,"maps/caller",main,', """
    if(selectCarbine)check(t,gsc_program_select_r222_carbine_items(g),"item selection");
    check(t,gsc_module_compile(g,moduleName,main,""")
    return prefix.replace('gsc_program_link_with_structs(g,"maps/caller",', "gsc_program_link_with_structs(g,moduleName,") + SCENARIOS


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        # Keep the production API opaque. The reader can only observe pending tasks.
        (path / "observe.c").write_text('#include "gsc_fixture.c"\n' + DISPLAY + READER, encoding="utf-8")
        (path / "waits.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", HOST, "/I", CAMPAIGN / "src/game", "/I", HOST.parent, "waits.c", "observe.c",
                        "src/game/cod1_gsc/gsc_session.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "waits.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
