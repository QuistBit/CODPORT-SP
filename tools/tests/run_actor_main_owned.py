"""Build the real GSC fixture and Session in a private instrumented source copy."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("checkout",type=Path)
    p.add_argument("--work",type=Path)
    p.add_argument("--frozen",action="store_true",help="exercise only the original pointer API against the unmodified inputs")
    p.add_argument("--save",type=Path)
    a=p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        dst=a.work or Path(tmp)
        dst.mkdir(parents=True,exist_ok=True)
        overlays=Path(__file__).resolve().parents[2]
        units=dst/"src/game/cod1_gsc"
        shutil.copytree(a.checkout/"src/game/cod1_gsc",units,dirs_exist_ok=True)
        for x in (a.checkout/"src/game").glob("*.h"):
            shutil.copy2(x,units.parent/x.name)
        shutil.copytree(a.checkout/"src/qcommon",dst/"src/qcommon",dirs_exist_ok=True)
        if not a.frozen:
            for name in ("gsc_session.h","gsc_locomotion_owned.h","gsc_vm_locomotion_main.inc",
                         "gsc_session_r243_controller.inc"):
                shutil.copy2(overlays/"src/game/cod1_gsc"/name,units/name)
        elif (units/"gsc_locomotion_owned.h").exists():
            raise ValueError("Use a separate, clean build directory for the frozen reference.")
        driver=units/"gsc_vm_r243_controller_driver.inc"
        data=(a.checkout/"src/game/cod1_gsc"/driver.name).read_text(encoding="utf8")
        for old,new in (
          ("const GscProgram*g;int i;","extern unsigned test_ranges,test_functions,test_tasks;const GscProgram*g;int i;++test_ranges;"),
          ("for(i=0;i<g->func_count;i++){","for(i=0;i<g->func_count;i++){++test_functions;"),
          ("const Task*t=task_at(r,i);","const Task*t=task_at(r,i);++test_tasks;")):
            assert old in data,old
            data=data.replace(old,new,1)
        driver.write_text(data,encoding="utf8")
        tests=dst/"tools/tests";tests.mkdir(parents=True,exist_ok=True)
        host="src/game/gsc_host/g_cod1_training_turret_host.inc"
        # Compile the real caller's three-way short circuit for diagnostics.
        source=((a.checkout if a.frozen else overlays)/host).read_text(encoding="utf8")
        region=source.split("if(runner->published){\n   GscTrainingAppearance appearance;",1)[1]
        decl=next(line for line in region.splitlines() if "GscEntityExecutionCertificate cert=" in line)
        entry=region.split('stage="owned locomotion MAIN";',1)[1].split("/* Entry can execute",1)[0]
        assert "authority->resolve(" in entry and "goto stop;" in entry
        (tests/"actor_main_caller.inc").write_text(decl+"\n"+entry,encoding="utf8")
        for x in ("actor_main_owned_test.c","actor_main_owned_session.c"):
            shutil.copy2(Path(__file__).with_name(x),tests/x)
        exe=dst/"actor-main.exe"
        cmd=["cl","/nologo","/std:c11","/Od","/Gy","/D_CRT_SECURE_NO_WARNINGS",
             tests/"actor_main_owned_test.c",tests/"actor_main_owned_session.c",units/"gsc_native_imports.c",
             "/Fe:"+str(exe),"/link","/OPT:REF","/STACK:8388608"]
        if a.frozen:cmd.insert(1,"/DTEST_FROZEN")
        subprocess.run(cmd,cwd=dst,check=True)
        run=subprocess.run([exe],cwd=dst,stdout=subprocess.PIPE,text=True)
        print(run.stdout)
        run.check_returncode()
        if a.save:
            rows=[line.split("\t")[1:] for line in run.stdout.splitlines() if line.startswith("OBS\t")]
            a.save.write_text(json.dumps(rows,indent=1)+"\n",encoding="utf8")

if __name__=="__main__":main()
