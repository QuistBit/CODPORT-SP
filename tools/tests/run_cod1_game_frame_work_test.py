"""Compile the production GAME frame functions with observable host services."""
import os
from pathlib import Path
import subprocess
import tempfile

root=Path(__file__).resolve().parents[2]
game=(root/"src/game/g_main.c").read_text(encoding="utf-8")
api=(root/"src/game/g_public.h").read_text(encoding="utf-8")
globals_start=game.index("enum { G_FRAME_CLOSED,")
globals_end=game.index("\n}",game.index("static int G_FrameSliceExpired(void){",globals_start))+2
body=game.index("static int G_OpenFrame(int levelTime) {")
end=game.index("\n}",game.index("void G_RunFrame(int levelTime){",body))+2
code=api[api.index("enum { COD1_FRAME_MORE="):].split(";",1)[0]+";\n"+game[globals_start:globals_end]+"\n"+game[body:end]
with tempfile.TemporaryDirectory(prefix="cod1_game_frame_") as tmp:
    p=Path(tmp)
    (p/"game-frame.inc").write_text(code,encoding="utf-8")
    c=Path(__file__).with_name("cod1_game_frame_work_test.c")
    exe=p/("test.exe" if os.name=="nt" else "test")
    if os.name=="nt":
        cmd=["cl","/nologo","/std:c11","/O2","/I"+str(p),str(c),"/Fe:"+str(exe)]
    else:
        cmd=[os.environ.get("CC","cc"),"-std=c11","-O2","-I",p,c,"-o",exe]
    subprocess.run(cmd,cwd=p,check=True)
    subprocess.run([exe],cwd=p,check=True)
