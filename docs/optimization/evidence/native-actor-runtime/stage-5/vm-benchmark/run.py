"""Paired 240x32 GSC benchmark. prepare/build before reserving the timing window."""
import argparse
import csv
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import shutil
import statistics
import subprocess
import time
import zipfile

BASE="e4bcfc2a9ed8d2479c1a1fe06420a4b186eb4ece"
ROOT=Path(__file__).resolve().parent
ARMS=("old-stack","new-stack","new-classic","old-classic")
ORDERS=((0,1,3,2),(1,2,0,3),(2,3,1,0),(3,0,2,1))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name,data):
    (ROOT/name).write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")


def change(src,old,new):
    if src.count(old)!=1: raise ValueError(old)
    return src.replace(old,new)


def prepare(repo,current):
    data=subprocess.check_output(["git","archive","--format=zip",BASE,"src"],cwd=repo)
    old=ROOT/"old-source"
    with zipfile.ZipFile(io.BytesIO(data)) as arc: arc.extractall(old)
    candidate=ROOT/"new-source"
    shutil.copytree(current/"src",candidate/"src",dirs_exist_ok=True)
    original=subprocess.check_output(["git","show",BASE+":tools/tests/gsc_stack_compare.c"],cwd=repo).decode("utf-8")
    orig_sha=hashlib.sha256(original.encode()).hexdigest()
    src=original.split('static void bench(int stack)')[0]
    src=change(src,'#include "../../src/game/cod1_gsc/gsc_fixture.h"','#include "gsc_fixture.h"')
    at="static void prepare_profile("
    src=change(src,at,'''static double seconds(void);
static double parse_time,link_time,vm_time,compile_time;
'''+at)
    for first,last,label in (
        ("require(t, gsc_module_compile", 'sizeof(t->why)), "parse");',"parse_time"),
        ("require(t, gsc_program_link_with_names",'sizeof(t->why)), "link");',"link_time"),
        ("t->vm = gsc_runtime_new_with_names",'require(t, t->vm != NULL, "create runtime");',"vm_time")):
        src=change(src,first,label+" = seconds();\n    "+first)
        src=change(src,last,last+"\n    "+label+" = seconds()-"+label+";")
    src=change(src,"if (stack)\n        require(t, gsc_runtime_select_stack_vm","if (stack) {\n        compile_time=seconds();\n        require(t, gsc_runtime_select_stack_vm")
    src=change(src,'sizeof(t->why)), "select stack VM");','sizeof(t->why)), "select stack VM");\n        compile_time=seconds()-compile_time;\n    }')
    bench=original[original.index("static void bench"):original.index('#include "gsc_stack_roots.inc"')]
    bench=bench[:bench.index("    finish(&t);")]
    bench=change(bench,'int i, j;','int i, j; double start,teardown;')
    bench=change(bench,'require(&t, gsc_start','start=seconds(); require(&t, gsc_start')
    bench=change(bench,'"start benchmark");','"start benchmark"); start=seconds()-start;')
    bench+='''
    teardown=seconds();finish(&t);teardown=seconds()-teardown;
    printf("setup,%.9f,%.9f,%.9f,%.9f,%.9f,%.9f,%d,%d\\n",
           parse_time*1000,link_time*1000,vm_time*1000,compile_time*1000,start*1000,teardown*1000,
           steps*240,(int)sizeof(void*));
    for(i=0;i<steps;i++)printf("tick,%d,%.9f\\n",i,samples[i]);
}
int main(int argc,char **argv) {
    if(argc!=2 || (strcmp(argv[1],"stack") && strcmp(argv[1],"classic")))return 2;
    bench(!strcmp(argv[1],"stack"));return 0;
}
'''
    h=ROOT/"driver.c";h.write_text(src+bench,encoding="utf-8")
    receipt=dict(baseline=BASE,harness_source_commit=orig_sha,harness_sha256=sha(h),source={})
    for label,source in (("old",old),("new",candidate)):
        files={str(p.relative_to(source)).replace("\\","/"):sha(p) for p in sorted((source/"src/game/cod1_gsc").rglob("*")) if p.is_file()}
        (ROOT/(label+"-gsc-sources.json")).write_text(json.dumps(files,indent=1)+"\n")
        receipt["source"][label]=hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()
    save("input.json",receipt)


def build():
    cl=shutil.which("cl")
    if not cl: raise SystemExit("Use x86 Native Tools Command Prompt (cl.exe)")
    version=subprocess.run(["cl"],capture_output=True,text=True,encoding="mbcs",errors="replace")
    report=dict(cl=cl,cl_sha256=sha(Path(cl)),version=(version.stderr+version.stdout).splitlines()[:3])
    for label in ("old","new"):
        out=ROOT/(label+"-bin")
        out.mkdir(exist_ok=True)
        vm=ROOT/(label+"-source")/"src/game/cod1_gsc"
        command=[cl,"/nologo","/std:c11","/O2","/Gy","/D_CRT_SECURE_NO_WARNINGS","/I"+str(vm),str(ROOT/"driver.c"),
                 *[str(vm/n) for n in ("gsc_fixture.c","gsc_session.c","gsc_native_imports.c")],
                 "/Fe:compare.exe","/link","/OPT:REF","/STACK:8388608"]
        start=time.perf_counter()
        with (out/"build.log").open("wb") as log:
            subprocess.run(command,cwd=out,stdout=log,stderr=subprocess.STDOUT,check=True)
        report[label]=dict(command=command,build_seconds=time.perf_counter()-start,exe_sha256=sha(out/"compare.exe"))
    save("build.json",report)


def sample(arm):
    label,mode=arm.split("-")
    out=subprocess.check_output([str(ROOT/(label+"-bin")/"compare.exe"),mode],text=True).splitlines()
    setup=out[0].split(",")
    if setup[0]!="setup" or setup[-2:]!=["57600","4"]: raise ValueError(out[:1])
    ticks=[float(row.split(",")[2]) for i,row in enumerate(out[1:]) if row.startswith(f"tick,{i},")]
    if len(ticks)!=240: raise ValueError((arm,len(ticks)))
    return dict(zip(("parse","link","vm_create","bytecode","start","teardown"),map(float,setup[1:7]))),ticks


def execute(rounds):
    if rounds<=0 or rounds%4: raise SystemExit("rounds must be a positive multiple of four")
    recorded=[]
    for arm in ARMS: sample(arm)
    with (ROOT/"ticks.csv").open("w",newline="") as fp:
        writer=csv.writer(fp)
        writer.writerow(("round","position","arm","tick","scheduler_ms"))
        for i in range(rounds):
            for pos,index in enumerate(ORDERS[i%4]):
                arm=ARMS[index]
                setup,ticks=sample(arm)
                ordered=sorted(ticks)
                recorded.append(dict(round=i+1,position=pos+1,arm=arm,**setup,total=sum(ticks),
                                     p50=ordered[120],p95=ordered[227],maximum=ordered[-1]))
                writer.writerows((i+1,pos+1,arm,t,f"{v:.9f}") for t,v in enumerate(ticks))
    save("rounds.json",recorded)
    summary={}
    for arm in ARMS:
        rr=[r for r in recorded if r["arm"]==arm]
        summary[arm]={key:statistics.median(q[key] for q in rr)
                      for key in ("parse","link","vm_create","bytecode","start","teardown","total","p50","p95","maximum")}
    for a,b in (("old-stack","new-stack"),("old-classic","new-classic"),("new-classic","new-stack")):
        pairs=[]
        for i in range(1,rounds+1):
            row={r["arm"]:r for r in recorded if r["round"]==i}
            pairs.append(100*(row[b]["total"]/row[a]["total"]-1))
        summary[a+"_to_"+b]={"median_paired_pct":statistics.median(pairs),"range_pct":[min(pairs),max(pairs)],
                              "pairs_faster":sum(n<0 for n in pairs)}
    save("summary.json",summary)
    print(json.dumps(summary,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("prepare","build","run"))
    parser.add_argument("--repo",type=Path)
    parser.add_argument("--current",type=Path)
    parser.add_argument("--rounds",default=16,type=int)
    args=parser.parse_args()
    if args.action=="prepare": prepare(args.repo,args.current)
    elif args.action=="build": build()
    else: execute(args.rounds)
