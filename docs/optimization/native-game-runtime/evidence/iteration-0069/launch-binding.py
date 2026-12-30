"""Private E0071 binding of genuine E0070 modules and approved capture engine."""
import argparse,json,subprocess,sys
from pathlib import Path
R=Path(r'C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime')
T=Path(r'C:/Users/Administrator/Documents/Codex/CODPORT-SP-window-capture-test')
sys.path.insert(0,str(R/'tools/automation'))
import native_campaign_runtime as runtime
need=runtime.need
p=argparse.ArgumentParser();p.add_argument('--go',action='store_true');p.add_argument('--out',type=Path,required=True);p.add_argument('--accepted-client',action='store_true');a=p.parse_args()
git=lambda *args:subprocess.check_output(['git',*args],cwd=R,text=True).strip()
SRC='9de55ebd944ecd6087e931dac8e3ba4a5518515b'
need(git('branch','--show-current')=='optimization/native-game-runtime'and git('rev-parse','HEAD:src')==SRC,'Owned candidate source')
summary=runtime.load(R/'docs/optimization/native-game-runtime/evidence/iteration-0068/build-summary.json')
need(summary['status']=='passed'and summary['production_src_tree']==SRC and summary['whole_build']['exit_code']==0,'Actual accepted full build')
rows=[]
for row in summary['whole_build']['binaries']:
 need(runtime.pin(row['path'])==row,'Actual current binary hash');runtime.pe32(row['path']);rows.append({**row,'name':Path(row['path']).name})
need(next(x for x in rows if x['name']=='qagamex86.dll')['sha256']=='b0fc74e02ff33a5c3a689328957664a35f5934c2e3df7ea51757fd05627a9f3a','Accepted new GAME')
private=R/'build/native-campaign-runtime/e0071';private.mkdir(parents=True,exist_ok=True)
manifest=private/'current-build.json'
data={'schema':1,'status':'passed','source_HEAD':git('rev-parse','HEAD'),'production_src_tree':SRC,'binaries':rows,'build_proof':runtime.pin(R/'docs/optimization/native-game-runtime/evidence/iteration-0068/build-summary.json')}
if manifest.exists():need(runtime.load(manifest)==data,'Stable private current-build manifest')
else:manifest.write_text(json.dumps(data,indent=2)+'\n')
m_path=T/'build/native-campaign-runtime/window-capture-candidate/manifest.json';m=runtime.load(m_path)
tg=lambda *args:subprocess.check_output(['git',*args],cwd=T,text=True).strip()
need(m['base_head']=='ae049ddaeda25079b37085de655cd2eaf5af64fd'and m['base_src_tree']=='0fe962e5eb7495f8727f177ddc42b0a228895658','Agreed engine derivation base')
need(tg('branch','--show-current')==m['branch']=='test/native-window-mouse-capture','Own unmerged test branch')
need(tg('diff','--name-only',m['base_head'],'--','src').splitlines()==['src/win32/win_input.c']and not tg('ls-files','--others','--exclude-standard','--','src'),'Only approved engine input patch')
need(m['compile_macro']=='CODPORT_TEST_MOUSE_CAPTURE'and m['existing_inputs_unchanged']is True,'Approved guarded capture derivative')
for key in ('candidate','changed_source','source_patch','map'):need(runtime.pin(m[key]['path'])==m[key],'Pinned engine derivative '+key)
need(m['candidate']['sha256']=='e406fbfce5e443ce97fb9f527bcc84119712158f600d3ed95c9b95a860c8b7f7','Existing engine immutable')
changed=git('diff','--name-only',m['base_src_tree'],SRC).splitlines()
expected={'game/cod1_gsc/'+name for name in ('gsc_declaration_namespace.h','gsc_fixture.c','gsc_session.c','gsc_session_animation_namespace.inc','gsc_session_modules.inc','gsc_vm_anim_owner.inc','gsc_vm_animation_namespace.inc')}
need(set(changed)==expected,'Exact private GAME-only source difference, no engine/client ABI source change')
args=argparse.Namespace(experiment='E0071',case='port',capture_crash=False,record_events=False,test_mouse_controls=True,test_mouse_preset='basic',steam_dir=None,mesa_manifest=R/'build/native-campaign-runtime/dependencies/mesa-26.3.1-msvc/mesa-wgl-x86-manifest.json',mesa_extension_max_year=2005,menu=True,map='training',seconds=2700 if a.accepted_client else 3600,out=a.out,build_manifest=manifest,assets_manifest=R/'docs/optimization/native-game-runtime/evidence/iteration-0049/map-process-report.json')
plan=runtime.make_plan(args)
row={**m['candidate'],'name':'WolfSP.exe'}
for field in ('runtime_inputs','staging_inputs'):plan[field]=[row if old['name']=='WolfSP.exe'else old for old in plan[field]]
plan['diagnostic_engine']={'manifest':runtime.pin(m_path),'derivation':m,'production_acceptance':False,'integration':False,'source_compatibility':{'current_src_tree':SRC,'engine_base_src_tree':m['base_src_tree'],'changed_files':changed,'only_GAME_private':True}}
plan['diagnostic_launcher']=runtime.pin(__file__)
if a.accepted_client:
 old_path=R/'build/native-game-runtime/iteration-0048/build-manifest.json';old=runtime.load(old_path)
 need(old['status']=='passed'and old['production_src_tree']==m['base_src_tree'],'Actual previously accepted client build')
 replacements={x['name']:x for x in old['binaries']if x['name']in('cgamex86.dll','uix86.dll')}
 expected={'cgamex86.dll':'efd5312a7020eddb4ebf38da11c2758fcaae379c8f0d9a27c0609a9915857263','uix86.dll':'5f3086e16ea0f8ce9372a0245938ade1e57ad79f55bda010e12ea448c8365b22'}
 for name,x in replacements.items():need(runtime.pin(x['path'])=={k:x[k]for k in('path','bytes','sha256')}and x['sha256']==expected[name],'Immutable accepted client '+name)
 need(set(replacements)==set(expected),'Exactly two accepted client replacements')
 for field in ('runtime_inputs','staging_inputs'):plan[field]=[replacements.get(x['name'],x)for x in plan[field]]
 plan['diagnostic_client_modules']={'manifest':runtime.pin(old_path),'source_tree':m['base_src_tree'],'modules':list(replacements.values()),'purpose':'One bounded menu-input compatibility control; current GAME/source9de retained','production_acceptance':False}
for key,value in (('in_testWindowCapture','1'),('developer','1')):plan['settings'][key]=value;plan['command'].extend(['+set',key,value])
need(plan['settings']['sv_fps']=='20'and len(subprocess.list2cmdline(plan['command'][1:]).encode('mbcs'))<1024,'Simulation rate and bounded command')
if a.go:runtime.run(plan)
else:print(json.dumps(plan,indent=2))
