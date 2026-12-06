"""Actual C loaded owner linked to the full actual C++ OpenAL/EAL backend."""
import argparse,json,hashlib,shutil
from pathlib import Path
import run_gsc_float32_randomfloat_test as w
from run_cod1_loaded_owner_test import prepare_fragments
ROOT=Path(__file__).resolve().parents[2]
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--openal',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args()
    d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);cc=Path(shutil.which('cl.exe'));prepare_fragments(d);shutil.copyfile(a.openal,d/'soft_oal.dll')
    from run_cod1_loaded_loop_test import fragment
    adapter=ROOT/'src/client/snd_al_lab.inc';text=adapter.read_text();start=text.index('static short *S_AL_PCM(');end=text.index('void S_AL_RenderBlock(',start)
    (d/'loaded_bridge_adapter.inc').write_text(text[start:end]+fragment(adapter,'S_AL_RenderBlock'))
    if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
    cs=['tools/tests/cod1_loaded_bridge_test.c','src/game/q_math.c','src/game/q_shared.c'];cpp=['tools/tests/cod1_loaded_bridge_backend.cpp','src/client/al_eal/Chunk.cpp','src/client/al_eal/EalMan.cpp']
    extra=['src/client/snd_cod1_loaded_owner.h','src/client/snd_cod1_loaded_owner.inc','src/client/snd_cod1_loaded_al.inc','src/client/snd_dma.c','src/client/snd_mix.c','src/client/snd_al_lab.inc','src/client/snd_al_lab.cpp','src/client/snd_al_loaded.inc','src/client/snd_al_lab.h','src/client/snd_cod1_loaded_loop.inc','tools/tests/cod1_loaded_owner_test.c']
    extra += ['src/game/bg_cod1_sound_channel.h','src/game/bg_cod1_script_sound.h']
    flags=['/nologo','/W4','/O2','/MT','/fp:precise','/DWIN32','/D_CRT_SECURE_NO_WARNINGS','/I'+str(ROOT/'src/client'),'/I'+str(ROOT/'tools/tests'),'/I'+str(d)]
    if a.asan:flags+=['/fsanitize=address','/Zi']
    exe=d/'loaded-bridge.exe';objects=[str(d/(Path(x).stem+'.obj'))for x in cs+cpp]
    cmds=[('compile-c',[str(cc),*flags,'/c','/TC',*[str(ROOT/x)for x in cs],'/Fo:'+str(d)+'\\']),('compile-cpp',[str(cc),*flags,'/c','/TP','/EHsc','/std:c++17','/DEAXMANVERSION=3',*[str(ROOT/x)for x in cpp],'/Fo:'+str(d)+'\\']),('link',[str(cc),'/nologo','/MT',*(['/fsanitize=address','/Zi']if a.asan else[]),*objects,'/Fe:'+str(exe),'/link','user32.lib','ole32.lib','uuid.lib',*(['/DEBUG']if a.asan else[])]),('run',[str(exe)])]
    r={'status':'running','asan':a.asan,'openal':{'bytes':a.openal.stat().st_size,'sha256':hashlib.sha256(a.openal.read_bytes()).hexdigest()},'inputs':[{'path':x,'sha256':hashlib.sha256((ROOT/x).read_bytes()).hexdigest()}for x in cs+cpp+extra],'steps':[]}
    try:
        for label,cmd in cmds:
            step=w.measure(cmd,d,label,w.windows_api(),120);r['steps'].append(step)
            if step['exit_code']or step['timed_out']or not step['owned_child_reaped']:raise RuntimeError(label+' failed '+str(d))
        r['status']='passed';r['result']=(d/'run.stdout.log').read_text().strip();print(r['result'])
    finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':main()
