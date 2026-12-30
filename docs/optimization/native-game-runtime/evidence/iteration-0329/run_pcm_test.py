from pathlib import Path
import os,runpy,subprocess,sys,types
root=Path.cwd()
work=Path(__file__).parent
doc=root/"docs/optimization/native-game-runtime/evidence"
os.environ["CODPORT_PROPOSAL_ROOT"]=str(root)
sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=root,all_sources=lambda:{})
runpy.run_path(str(doc/"iteration-0308/build_candidate.py"))["msvc_environment"]()
for mode, flags in (("plain",[]),("asan",["/fsanitize=address","/Zi"])):
    directory = work / mode
    directory.mkdir(exist_ok=True)
    exe=directory/"test_pcm.exe"
    result=subprocess.run(["cl","/nologo","/TC","/std:c11","/W4",*flags,"/Fe:"+str(exe),str(work/"test_pcm.c")],
                          check=True,cwd=directory,capture_output=True)
    result=subprocess.run([exe],check=True,capture_output=True)
    (directory/"result.log").write_bytes(result.stdout+result.stderr)
    print(mode,result.stdout.decode().strip())
