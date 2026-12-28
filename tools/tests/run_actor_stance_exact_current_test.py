"""Normal-API ExactCurrent differential guards, full actual VM/Session/GAME.

Source/entity/map leaves and defensive mutation callbacks are fixtures. The
optional raw VM overlay changes only the primary translation unit's stance
include; explicit reverse proofs retain every other actual VM byte. Semantic
observations remain enabled in both configurations; this is not a timing test.
Trace covers map certificates, stance provider validation and query/return,
and the entity-host validate leaf reached by Current. Source reads, getent
lookup and final marker SetOrigin are outside this selected callback trace.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import tempfile

import run_actor_stance_session_test as session
from run_actor_stance_query_test import ACTOR_BYTES
from native_game_stance_session_assets import prepare_stance_session_assets
from run_native_game_runtime import measure, windows_api, require_x86, git_output, git_bytes

ROOT=session.ROOT
GSC=session.GSC
NAMES=("read_true","read_false","setter","guards_read","guards_setter","checking_raw","checking_exact","validate_refused","map_active","slot_active","request_active","resource_after_commit","public_reentry","wait_read","wait_slot","wait_map","wait_time","wait_retired")


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def relocated(body,path):
    result=session.base.includes(body,path);restored=result
    for relative in re.findall(r'^#include "([^"]+)"',body,re.MULTILINE):
        restored=restored.replace('#include "'+str((path.parent/relative).resolve()).replace("\\","/")+'"','#include "'+relative+'"')
    if restored!=body:raise ValueError("Whole-body include relocation reverse proof failed")
    return result


def build_command(directory,timing=False,asan=False,vm_source=None):
    directory=Path(directory).resolve();command=session.build_command(directory,timing,asan)
    primary=GSC/"gsc_fixture.c";vm_source=Path(vm_source).resolve() if vm_source else GSC/"stance-vm.inc"
    vm=vm_source.read_text(encoding="utf-8");original=primary.read_text(encoding="utf-8")
    vm_generated=directory/"stance_exact_vm.inc";generated=directory/"gsc_fixture.exact.c"
    vm_generated.write_text(relocated(vm,vm_source),encoding="utf-8")
    token='#include "'+str(GSC/"stance-vm.inc").replace("\\","/")+'"'
    replacement='#include "'+str(vm_generated).replace("\\","/")+'"'
    normal=relocated(original,primary)
    if normal.count(token)!=1:raise ValueError("Actual VM stance include not unique")
    body=normal.replace(token,replacement)
    if body.replace(replacement,token)!=normal:raise ValueError("Primary VM include-only reverse proof failed")
    generated.write_text(body,encoding="utf-8")
    source=ROOT/"tools/tests/actor_stance_exact_current_test.c"
    command[command.index(str(ROOT/"tools/tests/actor_stance_session_test.c"))]=str(source)
    command[command.index(str(primary))]=str(generated)
    command[command.index("/Fe:"+str(directory/"actor-stance-session.exe"))]="/Fe:"+str(directory/"actor-stance-exact-current.exe")
    inputs=[source,ROOT/"tools/tests/actor_stance_session_test.c",Path(__file__),Path(session.__file__),primary,vm_source,GSC/"gsc_session.c",GSC/"gsc_native_imports.c",GSC/"stance-session.inc",GSC/"stance-profile.h",ROOT/"src/game/gsc_host/g_cod1_r243_stance.inc"]
    def relative(path):
        try:return str(path.relative_to(ROOT))
        except ValueError:return str(path)
    identity={"timing":bool(timing),"asan":bool(asan),"configuration":"quiet" if timing else "counted","command":command,
      "observation_scope":"semantic counters/traces enabled in both configurations; no performance baseline",
      "source_head":git_output("rev-parse","HEAD"),"source_tree":git_output("rev-parse","HEAD:src"),
      "tracked_diff_sha256":hashlib.sha256(git_bytes("diff","--binary","HEAD","--","src","tools/tests")).hexdigest(),
      "compiler":{"path":command[0],"sha256":sha(command[0])},"sources":[{"path":relative(p),"sha256":sha(p)} for p in inputs],
      "vm_overlay":{"path":str(vm_source),"sha256":sha(vm_source)},
      "fragments":[{"path":p.name,"sha256":sha(p)} for p in sorted(directory.glob("*.inc")) if p.name!="stance_exact_build.inc"],
      "generated_primary":{"path":str(generated),"sha256":sha(generated)},
      "body_proof":{"primary_source_sha256":hashlib.sha256(original.encode()).hexdigest(),"primary_include_relocated_sha256":hashlib.sha256(normal.encode()).hexdigest(),"primary_stripped_sha256":hashlib.sha256(body.replace(replacement,token).encode()).hexdigest(),"primary_exact_match":True,
      "vm_source_sha256":hashlib.sha256(vm.encode()).hexdigest(),"vm_stripped_sha256":hashlib.sha256(vm.encode()).hexdigest(),"vm_exact_match":True,"only_primary_change":"stance-vm.inc include target; all other relative includes relocated without body changes"}}
    build_id=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
    (directory/"stance_exact_build.inc").write_text(f'#define STANCE_EXACT_BUILD_ID "{build_id}"\n#define STANCE_EXACT_CONFIGURATION "{identity["configuration"]}"\n')
    (directory/"actor-stance-exact-current-source-manifest.json").write_text(json.dumps({**identity,"build_id":build_id,"scope":__doc__},indent=2)+"\n")
    return command


def validate_output(text):
    lines=text.splitlines()
    items=[json.loads(line[len("STANCE_EXACT_CASE "):]) for line in lines if line.startswith("STANCE_EXACT_CASE ")]
    results=[json.loads(line[len("STANCE_EXACT_RESULT "):]) for line in lines if line.startswith("STANCE_EXACT_RESULT ")]
    if len(items)!=36 or len(results)!=1 or lines.count("PASS actor stance ExactCurrent")!=1:raise ValueError("Missing/duplicate genuine ExactCurrent result")
    result=results[0];keys={"schema","configuration","build_id","cases","request_bytes","actor_bytes","sentient_bytes","entity_bytes","entity_targetname_offset","pointer_bytes","normal_session","actual_authorities","full_actor_equality","full_sentient_equality","full_entity_equality"}
    integer_fields=("schema","cases","request_bytes","actor_bytes","sentient_bytes","entity_bytes","entity_targetname_offset","pointer_bytes")
    if set(result)!=keys or any(type(result[k]) is not int for k in integer_fields) or tuple(result[k] for k in ("schema","cases","request_bytes","actor_bytes","sentient_bytes","entity_bytes","pointer_bytes","entity_targetname_offset"))!=(1,36,80,ACTOR_BYTES,152,3128,4,2548):raise ValueError("Wrong ExactCurrent result schema/layout")
    if any(result[k] is not True for k in ("normal_session","actual_authorities","full_actor_equality","full_sentient_equality","full_entity_equality")) or result["configuration"] not in ("counted","quiet") or type(result["build_id"]) is not str or not re.fullmatch("[0-9a-f]{64}",result["build_id"]):raise ValueError("Wrong actual authority/build proof")
    fields={"case","scenario","stack","session_ok","state","session_id","public_program","query_now","queries","markers","marker","final_mask","game_accepted","game_allowed","game_mask","fault","nested","cancelled_observed","busy_refusals","retired_checks","guard_rejects","guard_accepts","wrong_callback_calls","validations","certificates","entity_validations","program","runtime","catalog","task","call","error","request_hex","actor_hex","sentient_hex","entity_hex","entity_semantic_hex","events"}
    string_fields={"scenario","state","error","request_hex","actor_hex","sentient_hex","entity_hex","entity_semantic_hex"};bool_fields={"stack","session_ok"}
    for i,c in enumerate(items):
        if set(c)!=fields or any(type(c[k]) is not str for k in string_fields) or any(type(c[k]) is not bool for k in bool_fields) or any(type(c[k]) is not int for k in fields-string_fields-bool_fields-{"events"}):raise ValueError("Wrong ExactCurrent case fields/types")
        s=i%18;positive=s<=4 or s==13;setter=s in (2,4,11,12);mask=2 if s==1 else 1;final=5 if setter and (positive or s==11) else mask
        if (c["case"],c["scenario"],c["stack"],c["session_ok"],c["state"])!=(i,NAMES[s],i>=18,positive,"completed" if positive else "failed"):raise ValueError("Wrong case selection/outcome")
        queries=1 if s<=13 else 0;accepted=1 if positive or s==11 else 0 if queries else -1;allowed=(0 if s==1 else 1) if accepted==1 else 2
        marker=5 if setter else 2 if s==1 else 1
        wanted=(queries,int(positive),marker if positive else -1,final,accepted,allowed,final,int(not positive),int(s in (5,6)),int(5<=s<=10),int(s==12),int(queries),86 if s in (3,4) else 0,2 if s in (3,4) else 0,0)
        got=tuple(c[k] for k in ("queries","markers","marker","final_mask","game_accepted","game_allowed","game_mask","fault","nested","cancelled_observed","busy_refusals","retired_checks","guard_rejects","guard_accepts","wrong_callback_calls"))
        if got!=wanted:raise ValueError(f"Wrong ExactCurrent guard/commit outcome case {i}: {got} != {wanted}")
        if bool(c["error"])==positive or c["session_id"]<=0 or c["public_program"]<=0 or c["certificates"]<=0:raise ValueError("Missing public Session/error/certificate evidence")
        if c["query_now"]!=(50 if s==13 else 0 if queries else -1) or (queries and (c["program"]!=c["public_program"] or any(c[k]<=0 for k in ("program","runtime","catalog","call")))):raise ValueError("Missing real minted caller/time")
        if any(c[k]<0 for k in ("queries","markers","final_mask","fault","nested","cancelled_observed","busy_refusals","retired_checks","guard_rejects","guard_accepts","validations","certificates","entity_validations","program","runtime","catalog","task","call")):raise ValueError("Negative counter/identity")
        if any(not re.fullmatch("[0-9a-f]{"+str(size*2)+"}",c[key]) for key,size in (("request_hex",80),("actor_hex",ACTOR_BYTES),("sentient_hex",152),("entity_hex",3128),("entity_semantic_hex",3128))):raise ValueError("Missing exact request/full record bytes")
        raw=bytes.fromhex(c["entity_hex"]);normalized=bytes.fromhex(c["entity_semantic_hex"]);offset=result["entity_targetname_offset"]
        if not any(raw[offset:offset+4]) or normalized!=raw[:offset]+bytes(4)+raw[offset+4:]:raise ValueError("Entity normalization modified bytes beyond the one proven targetname pointer")
        request=bytes.fromhex(c["request_hex"])
        if queries:
            expected=(77,128,1,c["program"],c["runtime"],c["catalog"],c["task"],c["call"],c["query_now"],1,5 if setter else 0,b"stand\0\0\0")
            if struct.unpack("<QIIQQQQQiII8s4x",request)!=expected or request[-4:]!=bytes(4):raise ValueError("Request bytes do not match actual minted arguments")
        elif request!=bytes(80) or any(c[k] for k in ("program","runtime","catalog","task","call")):raise ValueError("Refused pre-provider call fabricated a request")
        events=c["events"]
        if type(events) is not list or not events or any(type(e) is not list or len(e)!=5 or any(type(v) is not int for v in e) or e[0] not in (1,2,3,4,5) for e in events):raise ValueError("Wrong external callback trace")
        if sum(e[0]==1 for e in events)!=c["certificates"] or sum(e[0]==2 for e in events)!=c["validations"] or sum(e[0]==3 for e in events)!=queries or sum(e[0]==4 for e in events)!=queries or sum(e[0]==5 for e in events)!=c["entity_validations"]:raise ValueError("Trace/counter mismatch")
        if any(e[1]!=77 or e[2:4]!=[0,0] or e[4] not in (0,1) for e in events if e[0]==1):raise ValueError("Wrong map callback arguments")
        if any(e[1:4]!=[77,128,1] or e[4] not in (0,1) for e in events if e[0]==2):raise ValueError("Wrong provider validate arguments")
        if any(e[1:4]!=[77,128,1] or e[4] not in (0,1) for e in events if e[0]==5):raise ValueError("Wrong entity-host validate arguments")
        if queries:
            qevent=[e for e in events if e[0]==3][0];ret=[e for e in events if e[0]==4][0]
            if qevent!=[3,c["query_now"],1,5 if setter else 0,0] or ret!=[4,final,allowed,0,accepted]:raise ValueError("Wrong actual query arguments/results")
    if sum(line.startswith("R243 STANCE_SESSION_BOUND ") for line in lines)!=36:raise ValueError("Missing actual Session bind markers")
    return {"result":result,"cases":items}


def compare_outputs(control_text,candidate_text):
    """Strict differential, excluding only the proven raw ASLR pointer bytes.

    Both raw entity records are retained and independently checked against
    their semantic representation. All request identities, external callback
    args/order/results, errors, whole Actor/Sentient and other Entity bytes
    must match. Build ID and build configuration are provenance, not results.
    """
    control=validate_output(control_text);candidate=validate_output(candidate_text)
    layout=lambda item:{k:v for k,v in item["result"].items() if k not in ("build_id","configuration")}
    if layout(control)!=layout(candidate):raise ValueError("Differential layout/authority mismatch")
    semantic=lambda item:[{k:v for k,v in c.items() if k!="entity_hex"} for c in item["cases"]]
    if semantic(control)!=semantic(candidate):raise ValueError("Differential callback/request/result/error/full state mismatch")
    return {"cases":36,"exact_match":True,"only_normalization":"gentity_t.targetname pointer (raw record retained; exact full per-process expected-record check)","semantic_sha256":hashlib.sha256(json.dumps(semantic(control),sort_keys=True).encode()).hexdigest()}


def validate_dependencies(directory,report):
    directory=Path(directory);deps=list((directory/"includes").glob("*.json"))
    if len(deps)!=4:raise RuntimeError("Missing four actual compiler dependency files")
    report["dependencies"]=[{"path":str(p),"sha256":sha(p),"data":json.loads(p.read_text(encoding="utf-8-sig"))} for p in deps]
    expected={ROOT/"tools/tests/actor_stance_exact_current_test.c",directory/"gsc_fixture.exact.c",GSC/"gsc_session.c",GSC/"gsc_native_imports.c"}
    if {Path(e["data"]["Data"]["Source"]).resolve() for e in report["dependencies"]}!=expected:raise RuntimeError("Wrong actual translation units")
    includes={Path(p).resolve() for e in report["dependencies"] for p in e["data"]["Data"]["Includes"]}
    if not {directory/"stance_exact_vm.inc",GSC/"stance-session.inc",GSC/"stance-data.h",ROOT/"src/game/g_local.h",ROOT/"src/game/g_cod1_actor.h",ROOT/"tools/tests/actor_stance_session_test.c"}.issubset(includes):raise RuntimeError("Missing actual VM/Session/GAME dependencies")
    if ROOT/"tools/tests/actor_float_query_test.c" in includes or ROOT/"tools/tests/actor_stance_query_test.c" in includes:raise RuntimeError("Mock authority linked into caller proof")


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--main",type=Path);p.add_argument("--build-dir",type=Path);p.add_argument("--build-only",action="store_true");p.add_argument("--timing",action="store_true");p.add_argument("--asan",action="store_true");p.add_argument("--vm-source",type=Path);a=p.parse_args()
    if os.name!="nt" or os.environ.get("VSCMD_ARG_TGT_ARCH","").lower()!="x86" or not shutil.which("cl"):p.error("use MSVC x86 developer environment")
    if a.build_only and not a.build_dir:p.error("--build-only requires --build-dir")
    if not a.build_only and not a.main:p.error("functional execution requires --main")
    if a.vm_source and not a.vm_source.is_file():p.error("--vm-source must be an existing raw stance-vm.inc file")
    with tempfile.TemporaryDirectory(prefix="stance-exact-build-") as temp:
        d=(a.build_dir or Path(temp)).resolve()
        if d.exists() and (not d.is_dir() or any(d.iterdir())):p.error("build directory must be new or empty")
        if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/"src") or d.is_relative_to(ROOT/".git"):p.error("build output inside protected sources/Git")
        if a.main:
            a.main=a.main.resolve();installation=a.main.parent if a.main.name.lower()=="main" else a.main
            if d==installation or d.is_relative_to(installation):p.error("build output inside original installation")
        d.mkdir(parents=True,exist_ok=True);report={"status":"running","steps":[],"resource_inputs":[]}
        try:
            api=windows_api();command=build_command(d,a.timing,a.asan,a.vm_source);step=measure(command,d,"compile",api);report["steps"].append(step)
            if step["exit_code"]:raise RuntimeError("ExactCurrent compilation failed")
            exe=d/"actor-stance-exact-current.exe";require_x86(exe);report["binary_sha256"]=sha(exe);validate_dependencies(d,report)
            if not a.build_only:
                with prepare_stance_session_assets(a.main,d,report) as cwd:
                    step=measure([str(exe)],d,"functional",api,cwd=cwd);report["steps"].append(step)
                    if step["exit_code"] or Path(step["stderr"]).read_bytes():raise RuntimeError("ExactCurrent functional failed; retained raw logs")
                    report["functional"]=validate_output(Path(step["stdout"]).read_text())
                    manifest=json.loads((d/"actor-stance-exact-current-source-manifest.json").read_text())
                    if report["functional"]["result"]["build_id"]!=manifest["build_id"] or report["functional"]["result"]["configuration"]!=manifest["configuration"]:raise RuntimeError("Wrong actual compiled identity")
            report["status"]="passed"
        except BaseException as e:report.update(status="failed",error=f"{type(e).__name__}: {e}");raise
        finally:(d/"report.json").write_text(json.dumps(report,indent=2)+"\n")
        print(f"PASS {d/'report.json'}")


if __name__=="__main__":main()
