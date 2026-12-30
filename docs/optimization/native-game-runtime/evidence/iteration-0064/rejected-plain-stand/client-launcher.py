"""Explicit isolated mouse-capture derivative of the accepted port menu launcher.

No retail patch, no replacement of accepted modules, no input injection.
The production manifest is a base only; the engine derivative is identified separately.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--server-repo',type=Path,required=True)
    p.add_argument('--manifest',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--seconds',type=int,default=120)
    p.add_argument('--go',action='store_true')
    p.add_argument('--test-mouse-controls',action='store_true',help='Opt-in generic controls-only test profile; no original cfg/GSC edits')
    p.add_argument('--test-mouse-preset',choices=('basic','stance','stance-trace'),default='basic',help='Fixed test controls preset; stance presets require --test-mouse-controls')
    a=p.parse_args()
    server=a.server_repo.resolve()
    sys.path.insert(0,str(server/'tools/automation'))
    import native_campaign_runtime as runtime
    need=runtime.need
    need(a.test_mouse_controls or a.test_mouse_preset=='basic','Non-basic mouse preset requires --test-mouse-controls')
    m=runtime.load(a.manifest)
    worktree=Path(m['worktree']).resolve()
    git=lambda *args:subprocess.check_output(['git',*args],cwd=worktree,text=True).strip()
    need(m['base_head']=='ae049ddaeda25079b37085de655cd2eaf5af64fd','Agreed isolated test base')
    need(m['base_src_tree']=='0fe962e5eb7495f8727f177ddc42b0a228895658','Accepted production source base')
    need(subprocess.run(['git','merge-base','--is-ancestor',m['base_head'],'HEAD'],cwd=worktree,
                        stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0,'Agreed base ancestry')
    need(git('branch','--show-current')==m['branch']=='test/native-window-mouse-capture','Own isolated test branch')
    need(git('diff','--name-only',m['base_head'],'--','src').splitlines()==['src/win32/win_input.c'],'Only explicitly authorized input source differs from base')
    need(not git('ls-files','--others','--exclude-standard','--','src'),'No hidden production sources')
    need(m['compile_macro']=='CODPORT_TEST_MOUSE_CAPTURE' and m['existing_inputs_unchanged'] is True,'Explicit test guard and unchanged link inputs')
    for key in ['candidate','changed_source','source_patch','map']:
        need(runtime.pin(m[key]['path'])==m[key],'Pinned diagnostic '+key)
    need(Path(m['changed_source']['path']).resolve()==worktree/'src/win32/win_input.c','Expected changed source')
    candidate=Path(m['candidate']['path']).resolve()
    need(candidate.is_relative_to(worktree/'build/native-campaign-runtime'),'Private diagnostic engine only')
    runtime.pe32(candidate)
    args=argparse.Namespace(experiment='E0060',case='port',capture_crash=False,record_events=False,
          test_mouse_controls=a.test_mouse_controls,
          test_mouse_preset=a.test_mouse_preset,
          steam_dir=None,mesa_manifest=server/'build/native-campaign-runtime/dependencies/mesa-26.3.1-msvc/mesa-wgl-x86-manifest.json',
          mesa_extension_max_year=2005,menu=True,map='training',seconds=a.seconds,out=a.out,
          build_manifest=server/'build/native-game-runtime/iteration-0048/build-manifest.json',
          assets_manifest=server/'docs/optimization/native-game-runtime/evidence/iteration-0049/map-process-report.json')
    plan=runtime.make_plan(args)
    need(not a.test_mouse_controls or plan.get('test_controls_profile') is not None,
         'Selected server runtime must support the explicit test controls profile')
    need(a.test_mouse_preset=='basic' or plan['test_controls_profile'].get('preset','basic')==a.test_mouse_preset,
         'Selected server runtime must support the explicit test mouse preset')
    # Keep every base/source/asset/cleanup check. Name the deliberate derivative;
    # never manufacture a passed production build manifest for it.
    row={**m['candidate'],'name':'WolfSP.exe'}
    for field in ['runtime_inputs','staging_inputs']:
        plan[field]=[row if old['name']=='WolfSP.exe' else old for old in plan[field]]
    plan['diagnostic_engine']={'manifest':runtime.pin(a.manifest),'derivation':m,
                               'production_acceptance':False,'integration':False}
    plan['diagnostic_launcher']=runtime.pin(__file__)
    for key,value in [('in_testWindowCapture','1'),('developer','1')]:
        plan['settings'][key]=value
        plan['command'].extend(['+set',key,value])
    need(len(subprocess.list2cmdline(plan['command'][1:]).encode('mbcs'))<1024,'Original bounded command capacity retained')
    if not a.go:
        print(json.dumps(plan,indent=2));return
    runtime.run(plan)


if __name__=='__main__':main()
