"""One finite sampled actual-stance native pipeline experiment.

Generated VM/GAME/benchmark inputs are reversed exactly to raw source text.
Only whole inner64-call public advances are cost samples. Arg materialization
means stack_value_read loop183-184; alloca/result zero stay in dispatch. QPC is
instrumented wall, with explicit measured bookkeeping and adjacent edge cost.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile

import run_actor_stance_session_bench_test as bench
import run_actor_stance_session_test as semantic
from run_actor_eye_query_test import function
from run_actor_float_query_test import includes
from native_game_stance_session_assets import prepare_stance_session_assets
from run_native_game_runtime import measure,windows_api,require_x86,git_output,git_bytes
ROOT,GSC=bench.ROOT,bench.GSC
CATEGORIES=("dispatch","stack_arg_expand","invoke_self","game_self","current","outside_native","bookkeeping")


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def build_command(directory,profiling=False,asan=False):
    d=Path(directory).resolve();command=bench.build_command(d,True,asan);proofs=[]
    def generate(source,name,modify):
        raw=source.read_text(encoding="utf-8");patches=[];value=raw
        def patch(before,after):
            nonlocal value
            if value.count(before)!=1:raise ValueError("Changed unique profile anchor in "+str(source)+": "+before[:100])
            value=value.replace(before,after);patches.append((before,after))
        modify(raw,patch)
        restored=value
        for before,after in reversed(patches):
            if restored.count(after)!=1:raise ValueError("Ambiguous profile reverse anchor")
            restored=restored.replace(after,before)
        if restored!=raw:raise ValueError("Generated instrumentation does not restore source")
        relocated=includes(value,source)
        for relative in re.findall(r'^#include "([^"]+)"',value,re.MULTILINE):
            original=(source.parent/relative).resolve()
            if not original.exists() and (d/relative).is_file():
                relocated=relocated.replace('"'+str(original).replace("\\","/")+'"','"'+str((d/relative).resolve()).replace("\\","/")+'"')
        (d/name).write_text(relocated,encoding="utf-8")
        digest=lambda text:hashlib.sha256(text.encode()).hexdigest()
        proofs.append({"source":str(source.relative_to(ROOT)),"generated":name,"source_file_sha256":sha(source),"source_body_sha256":digest(raw),"stripped_body_sha256":digest(restored),"exact_match":True,
                       "patches":[{"before":b,"after":a,"count":1} for b,a in patches],"normalization":"UTF-8 universal-newline text; includes relocated after exact reverse proof"})
    def wrap(raw,patch,name,new,params,args,category,extra=""):
        body=function(raw,"static int "+name+"(");head=body[:body.index("{")]
        renamed=body.replace("static int "+name+"(","static int "+new+"(",1)
        wrapper=head+"{int npResult;NP_ENTER("+category+");npResult="+new+"("+args+");"+extra+"NP_LEAVE("+category+");return npResult;}\n"
        patch(body,renamed+wrapper)
    def stance(raw,patch):
        if "static int r243_stance_current_validated(" in raw:
            wrap(raw,patch,"r243_stance_current_validated","NPOriginalValidated",None,"c","NP_CURRENT")
            body=function(raw,"static int r243_stance_current(");head=body[:body.index("{")]
            call="return r243_stance_current_validated(c);"
            if body.count(call)!=1:raise ValueError("Raw Current validated-body call changed")
            original=body.replace("static int r243_stance_current(","static int NPOriginalCurrent(",1).replace(call,"return NPOriginalValidated(c);")
            wrapper=head+"{int npResult;NP_ENTER(NP_CURRENT);npResult=NPOriginalCurrent(opaque);NP_LEAVE(NP_CURRENT);return npResult;}\n"
            patch(body,original+wrapper)
        else:
            wrap(raw,patch,"r243_stance_current","NPOriginalCurrent",None,"opaque","NP_CURRENT")
        wrap(raw,patch,"cod1_stance_invoke","NPOriginalInvoke",None,"r,receiver,args,argc,line,out,write","NP_INVOKE")
    generate(GSC/"stance-vm.inc","native_stance_vm.inc",stance)
    def stack(raw,patch):
        body=function(raw,"static int stack_call(");updated=body
        anchor="    for (n = 0; n < actuals; ++n)\n        stack_value_read(s->strings, &s->values[first + actuals - 1 - n], &argv[n]);"
        if updated.count(anchor)!=1:raise ValueError("Stack argument materialization anchor changed")
        arg="    int npArgs=NP_ACTIVE()&&method&&!script&&binding==GSC_RECEIVER_TARGET_ENTITY_NATIVE&&(descriptor==R243_STANCE_METHOD||descriptor==COD1_ALLOWED_STANCES_METHOD);\n    if(npArgs)NP_ENTER(NP_ARGS);\n"+anchor+"\n    if(npArgs)NP_LEAVE(NP_ARGS);"
        updated=updated.replace(anchor,arg)
        head=body[:body.index("{")]
        updated=updated.replace("static int stack_call(","static int NPOriginalStackCall(",1)
        wrapper=head+"{int npSelected=0,npResult;if(NP_ACTIVE()){int npDescriptor=e?e->receiver_native_target:i->receiver_native_target;int npBinding=e?e->receiver_binding_kind:i->receiver_binding_kind;int npMethod=e?e->kind==E_METHOD_CALL:i->kind==I_METHOD;npSelected=npMethod&&npBinding==GSC_RECEIVER_TARGET_ENTITY_NATIVE&&(npDescriptor==R243_STANCE_METHOD||npDescriptor==COD1_ALLOWED_STANCES_METHOD);}if(npSelected)NP_ENTER(NP_DISPATCH);npResult=NPOriginalStackCall(r,task,f,frame,e,i);if(npSelected)NP_LEAVE(NP_DISPATCH);return npResult;}\n"
        patch(body,updated+wrapper)
    generate(GSC/"gsc_stack_exec.inc","native_stack_exec.inc",stack)
    def legacy(raw,patch):
        prefix="}else if(e->receiver_native_target==R243_STANCE_METHOD){";start=raw.index(prefix)+len(prefix);end=raw.index("}else if(actor_look_kind",start);span=raw[start:end]
        if span.count("return 0;")!=1:raise ValueError("Legacy expression return anchor changed")
        patch(span,"\nNP_ENTER(NP_DISPATCH);"+span.replace("return 0;","{NP_LEAVE(NP_DISPATCH);return 0;}")+"NP_LEAVE(NP_DISPATCH);")
        start=raw.index("                if(!(descriptor==ENTITY_METHOD_SCRIPTED_START?");end=raw.index("return 0;",start)+len("return 0;");span=raw[start:end]
        after="                int npDispatch=NP_ACTIVE()&&(descriptor==R243_STANCE_METHOD||descriptor==COD1_ALLOWED_STANCES_METHOD);if(npDispatch)NP_ENTER(NP_DISPATCH);\n"+span.replace("return 0;","{if(npDispatch)NP_LEAVE(NP_DISPATCH);return 0;}")+"\n                if(npDispatch)NP_LEAVE(NP_DISPATCH);"
        patch(span,after)
    generate(GSC/"gsc_vm_results.inc","native_vm_results.inc",legacy)
    game=ROOT/"src/game/gsc_host/g_cod1_r243_stance.inc"
    def game_body(raw,patch):
        body=function(raw,"static int r243_stance_game_query(");head=body[:body.index("{")]
        renamed=body.replace("static int r243_stance_game_query(","static int NPOriginalGameQuery(",1)
        wrapper=head+"{int npResult;NP_ENTER(NP_GAME);npResult=NPOriginalGameQuery(u,input,out,error,cap,current,context);NP_GAME_LEAVE(input,npResult);return npResult;}\n"
        patch(body,renamed+wrapper)
    generate(game,"stance_session_game.inc",game_body)
    src=ROOT/"tools/tests/actor_stance_session_bench_test.c"
    def bench_body(raw,patch):
        patch("int main(int argc,char**argv)","static int NPOriginalBenchMain(int argc,char**argv)")
        patch('BSTEP("advance",gsc_session_advance(s,id,level.time,error,sizeof(error)))','BSTEP("advance",NPAdvance(s,id,level.time,error,sizeof(error)))')
    generate(src,"stance_native_bench.inc",bench_body)
    fixture=GSC/"gsc_fixture.c"
    raw=fixture.read_text(encoding="utf-8");vm=includes(raw,fixture);replacements={GSC/"stance-vm.inc":d/"native_stance_vm.inc",GSC/"gsc_stack_exec.inc":d/"native_stack_exec.inc",GSC/"gsc_vm_results.inc":d/"native_vm_results.inc"}
    for source,target in replacements.items():
        before=str(source.resolve()).replace("\\","/");after=str(target).replace("\\","/")
        if vm.count('"'+before+'"')!=1:raise ValueError("Actual VM include route changed: "+str(source))
        vm=vm.replace('"'+before+'"','"'+after+'"')
    api=ROOT/"tools/tests/actor_stance_native_profile.h";generated=d/"gsc_fixture.native.c"
    restored_vm=vm
    for source,target in replacements.items():
        restored_vm=restored_vm.replace('"'+str(target).replace("\\","/")+'"','"'+str(source.resolve()).replace("\\","/")+'"')
    for relative in re.findall(r'^#include "([^"]+)"',raw,re.MULTILINE):
        restored_vm=restored_vm.replace('#include "'+str((fixture.parent/relative).resolve()).replace("\\","/")+'"','#include "'+relative+'"')
    if restored_vm!=raw:raise ValueError("Generated primary VM source reverse proof failed")
    generated.write_text('#include "'+str(api).replace("\\","/")+'"\n'+vm,encoding="utf-8")
    # Primary VM copy only relocates includes; every replaced include has its
    # own whole-source reverse proof above. No opaque object/limit changes.
    proofs.append({"source":str(fixture.relative_to(ROOT)),"generated":generated.name,"source_file_sha256":sha(fixture),"source_body_sha256":hashlib.sha256(raw.encode()).hexdigest(),"stripped_body_sha256":hashlib.sha256(restored_vm.encode()).hexdigest(),"exact_match":True,"normalization":"include-path relocation plus test API prepend; included bodies independently reversed"})
    source=ROOT/"tools/tests/actor_stance_native_profile_test.c"
    command[command.index(str(src))]=str(source);command[command.index(str(fixture))]=str(generated)
    command[command.index("/Fe:"+str(d/"actor-stance-session-bench.exe"))]="/Fe:"+str(d/"actor-stance-native-profile.exe")
    if profiling:command.insert(1,"/DSTANCE_NATIVE_PROFILING=1")
    inputs=[source,api,Path(__file__),Path(bench.__file__),src,ROOT/"tools/tests/actor_stance_session_test.c",game,fixture,GSC/"gsc_session.c",GSC/"gsc_native_imports.c",*replacements]
    identity={"profiling":bool(profiling),"asan":bool(asan),"configuration":"profiled" if profiling else "cpu-quiet","workload_configuration":"cpu-quiet","command":command,
              "source_head":git_output("rev-parse","HEAD"),"source_tree":git_output("rev-parse","HEAD:src"),"tracked_diff_sha256":hashlib.sha256(git_bytes("diff","--binary","HEAD","--","src","tools/tests")).hexdigest(),
              "compiler":{"path":command[0],"sha256":sha(Path(command[0]))},"sources":[{"path":str(p.relative_to(ROOT)),"sha256":sha(p)} for p in inputs],
              "generated":[{"path":p.name,"sha256":sha(p)} for p in sorted(d.glob("*.inc")) if p.name!="stance_session_bench_build.inc"]+[{"path":generated.name,"sha256":sha(generated)}],"body_proofs":proofs,
              "all_body_matches":all(p["exact_match"] for p in proofs),"qpc_reads_formula":"4*sum(entry_counts excluding bookkeeping)","arg_boundary":"only stack_value_read loop183-184; alloca/receiver/resultzero remain dispatch",
              "current_boundary":("logical Current: raw r243_stance_current includes entry admission; Exact uses r243_stance_current_validated body excluding Exact prechecks; raw NPOriginalCurrent locally bypasses the helper timer via NPOriginalValidated; one entry per logical path, different source boundary from E0022" if "static int r243_stance_current_validated(" in (GSC/"stance-vm.inc").read_text(encoding="utf-8") else "raw r243_stance_current wrapper including entry admission and complete body")}
    build_id=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
    (d/"stance_native_profile_build.inc").write_text(f'#define STANCE_NATIVE_BUILD_ID "{build_id}"\n#define STANCE_NATIVE_CONFIGURATION "{identity["configuration"]}"\n')
    (d/"stance_session_bench_build.inc").write_text(f'#define STANCE_BENCH_BUILD_ID "{build_id}"\n#define STANCE_BENCH_CONFIGURATION "cpu-quiet"\n')
    embedded=[{"path":name,"sha256":sha(d/name)} for name in ("stance_native_profile_build.inc","stance_session_bench_build.inc")]
    (d/"actor-stance-native-profile-source-manifest.json").write_text(json.dumps({**identity,"build_id":build_id,"embedded_headers":embedded,
        "build_id_algorithm":"SHA256 of canonical identity before self-ID embedding; two embedding headers excluded and hashed separately after writing", "scope":__doc__},indent=2)+"\n")
    return command


def validate_benchmark_output(text,n,mode,actors,vm,profiling,period,offset,build_id):
    if type(profiling) is not bool or type(period) is not int or not 1<=period<=1000000 or type(offset) is not int or not 0<=offset<period:raise ValueError("Invalid sampling protocol")
    workload=bench.validate_benchmark_output(text,n,mode,actors,vm,True,build_id)
    r=bench.one(text,"STANCE_NATIVE_PROFILE ")
    keys={"schema","configuration","enabled","build_id","period","offset","iterations","mode","actors","vm","frequency","samples","batch_ordinals","per_owner_counts","category_ticks","entry_counts","total_ticks","qpc_reads","balanced","monotonic","final_depth","max_depth","clock_failures"}
    if set(r)!=keys or type(r["enabled"]) is not bool or r["enabled"]!=profiling or r["configuration"]!=("profiled" if profiling else "cpu-quiet") or r["build_id"]!=build_id or r["mode"]!=mode or r["vm"]!=vm:raise ValueError("Wrong actual profile identity")
    for key in keys-{"configuration","enabled","build_id","mode","vm","batch_ordinals","per_owner_counts","category_ticks","entry_counts","balanced","monotonic"}:
        if type(r[key]) is not int or r[key]<0:raise ValueError("Wrong profile integer type")
    if r["balanced"] is not True or r["monotonic"] is not True or r["final_depth"] or r["clock_failures"]:raise ValueError("Unbalanced/nonmonotonic actual profile")
    if (r["schema"],r["period"],r["offset"],r["iterations"],r["actors"])!=(1,period,offset,n,actors):raise ValueError("Wrong sample protocol")
    batches=[b for b in range(1,n//64-1) if b%period==offset] if profiling else []
    if type(r["batch_ordinals"]) is not list or any(type(v) is not int for v in r["batch_ordinals"]) or r["batch_ordinals"]!=batches or r["samples"]!=len(batches):raise ValueError("Wrong independent steady batch selection")
    if type(r["per_owner_counts"]) is not list or any(type(v) is not int for v in r["per_owner_counts"]) or r["per_owner_counts"]!=[64*len(batches)//actors]*actors:raise ValueError("Wrong sampled owner coverage")
    for key in ("category_ticks","entry_counts"):
        if type(r[key]) is not dict or set(r[key])!=set(CATEGORIES) or any(type(v) is not int or v<0 for v in r[key].values()):raise ValueError("Wrong profile category schema")
    entries=r["entry_counts"];samples=len(batches);expected={"dispatch":64*samples,"stack_arg_expand":64*samples if vm=="stack" else 0,"invoke_self":64*samples,"game_self":64*samples,"current":(1344 if mode=="read" else 1152)*samples,"outside_native":samples}
    if any(entries[key]!=value for key,value in expected.items()):raise ValueError("Wrong actual native category entries")
    count=sum(value for key,value in entries.items() if key!="bookkeeping")
    if r["qpc_reads"]!=4*count or entries["bookkeeping"]*2!=r["qpc_reads"] or sum(r["category_ticks"].values())!=r["total_ticks"]:raise ValueError("Wrong physical read/exclusive partition")
    if samples:
        if not r["frequency"] or not r["total_ticks"] or r["max_depth"]!=5:raise ValueError("Missing real timed sample")
    elif r["max_depth"] or r["qpc_reads"] or r["total_ticks"] or any(r["category_ticks"].values()):raise ValueError("Disabled/nonsampled observation writes")
    if not profiling and r["frequency"]:raise ValueError("Quiet queried timer frequency")
    return {"workload":workload,"profile":r}


def validate_output(text):
    lines=text.splitlines();starts=[i for i,line in enumerate(lines) if line.startswith("R243 STANCE_SESSION_BOUND ")]
    if len(starts)!=30 or lines.count("PASS actor stance native profile cells=8 semantic=22")!=1:raise ValueError("Missing composite functional proof")
    rows=[]
    for i in range(8):
        chunk="\n".join(lines[starts[i]:starts[i+1]])
        r=bench.one(chunk,"STANCE_NATIVE_PROFILE ");mode="setter" if i%4>=2 else "read";actors=32 if i%2 else 1;vm="stack" if i>=4 else "legacy"
        rows.append(validate_benchmark_output(chunk,256,mode,actors,vm,r["enabled"],127,1,r["build_id"]))
    semantic.validate_output("\n".join(lines[starts[8]:]))
    test=bench.one(text,"STANCE_NATIVE_SELFTEST ");keys={"schema","kind","enabled","samples","current_entries","game_entries","invoke_entries","total_ticks","qpc_reads","nonbook_entries","balanced","final_depth"}
    if set(test)!=keys or test["schema"]!=1 or type(test["schema"]) is not int or test["kind"]!="functional_whole22" or test["enabled"]!=rows[0]["profile"]["enabled"] or type(test["enabled"]) is not bool or test["balanced"] is not True:raise ValueError("Wrong refusal timer selftest")
    if any(type(test[k]) is not int or test[k]<0 for k in keys-{"kind","enabled","balanced"}) or test["final_depth"] or test["qpc_reads"]!=4*test["nonbook_entries"]:raise ValueError("Unbalanced refusal profile")
    if test["enabled"]:
        if test["samples"]!=1 or (test["current_entries"],test["game_entries"],test["invoke_entries"],test["qpc_reads"],test["nonbook_entries"])!=(278,16,18,1364,341) or not test["total_ticks"]:raise ValueError("Refusals did not execute all real timers")
    elif any(test[k] for k in keys-{"schema","kind","enabled","balanced"}):raise ValueError("Quiet selftest wrote profile state")
    clock=bench.one(text,"STANCE_NATIVE_CLOCK_TEST ")
    if set(clock)!={"schema","enabled","cases","actual_qpc_reads","passed"} or type(clock["schema"]) is not int or clock["schema"]!=1 or type(clock["enabled"]) is not bool or clock["enabled"]!=test["enabled"] or type(clock["cases"]) is not int or clock["cases"]!=(4 if test["enabled"] else 0) or type(clock["actual_qpc_reads"]) is not int or clock["actual_qpc_reads"] or clock["passed"] is not True:raise ValueError("Wrong clock classification selftest")
    return {"cells":rows,"selftest":test,"clock_test":clock}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--main",type=Path);p.add_argument("--build-dir",type=Path);p.add_argument("--build-only",action="store_true");p.add_argument("--profiling",action="store_true");p.add_argument("--asan",action="store_true");a=p.parse_args()
    if os.name!="nt" or os.environ.get("VSCMD_ARG_TGT_ARCH","").lower()!="x86" or not shutil.which("cl"):p.error("use MSVC x86 developer environment")
    if a.build_only and not a.build_dir:p.error("--build-only requires --build-dir")
    if not a.build_only and not a.main:p.error("functional execution requires --main")
    with tempfile.TemporaryDirectory(prefix="stance-native-profile-") as temp:
        d=(a.build_dir or Path(temp)).resolve()
        if d.exists() and (not d.is_dir() or any(d.iterdir())):p.error("build directory must be new or empty")
        if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/"src") or d.is_relative_to(ROOT/".git"):p.error("build output inside source/Git roots")
        if a.main:
            a.main=a.main.resolve();install=a.main.parent if a.main.name.lower()=="main" else a.main
            if d==install or d.is_relative_to(install):p.error("build output inside original installation")
        d.mkdir(parents=True,exist_ok=True);report={"status":"running","steps":[],"resource_inputs":[]}
        try:
            api=windows_api();step=measure(build_command(d,a.profiling,a.asan),d,"compile",api);report["steps"].append(step)
            if step["exit_code"]:raise RuntimeError("Native profile compile failed")
            exe=d/"actor-stance-native-profile.exe";require_x86(exe);report["binary_sha256"]=sha(exe)
            deps=list((d/"includes").glob("*.json"))
            if len(deps)!=4:raise RuntimeError("Missing actual compiler dependencies")
            report["dependencies"]=[{"path":str(path),"sha256":sha(path),"data":json.loads(path.read_text(encoding="utf-8-sig"))} for path in deps]
            expected={ROOT/"tools/tests/actor_stance_native_profile_test.c",d/"gsc_fixture.native.c",GSC/"gsc_session.c",GSC/"gsc_native_imports.c"}
            if {Path(row["data"]["Data"]["Source"]).resolve() for row in report["dependencies"]}!=expected:raise RuntimeError("Generated primary source misidentified")
            if not a.build_only:
                with prepare_stance_session_assets(a.main,d,report) as cwd:
                    step=measure([str(exe)],d,"functional",api,cwd=cwd);report["steps"].append(step)
                    if step["exit_code"] or Path(step["stderr"]).read_bytes():raise RuntimeError("Native profile functional check failed")
                    report["functional"]=validate_output(Path(step["stdout"]).read_text())
                    manifest=json.loads((d/"actor-stance-native-profile-source-manifest.json").read_text())
                    if any(row["profile"]["build_id"]!=manifest["build_id"] or row["profile"]["configuration"]!=manifest["configuration"] for row in report["functional"]["cells"]):raise RuntimeError("Compiled profile identity mismatch")
            report["status"]="passed"
        except BaseException as e:report.update(status="failed",error=f"{type(e).__name__}: {e}");raise
        finally:(d/"report.json").write_text(json.dumps(report,indent=2)+"\n")
        print(f"PASS {d/'report.json'}")


if __name__=="__main__":main()
