from pathlib import Path
import argparse, hashlib, json, runpy, subprocess, sys, types

ROOT=Path.cwd()
WORK=Path(__file__).resolve().parent
DOCS=ROOT/"docs/optimization/native-game-runtime/evidence"
p=argparse.ArgumentParser()
p.add_argument("--out",type=Path,required=True)
p.add_argument("--asan",action="store_true")
a=p.parse_args()
out=a.out.resolve()
assert out.parent==WORK and not out.exists()
out.mkdir()
builder=runpy.run_path(str(WORK/"build_course_retirement.py"))
sources=builder["all_sources"]()
sys.path.insert(0,str(ROOT/"tools/tests"))
from run_actor_setanim_transaction_test import base
body=base.function

host=builder["HOST"]
boot=(ROOT/(host+"g_cod1_actor_bootstrap_host.inc")).read_text(encoding="utf-8")
tx=(ROOT/(host+"g_cod1_entity_delete_transaction.inc")).read_text(encoding="utf-8")
receipts=sources[builder["RECEIPTS"]]
selector=sources[builder["SELECTOR"]]
course=sources[builder["COURSE"]]
runtime=sources[builder["RUNTIME"]]
i=course.index("typedef struct {\n unsigned next,count,stage;")
j=course.index("} CourseClockCursor;",i)+len("} CourseClockCursor;")
units={
    "retirement_receipt_actual.inc":[body(boot,"static int Cod1ActorDeleteAuthorized("),body(tx,"int G_Cod1EntityDeleteRetiredIdentity("),
        body(receipts,"int G_Cod1ActorBootstrapReadCommittedDelete("),body(selector,"static int GscTestReadPlacedRetirement("),
        body(selector,"int FoleySameBucketRetirement(")],
    "course_cursor_actual.inc":[course[i:j]],
    "course_steps_actual.inc":[body(course,"static int TrainingCourseClockStepsCore("),body(course,"static int TrainingCourseClockSteps("),
        body(course,"int TrainingCourseClocksBeforeVmSlice(")],
    "course_entry_actual.inc":[body(runtime,"static int FoleyPrivateBeforeVm(")],
}
for name,pieces in units.items():
    (out/name).write_text("\n".join(pieces)+"\n",encoding="utf-8",newline="\n")
sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=ROOT,all_sources=lambda:{})
runpy.run_path(str(DOCS/"iteration-0308/build_candidate.py"))["msvc_environment"]()
command=["cl.exe","/nologo","/TC","/std:c11","/DCOD1_GSC_TEST_WIP=1","/I"+str(out),"/I"+str(ROOT/"src/game"),
         "/I"+str(ROOT/"src/qcommon"),"/Fe:"+str(out/"course_retirement.exe"),str(WORK/"course_retirement_test.c")]
if a.asan: command[1:1]=["/fsanitize=address","/Zi"]
compiled=subprocess.run(command,cwd=out,capture_output=True)
(out/"compile.log").write_bytes(compiled.stdout+compiled.stderr)
if compiled.returncode:
    print(compiled.stdout.decode(errors="replace"),compiled.stderr.decode(errors="replace"))
    raise SystemExit(compiled.returncode)
result=subprocess.run([out/"course_retirement.exe"],cwd=out,capture_output=True)
(out/"run.log").write_bytes(result.stdout+result.stderr)
if result.returncode:
    print(result.stdout.decode(errors="replace"),result.stderr.decode(errors="replace"))
    raise SystemExit(result.returncode)
text=result.stdout.decode().strip()
assert text.startswith("COURSE_RETIREMENT_RESULT cases=12")
def pin(path):
    data=path.read_bytes()
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
report=dict(status="passed",asan=a.asan,output=text,components={name:pin(out/name) for name in units},
            executable=pin(out/"course_retirement.exe"))
(out/"report.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(text)
