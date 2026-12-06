"""Actual private loaded owner/cache/PCM component; x86 MSVC environment."""
import argparse,json,hashlib,shutil
from pathlib import Path
import run_gsc_float32_randomfloat_test as w
from run_cod1_loaded_loop_test import fragment
ROOT=Path(__file__).resolve().parents[2]
def body(path,name,result):
    text=path.read_text();signature='static float '+name+'(' if result=='float' else 'static void '+name+'('
    start=text.index(signature);end=text.index('\n',start)
    # These two existing numeric functions are single-line definitions.
    return text[start:end]+'\n'
def prepare_fragments(d):
    dma=ROOT/'src/client/snd_dma.c';mix=ROOT/'src/client/snd_mix.c'
    (d/'loaded_owner_numeric.inc').write_text(body(dma,'S_Cod1SlaveScale','float')+body(dma,'S_Cod1SpatializeSlave','void'))
    (d/'loaded_owner_pcm.inc').write_text(fragment(mix,'S_PaintChannelFrom16')+fragment(mix,'S_PaintChannelFrom16Cod1')+'\n#include "snd_cod1_loaded_loop.inc"\n'+fragment(mix,'S_Cod1LoadedPaint')+fragment(mix,'S_Cod1LoadedPaintFinite'))
    (d/'loaded_owner_cache.inc').write_text(fragment(dma,'S_FreeOldestSound')+fragment(dma,'S_memoryLoad'))
    (d/'loaded_owner_lifecycle.inc').write_text(fragment(ROOT/'src/client/snd_cod1_loop_sound.inc','S_Cod1LoopModuleReset'))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args()
    d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);cc=Path(shutil.which('cl.exe'));prepare_fragments(d)
    if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
    inputs=[ROOT/x for x in ['src/client/snd_dma.c','src/client/snd_mix.c','src/client/snd_cod1_loaded_al.inc','src/client/snd_cod1_loaded_owner.inc','src/client/snd_cod1_loaded_owner.h','src/client/snd_cod1_loaded_loop.inc','src/client/snd_cod1_alias.h','src/client/snd_cod1_loop_sound.inc','src/client/snd_cod1_voice.inc','src/game/bg_cod1_loop_parameters.h','src/game/q_math.c','src/game/q_shared.c','tools/tests/cod1_loaded_owner_test.c']]
    inputs += [ROOT/'src/game/bg_cod1_sound_channel.h',ROOT/'src/game/bg_cod1_script_sound.h']
    flags=['/nologo','/W4','/O2','/MT','/fp:precise','/DWIN32','/D_CRT_SECURE_NO_WARNINGS','/I'+str(ROOT/'src/client'),'/I'+str(d)]
    if a.asan:flags+=['/fsanitize=address','/Zi']
    exe=d/'loaded-owner.exe';cmds=[('compile',[str(cc),*flags,str(ROOT/'tools/tests/cod1_loaded_owner_test.c'),str(ROOT/'src/game/q_math.c'),str(ROOT/'src/game/q_shared.c'),'/Fe:'+str(exe),'/Fo:'+str(d)+'\\','/link',*(['/DEBUG']if a.asan else[])]),('run',[str(exe)])]
    r={'status':'running','asan':a.asan,'inputs':[{'path':x.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(x.read_bytes()).hexdigest()}for x in inputs],'steps':[]}
    try:
        for label,cmd in cmds:
            step=w.measure(cmd,d,label,w.windows_api(),90);r['steps'].append(step)
            if step['exit_code'] or step['timed_out']or not step['owned_child_reaped']:raise RuntimeError(label+' failed '+str(d))
        r['status']='passed';r['result']=(d/'run.stdout.log').read_text().strip();print(r['result'])
    finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':main()
