"""Genuine normal Session -> VM stance -> Session -> full GAME component.

Actual opaque identities are minted only by public APIs. Source/entity/map
certificate services are fixtures. Both configurations retain semantic receipt/counter observations and are not performance baselines; actual stance Current/buffer/time authority
bodies come from gsc_fixture.c and gsc_session.c, never from old public mocks.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile

import run_actor_float_query_test as base
from native_game_stance_session_assets import prepare_stance_session_assets
from run_native_game_runtime import measure, windows_api, require_x86, git_output, git_bytes

ROOT=base.ROOT
GSC=ROOT/"src/game/cod1_gsc"


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def build_command(directory,timing=False,asan=False):
    directory=Path(directory).resolve();command=base.build_command(directory,timing)
    game=ROOT/"src/game/gsc_host/g_cod1_r243_stance.inc";body=game.read_text(encoding="utf-8");fragment=base.includes(body,game)
    restored=fragment
    for relative in re.findall(r'^#include "([^"]+)"',body,re.MULTILINE):
        restored=restored.replace('#include "'+str((game.parent/relative).resolve()).replace("\\","/")+'"','#include "'+relative+'"')
    if restored!=body: raise ValueError("Whole GAME stance body reverse proof failed")
    (directory/"stance_session_game.inc").write_text(fragment,encoding="utf-8")
    header=(GSC/"gsc_session.h").read_text();signature=header.split("GscSession *gsc_session_create_with_dynamic_randomfloat(",1)[1].split(");",1)[0].split(",")
    if len(signature)!=33: raise ValueError("Mode40 public constructor signature changed")
    create="static GscSession*FixtureCreate(const GscSessionHost*host,const GscEntityHost*entities,const GscEntityAccessHost*access,const GscEntityControlHost*controls,char*error,size_t cap){return gsc_session_create_with_dynamic_randomfloat("+",".join(["host","entities","access","controls"]+["NULL"]*27+["error","cap"])+");}\n"
    (directory/"stance_session_create.inc").write_text(create,encoding="utf-8")
    source=ROOT/"tools/tests/actor_stance_session_test.c";sources=[source,GSC/"gsc_fixture.c",GSC/"gsc_session.c",GSC/"gsc_native_imports.c"]
    index=command.index(str(ROOT/"tools/tests/actor_float_query_test.c"));command[index:index+1]=[str(p) for p in sources]
    dependencies=directory/"includes";dependencies.mkdir()
    command[command.index("/sourceDependencies")+1]=str(dependencies)+"\\"
    command[command.index("/Fe:"+str(directory/"actor-float-query.exe"))]="/Fe:"+str(directory/"actor-stance-session.exe")
    command.insert(1,"/Fo:"+str(directory)+"\\")
    if asan:
        command=["/Od" if x=="/O2" else x for x in command];command[1:1]=["/fsanitize=address","/Zi"]
    inputs=[*sources,game,GSC/"stance-vm.inc",GSC/"stance-session.inc",GSC/"stance-data.h",Path(__file__)]
    identity={"timing":bool(timing),"asan":bool(asan),"configuration":"quiet" if timing else "counted","command":command,
              "observation_scope":"semantic counters enabled in counted and quiet; no timing baseline", "source_head":git_output("rev-parse","HEAD"),"source_tree":git_output("rev-parse","HEAD:src"),
              "tracked_diff_sha256":hashlib.sha256(git_bytes("diff","--binary","HEAD","--","src","tools/tests")).hexdigest(),
              "compiler":{"path":command[0],"sha256":sha(Path(command[0]))},"sources":[{"path":str(p.relative_to(ROOT)),"sha256":sha(p)} for p in inputs],
              "fragments":[{"path":p.name,"sha256":sha(p)} for p in sorted(directory.glob("*.inc"))]}
    build_id=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
    (directory/"stance_session_build.inc").write_text(f'#define STANCE_SESSION_BUILD_ID "{build_id}"\n#define STANCE_SESSION_CONFIGURATION "{identity["configuration"]}"\n')
    (directory/"actor-stance-session-source-manifest.json").write_text(json.dumps({**identity,"build_id":build_id,"scope":__doc__,
        "game_body_proof":{"source_sha256":hashlib.sha256(body.encode()).hexdigest(),"stripped_sha256":hashlib.sha256(restored.encode()).hexdigest(),"exact_match":True}},indent=2)+"\n")
    return command


def validate_output(text):
    lines=text.splitlines();items=[json.loads(line[len("STANCE_SESSION_CASE "):]) for line in lines if line.startswith("STANCE_SESSION_CASE ")]
    results=[json.loads(line[len("STANCE_SESSION_RESULT "):]) for line in lines if line.startswith("STANCE_SESSION_RESULT ")]
    if len(items)!=22 or len(results)!=1 or lines.count("PASS actor stance Session")!=1: raise ValueError("Missing genuine Session result")
    fields={"case","ok","stack","scenario","stage","fault","session_ok","session_id","public_program","query_now","queries","markers","marker","final_mask","game_accepted","game_allowed","game_mask","fault_fired","nested_refusals","validations","certificates","program","runtime","catalog","task","call"}
    names=("wait_read","resource_active","resource_after_commit","session_reentry","slot_reuse","resource_between","backward_time","actor_retired")
    seen={key:set() for key in ("public_program","program","runtime","catalog","call")}
    for i,c in enumerate(items):
        if set(c)!=fields or type(c["ok"]) is not bool or not c["ok"] or type(c["stack"]) is not bool or type(c["session_ok"]) is not bool: raise ValueError("Wrong Session case schema")
        if any(type(c[k]) is not int for k in fields-{"ok","stack","session_ok","scenario","stage"}): raise ValueError("Wrong Session case types")
        if any(c[k]<0 for k in ("queries","markers","final_mask","game_mask","fault_fired","nested_refusals","validations","certificates","program","runtime","catalog","task","call")): raise ValueError("Invalid counters/identities")
        index=i%3 if i<6 else (i-6)%8;fault=0 if i<6 else index;stack=i>=3 if i<6 else i>=14
        scenario=("read_true","read_false","setter")[index] if i<6 else names[index]
        if (c["case"],c["stack"],c["fault"],c["scenario"])!=(i,stack,fault,scenario): raise ValueError("Wrong case selection")
        if not fault:
            marker=(1,2,5)[index] if i<6 else 1;queries=2 if scenario=="setter" else 1;mask=(1,2,5)[index] if i<6 else 1
            if (c["stage"],c["session_ok"],c["queries"],c["markers"],c["marker"],c["final_mask"],c["game_accepted"],c["game_allowed"],c["game_mask"],c["fault_fired"],c["nested_refusals"])!=("snapshot",True,queries,1,marker,mask,1,0 if scenario=="read_false" else 1,mask,0,0): raise ValueError("Wrong positive Session result")
        else:
            if c["stage"]!=("start" if fault<=3 else "advance") or c["session_ok"] or c["markers"] or c["marker"]!=-1 or c["fault_fired"]!=1 or c["nested_refusals"]!=(1 if fault==3 else 0): raise ValueError("Missing actual refusal/reentry")
            if (c["queries"],c["game_accepted"],c["game_allowed"],c["final_mask"],c["game_mask"])!=((1,1,1,5,5) if fault==2 else (1,0,2,1,1) if fault<=3 else (0,-1,2,1,1)): raise ValueError("Wrong stage-based GAME commit oracle")
        if c["session_id"]<=0 or c["public_program"]<=0:raise ValueError("Missing public Session/program mint")
        if c["queries"] and (c["program"]!=c["public_program"] or c["query_now"]!=(50 if scenario=="wait_read" else 0) or any(c[k]<=0 for k in ("program","runtime","catalog","call"))): raise ValueError("Missing minted executing identities/time")
        if not c["queries"] and c["query_now"]!=-1:raise ValueError("Unexpected query timestamp")
        for key in seen:
            if key == "public_program" or c["queries"]:
                if c[key] in seen[key]:raise ValueError("Reused minted identity across fresh Sessions")
                seen[key].add(c[key])
        if not c["certificates"]: raise ValueError("No resource-certificate boundary")
    result=results[0];keys={"schema","configuration","build_id","cases","normal_session","stack_vm","legacy_vm","game_provider"}
    if set(result)!=keys or type(result["schema"]) is not int or result["schema"]!=1 or type(result["cases"]) is not int or result["cases"]!=22 or any(result[k] is not True for k in ("normal_session","stack_vm","legacy_vm","game_provider")): raise ValueError("Wrong Session proof receipt")
    if result["configuration"] not in ("counted","quiet") or type(result["build_id"]) is not str or not re.fullmatch("[0-9a-f]{64}",result["build_id"]): raise ValueError("Wrong Session build identity")
    if sum(line.startswith("R243 STANCE_SESSION_BOUND ") for line in lines)!=22: raise ValueError("Missing actual production Session bind markers")
    return {"result":result,"cases":items}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--main",type=Path);p.add_argument("--build-dir",type=Path);p.add_argument("--build-only",action="store_true");p.add_argument("--timing",action="store_true");p.add_argument("--asan",action="store_true");a=p.parse_args()
    if os.name!="nt" or os.environ.get("VSCMD_ARG_TGT_ARCH","").lower()!="x86" or not shutil.which("cl"): p.error("use MSVC x86 developer environment")
    if a.build_only and not a.build_dir: p.error("--build-only requires --build-dir")
    if not a.build_only and not a.main: p.error("functional execution requires --main")
    with tempfile.TemporaryDirectory(prefix="stance-session-build-") as temp:
        d=(a.build_dir or Path(temp)).resolve()
        if d.exists() and (not d.is_dir() or any(d.iterdir())): p.error("build directory must be new or empty")
        if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/"src") or d.is_relative_to(ROOT/".git"):p.error("build directory inside protected sources/Git")
        if a.main:
            a.main=a.main.resolve();installation=a.main.parent if a.main.name.lower()=="main" else a.main
            if d==installation or d.is_relative_to(installation):p.error("build output inside original installation")
        d.mkdir(parents=True,exist_ok=True);report={"status":"running","steps":[],"resource_inputs":[]}
        try:
            api=windows_api();step=measure(build_command(d,a.timing,a.asan),d,"compile",api);report["steps"].append(step)
            if step["exit_code"]:raise RuntimeError("Stance Session compilation failed")
            exe=d/"actor-stance-session.exe";require_x86(exe);report["binary_sha256"]=sha(exe)
            deps=list((d/"includes").glob("*.json"))
            if len(deps)!=4:raise RuntimeError("Missing compiler dependency manifests")
            report["dependencies"]=[{"path":str(path),"sha256":sha(path),"data":json.loads(path.read_text(encoding="utf-8-sig"))} for path in deps]
            source_paths={Path(entry["data"]["Data"]["Source"]).resolve() for entry in report["dependencies"]}
            if source_paths!={ROOT/"tools/tests/actor_stance_session_test.c",GSC/"gsc_fixture.c",GSC/"gsc_session.c",GSC/"gsc_native_imports.c"}:raise RuntimeError("Wrong actual compiler sources")
            includes={Path(path).resolve() for entry in report["dependencies"] for path in entry["data"]["Data"]["Includes"]}
            if not {GSC/"stance-vm.inc",GSC/"stance-session.inc",GSC/"stance-data.h",ROOT/"src/game/g_local.h",ROOT/"src/game/g_cod1_actor.h"}.issubset(includes):raise RuntimeError("Missing actual VM/Session/GAME stance headers")
            if ROOT/"tools/tests/actor_float_query_test.c" in includes or ROOT/"tools/tests/actor_stance_query_test.c" in includes:raise RuntimeError("Public mock fixture linked into caller proof")
            if not a.build_only:
                with prepare_stance_session_assets(a.main,d,report) as cwd:
                    step=measure([str(exe)],d,"functional",api,cwd=cwd);report["steps"].append(step)
                    if step["exit_code"] or Path(step["stderr"]).read_bytes():raise RuntimeError("Stance Session functional bootstrap failed; retained stage/error logs")
                    report["functional"]=validate_output(Path(step["stdout"]).read_text())
                    manifest=json.loads((d/"actor-stance-session-source-manifest.json").read_text())
                    if report["functional"]["result"]["build_id"]!=manifest["build_id"] or report["functional"]["result"]["configuration"]!=manifest["configuration"]:raise RuntimeError("Wrong actual compiled build identity")
            report["status"]="passed"
        except BaseException as e:report.update(status="failed",error=f"{type(e).__name__}: {e}");raise
        finally:(d/"report.json").write_text(json.dumps(report,indent=2)+"\n")
        print(f"PASS {d/'report.json'}")


if __name__=="__main__":main()
