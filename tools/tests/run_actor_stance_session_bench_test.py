"""Bounded real Session/VM stance workload, counted or CPU-quiet leaf bindings.

64 native calls/batch, waits only between batches. Source-owned entity refs and
one final script checksum/turn marker prove completion. CPU-quiet uses the real
GAME provider and pure map/entity leaves directly; no per-call observations.
Reported accepted/allowed totals in CPU-quiet are script-completion oracles,
not hot callback counters. Whole-child measurements include setup and cleanup.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import tempfile

import run_actor_stance_session_test as base
from native_game_stance_session_assets import prepare_stance_session_assets
from run_native_game_runtime import measure,windows_api,require_x86,git_output,git_bytes
ROOT,GSC=base.ROOT,base.GSC


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def build_command(directory,timing=False,asan=False):
    directory=Path(directory).resolve();command=base.build_command(directory,False,asan)
    old=ROOT/"tools/tests/actor_stance_session_test.c";source=ROOT/"tools/tests/actor_stance_session_bench_test.c"
    command[command.index(str(old))]=str(source)
    command[command.index("/Fe:"+str(directory/"actor-stance-session.exe"))]="/Fe:"+str(directory/"actor-stance-session-bench.exe")
    if timing:command.insert(1,"/DSTANCE_SESSION_CPU_QUIET=1")
    predicate="return receipt==77&&mapLive&&cod1EntityEpoch==77&&cod1EntityReady;"
    if old.read_text().count(predicate)!=1 or source.read_text().count(predicate)!=1:raise ValueError("Pure map policy no longer matches accepted semantic fixture")
    parent=json.loads((directory/"actor-stance-session-source-manifest.json").read_text())
    inputs=[source,old,Path(base.__file__),Path(__file__),ROOT/"src/game/gsc_host/g_cod1_r243_stance.inc",GSC/"gsc_fixture.c",GSC/"gsc_session.c",GSC/"gsc_native_imports.c",GSC/"stance-vm.inc",GSC/"stance-session.inc"]
    identity={"timing":bool(timing),"asan":bool(asan),"configuration":"cpu-quiet" if timing else "counted","command":command,
              "source_head":git_output("rev-parse","HEAD"),"source_tree":git_output("rev-parse","HEAD:src"),
              "tracked_diff_sha256":hashlib.sha256(git_bytes("diff","--binary","HEAD","--","src","tools/tests")).hexdigest(),
              "compiler":{"path":command[0],"sha256":sha(Path(command[0]))},"sources":[{"path":str(p.relative_to(ROOT)),"sha256":sha(p)} for p in inputs],
              "fragments":[{"path":p.name,"sha256":sha(p)} for p in sorted(directory.glob("*.inc"))],
              "base_generator_manifest_sha256":sha(directory/"actor-stance-session-source-manifest.json"),
              "game_body_proof":parent["game_body_proof"],"leaf_policy_proof":{"map_return_exact_match":True,"map_predicate":predicate,
              "quiet_provider":"copy of actual R243GameStanceHost, unchanged validate/query/user/allowWrite",
              "quiet_entity_validate":"accepted pure EntityValid calling G_Cod1EntitySameAllocation",
              "counted":"wrappers delegate identical provider/map/entity predicates, no extra Current calls"},
              "observation_scope":"CPU-quiet has no hot wrapper/counter/trace writes; one final marker; accepted totals derived from script completion"}
    build_id=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
    (directory/"stance_session_bench_build.inc").write_text(f'#define STANCE_BENCH_BUILD_ID "{build_id}"\n#define STANCE_BENCH_CONFIGURATION "{identity["configuration"]}"\n')
    (directory/"actor-stance-session-bench-source-manifest.json").write_text(json.dumps({**identity,"build_id":build_id,"scope":__doc__},indent=2)+"\n")
    return command


def one(text,prefix):
    rows=[json.loads(line[len(prefix):]) for line in text.splitlines() if line.startswith(prefix)]
    if len(rows)!=1 or type(rows[0]) is not dict:raise ValueError("Missing/duplicate receipt "+prefix)
    return rows[0]


def validate_benchmark_output(text,n,mode,actors,vm,timing,build_id):
    if type(n) is not int or not 128<=n<=1000000 or n%128 or mode not in ("read","setter") or type(actors) is not int or actors not in (1,32) or vm not in ("legacy","stack") or type(timing) is not bool or type(build_id) is not str or not re.fullmatch("[0-9a-f]{64}",build_id):raise ValueError("Invalid benchmark protocol")
    r=one(text,"STANCE_SESSION_BENCHMARK ");c=one(text,"STANCE_SESSION_BENCH_COUNTERS ")
    keys={"schema","configuration","build_id","iterations","mode","actors","vm","accepted","allowed","checksum","owner_turns","advances","logical_ms","marker_calls","final_masks"}
    if set(r)!=keys or r["configuration"]!=("cpu-quiet" if timing else "counted") or r["build_id"]!=build_id or r["mode"]!=mode or r["vm"]!=vm:raise ValueError("Wrong benchmark identity")
    if any(type(r[k]) is not int or r[k]<0 for k in keys-{"configuration","build_id","mode","vm","final_masks"}):raise ValueError("Wrong benchmark types")
    if type(r["final_masks"]) is not list or any(type(v) is not int for v in r["final_masks"]):raise ValueError("Wrong final mask types")
    checksum=((n//(2*actors))*(actors*(actors+1)//2)*(8 if mode=="setter" else 1))%65521
    expected=(1,n,actors,n,n if mode=="setter" else n//2,checksum,n//actors,n//64-1,50*(n//64-1),1,[3 if mode=="setter" else 1]*actors)
    if tuple(r[k] for k in ("schema","iterations","actors","accepted","allowed","checksum","owner_turns","advances","logical_ms","marker_calls","final_masks"))!=expected:raise ValueError("Script completion/state oracle mismatch")
    ck={"queries","accepted","allowed","certificate_calls","provider_validate_calls","entity_validate_calls","lookups","per_owner_counts"}
    if set(c)!=ck or any(type(c[k]) is not int or c[k]<0 for k in ck-{"per_owner_counts"}) or type(c["per_owner_counts"]) is not list or len(c["per_owner_counts"])!=actors or any(type(v) is not int or v<0 for v in c["per_owner_counts"]):raise ValueError("Wrong callback counter schema")
    if timing:
        if any(c[k] for k in ck-{"per_owner_counts"}) or any(c["per_owner_counts"]):raise ValueError("CPU-quiet observed hot callbacks")
    elif (c["queries"],c["accepted"],c["allowed"],c["lookups"],c["per_owner_counts"])!=(n,n,n if mode=="setter" else n//2,actors,[n//actors]*actors) or not all(c[k] for k in ("certificate_calls","provider_validate_calls","entity_validate_calls")):raise ValueError("Wrong actual counted call/owner coverage")
    if sum(line.startswith("R243 STANCE_SESSION_BOUND ") for line in text.splitlines())!=1:raise ValueError("Missing genuine Session binding")
    return {"result":r,"counters":c}


def validate_output(text):
    lines=text.splitlines();receipts=[json.loads(line[len("STANCE_SESSION_BENCHMARK "):]) for line in lines if line.startswith("STANCE_SESSION_BENCHMARK ")]
    if len(receipts)!=8 or lines.count("PASS actor stance Session benchmark cells=8")!=1:raise ValueError("Missing eight-cell functional proof")
    starts=[i for i,line in enumerate(lines) if line.startswith("R243 STANCE_SESSION_BOUND ")]
    if len(starts)!=8:raise ValueError("Wrong actual Session binding count")
    checked=[]
    for i,r in enumerate(receipts):
        vm="stack" if i>=4 else "legacy";mode="setter" if i%4>=2 else "read";actors=32 if i%2 else 1
        chunk="\n".join(lines[starts[i]:starts[i+1] if i<7 else len(lines)])
        checked.append(validate_benchmark_output(chunk,128,mode,actors,vm,r.get("configuration")=="cpu-quiet",r.get("build_id")))
    if len({r["build_id"] for r in receipts})!=1 or len({r["configuration"] for r in receipts})!=1:raise ValueError("Mixed compiled identities")
    return checked


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--main",type=Path);p.add_argument("--build-dir",type=Path);p.add_argument("--build-only",action="store_true");p.add_argument("--timing",action="store_true");p.add_argument("--asan",action="store_true");a=p.parse_args()
    if os.name!="nt" or os.environ.get("VSCMD_ARG_TGT_ARCH","").lower()!="x86" or not shutil.which("cl"):p.error("use MSVC x86 developer environment")
    if a.build_only and not a.build_dir:p.error("--build-only requires --build-dir")
    if not a.build_only and not a.main:p.error("functional execution requires --main")
    with tempfile.TemporaryDirectory(prefix="stance-session-bench-") as temp:
        d=(a.build_dir or Path(temp)).resolve()
        if d.exists() and (not d.is_dir() or any(d.iterdir())):p.error("build directory must be new or empty")
        if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/"src") or d.is_relative_to(ROOT/".git"):p.error("build output inside source/Git roots")
        if a.main:
            a.main=a.main.resolve();installation=a.main.parent if a.main.name.lower()=="main" else a.main
            if d==installation or d.is_relative_to(installation):p.error("build output inside original installation")
        d.mkdir(parents=True,exist_ok=True);report={"status":"running","steps":[],"resource_inputs":[]}
        try:
            api=windows_api();step=measure(build_command(d,a.timing,a.asan),d,"compile",api);report["steps"].append(step)
            if step["exit_code"]:raise RuntimeError("Stance Session benchmark compile failed")
            exe=d/"actor-stance-session-bench.exe";require_x86(exe);report["binary_sha256"]=sha(exe)
            deps=list((d/"includes").glob("*.json"))
            if len(deps)!=4:raise RuntimeError("Missing compiler dependencies")
            report["dependencies"]=[{"path":str(path),"sha256":sha(path),"data":json.loads(path.read_text(encoding="utf-8-sig"))} for path in deps]
            sources={Path(row["data"]["Data"]["Source"]).resolve() for row in report["dependencies"]}
            if sources!={ROOT/"tools/tests/actor_stance_session_bench_test.c",GSC/"gsc_fixture.c",GSC/"gsc_session.c",GSC/"gsc_native_imports.c"}:raise RuntimeError("Wrong actual compiled sources")
            included={Path(path).resolve() for row in report["dependencies"] for path in row["data"]["Data"]["Includes"]}
            if not {ROOT/"tools/tests/actor_stance_session_test.c",GSC/"stance-vm.inc",GSC/"stance-session.inc",ROOT/"src/game/g_local.h"}.issubset(included):raise RuntimeError("Missing actual caller/GAME bodies")
            if ROOT/"tools/tests/actor_float_query_test.c" in included:raise RuntimeError("Public mock authority accidentally linked")
            if not a.build_only:
                with prepare_stance_session_assets(a.main,d,report) as cwd:
                    step=measure([str(exe)],d,"functional",api,cwd=cwd);report["steps"].append(step)
                    if step["exit_code"] or Path(step["stderr"]).read_bytes():raise RuntimeError("Stance Session benchmark semantic check failed")
                    report["functional"]=validate_output(Path(step["stdout"]).read_text())
                    manifest=json.loads((d/"actor-stance-session-bench-source-manifest.json").read_text())
                    if any(row["result"]["configuration"]!=manifest["configuration"] or row["result"]["build_id"]!=manifest["build_id"] for row in report["functional"]):raise RuntimeError("Compiled identity mismatch")
            report["status"]="passed"
        except BaseException as e:report.update(status="failed",error=f"{type(e).__name__}: {e}");raise
        finally:(d/"report.json").write_text(json.dumps(report,indent=2)+"\n")
        print(f"PASS {d/'report.json'}")


if __name__=="__main__":main()
