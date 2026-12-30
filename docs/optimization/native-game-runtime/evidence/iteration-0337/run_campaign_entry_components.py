import os
from pathlib import Path
import runpy
import subprocess
import sys
import types

root=Path.cwd()
here=Path(__file__).resolve().parent
work=root/"build/native-game-runtime/iteration-0336"
docs=root/"docs/optimization/native-game-runtime/evidence"
sys.modules["proposal_sources"]=types.SimpleNamespace(ROOT=root,all_sources=lambda:{})
helper=runpy.run_path(str(docs/"iteration-0308/build_candidate.py"))
helper["msvc_environment"]()
candidate=runpy.run_path(str(here/"campaign_entry_sources.py"))["entry_sources"](True)
for name,data in candidate.items():
    path=work/"campaign-entry-component"/name
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(data,encoding="utf-8")
project=work/"campaign-entry-component"
config=Path("src/game/gsc_host/g_cod1_campaign_config47.h")
(project/config).write_bytes((root/config).read_bytes())
tests=("a_campaign_entry","b_campaign_features","d_campaign_owner","e_campaign_lane","i_campaign_default")
for case in tests:
    name="opt_r47"+case+"_test.c"
    source=project/"tools/tests"/name
    if not source.exists():
        source.parent.mkdir(parents=True,exist_ok=True)
        source.write_bytes((root/"tools/tests"/name).read_bytes())
    for sanitize in (False,True):
        suffix="asan" if sanitize else "plain"
        target=project/(case+"-"+suffix)
        target.mkdir(exist_ok=True)
        command=["cl.exe","/nologo","/W4","/Od","/I"+str(project/"src/game/gsc_host"),str(source),"/Fe:"+str(target/"test.exe")]
        if sanitize: command[1:1]=["/fsanitize=address","/Zi"]
        subprocess.run(command,cwd=target,check=True)
        subprocess.run([str(target/"test.exe")],cwd=target,check=True)
