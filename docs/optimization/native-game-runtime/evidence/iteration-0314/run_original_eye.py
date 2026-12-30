"""Run the isolated, pinned retail GAME two-receiver GetEye component."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT=Path.cwd()
TOOLCHAIN=Path("C:/Program Files/Microsoft Visual Studio/18/Community/Common7/Tools/VsDevCmd.bat")
EXPECTED="27930aa3f663d0af39a90e6956c980be1e599e0f0c98191a9fb7eaba61481577"


def pin(path):
    data=path.read_bytes()
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())


def msvc_environment():
    result=subprocess.run(
        'cmd.exe /d /u /v:off /s /c "call "%CODPORT_VSDEVCMD%" -arch=x86 -host_arch=x86 >nul && set"',
        env=dict(os.environ,CODPORT_VSDEVCMD=str(TOOLCHAIN)),capture_output=True,check=True,timeout=60)
    env={}
    for line in result.stdout.decode("utf-16-le").splitlines():
        if "=" in line and not line.startswith("="):
            key,value=line.split("=",1)
            env[key]=value
    assert env.get("VSCMD_ARG_TGT_ARCH","").lower()=="x86"
    return env


def run(args, cwd, name, env):
    r=subprocess.run(args,cwd=cwd,env=env,capture_output=True,timeout=40)
    (cwd/f"{name}.stdout.log").write_bytes(r.stdout)
    (cwd/f"{name}.stderr.log").write_bytes(r.stderr)
    if r.returncode:
        print(r.stdout.decode(errors="replace")[-2400:])
        print(r.stderr.decode(errors="replace")[-2400:])
    r.check_returncode()
    return r


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-game",required=True,type=Path)
    parser.add_argument("--build-dir",required=True,type=Path)
    parser.add_argument("--asan",action="store_true")
    args=parser.parse_args()
    source=Path(__file__).with_name("original_two_receiver_eye.c")
    native=args.original_game.resolve()
    before=pin(native)
    assert before==dict(bytes=737280,sha256=EXPECTED)
    directory=args.build_dir.resolve()
    assert directory.is_relative_to(ROOT/"build/native-game-runtime") and not directory.exists()
    directory.mkdir()
    target=directory/"original-eye.exe"
    env=msvc_environment()
    cl=Path(env["VCToolsInstallDir"])/"bin/HostX86/x86/cl.exe"
    cmd=[str(cl),"/nologo","/std:c11","/Od","/Zi","/W4","/WX"]
    if args.asan:
        cmd.append("/fsanitize=address")
    cmd.extend([str(source),"/Fe:"+str(target)])
    run(cmd,directory,"compile",env)
    result=run([str(target),str(native)],directory,"run",env)
    after=pin(native)
    assert before==after and not result.stderr
    stdout=result.stdout.decode()
    assert "ORIGINAL_EYE_RESULT cases=8 cold=3 ready=1 same_tick_cached=4 publications=8 receiver_isolation=8" in stdout
    receipt=dict(asan=args.asan,original_game=before,original_game_preserved=True,source_exact=pin(source),
                 executable=pin(target),stdout=stdout,exit_code=result.returncode,debug_method="isolated retail GAME getter with controlled ENGINE imports",
                 original_engine_executed=False,original_game_asan_instrumented=False,real_map_or_controller=False)
    (directory/"receipt.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8",newline="\n")
    print(stdout,end="")


if __name__=="__main__":
    main()
