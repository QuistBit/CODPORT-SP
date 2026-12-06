"""Actual full OpenAL/EAL backend with a local OpenAL Soft DLL; no GUI/device."""
import argparse,json,hashlib,shutil
from pathlib import Path
import run_gsc_float32_randomfloat_test as w
ROOT=Path(__file__).resolve().parents[2]
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--openal',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args()
    d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);cc=Path(shutil.which('cl.exe'));shutil.copyfile(a.openal,d/'soft_oal.dll')
    if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
    paths=['src/client/snd_al_lab.cpp','src/client/snd_al_lab.h','src/client/snd_al_loaded.inc','src/client/al_eal/Chunk.cpp','src/client/al_eal/EalMan.cpp','tools/tests/cod1_al_loaded_test.cpp']
    flags=['/nologo','/W4','/O2','/MT','/EHsc','/std:c++17','/fp:precise','/DWIN32','/DEAXMANVERSION=3','/D_CRT_SECURE_NO_WARNINGS','/I'+str(ROOT/'src/client')]
    if a.asan:flags+=['/fsanitize=address','/Zi']
    exe=d/'al-loaded.exe';cmds=[('compile',[str(cc),*flags,str(ROOT/paths[-1]),str(ROOT/paths[3]),str(ROOT/paths[4]),'/Fe:'+str(exe),'/Fo:'+str(d)+'\\','/link','user32.lib','ole32.lib','uuid.lib',*(['/DEBUG']if a.asan else[])]),('run',[str(exe)])]
    r={'status':'running','asan':a.asan,'openal':{'bytes':a.openal.stat().st_size,'sha256':hashlib.sha256(a.openal.read_bytes()).hexdigest()},'inputs':[{'path':x,'sha256':hashlib.sha256((ROOT/x).read_bytes()).hexdigest()}for x in paths],'steps':[]}
    try:
        for label,cmd in cmds:
            step=w.measure(cmd,d,label,w.windows_api(),120);r['steps'].append(step)
            if step['exit_code']or step['timed_out']or not step['owned_child_reaped']:raise RuntimeError(label+' failed '+str(d))
        r['status']='passed';r['result']=(d/'run.stdout.log').read_text().strip();print(r['result'])
    finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':main()
