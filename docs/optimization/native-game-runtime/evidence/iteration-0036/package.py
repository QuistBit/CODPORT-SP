"""Package the accepted E0038 test build only after root GO + publication.

Usage: python -B package.py <published SOURCE_SHA> --probe-report PATH
       [--first-refusal "reviewed metadata summary"] [--include-cfg]
No output is written before clean published-source/build/decision/probe checks.
No server, firewall, HTTP upload or Git mutation is performed.
"""
import argparse,hashlib,json,re,struct,subprocess,zipfile
from pathlib import Path

REPO=Path(r'C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime')
OUTPUTS=Path(r'C:\Users\Administrator\Documents\Codex\2026-12-02\new-chat\outputs')
EVIDENCE=REPO/'docs/optimization/native-game-runtime/evidence/iteration-0036'
PARENT='6b1260f143ccb06b11f480124fbde7e5b94a4ed9'
CONTROL_SRC='5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a'
CANDIDATE_SRC='5bb7b8dfe6028421ce9cb716b87eb7c968baf131'
ENGINE_PROBE_SHA='aaefc5c664582f00ec45a274bbf694e73d73eb4d925a4e2fac20c1b9d14ea75e'
NAME='CODPORT-SP-native-game-runtime-E0038-windows-x86.zip'
MODULES={'WolfSP.exe','qagamex86.dll','cgamex86.dll','uix86.dll'}
OWNED={'src/game/g_cod1_actor_module_name.h','src/game/gsc_host/g_cod1_actor_bootstrap_host.inc',
       'src/game/gsc_host/g_cod1_actor_aitype_resources.inc','src/game/gsc_host/g_cod1_actor_entity_hooks.inc',
       'src/game/gsc_host/g_cod1_actor_bsp_construction.inc'}
CONFIG={'tools/build_windows.ps1','tools/windows-x86.json','tools/windows-headers.json'}

def need(ok,message):
 if not ok:raise ValueError(message)
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def pin(path):
 p=Path(path).resolve();return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def load(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def git(*args):return subprocess.check_output(['git',*args],cwd=REPO,text=True).strip()
def blob(commit,relative):return subprocess.check_output(['git','show',commit+':'+relative],cwd=REPO)
def published(path,commit):
 p=Path(path).resolve();need(p.is_relative_to(REPO),'Receipt must be in the published repository')
 rel=p.relative_to(REPO).as_posix();need(p.read_bytes()==blob(commit,rel),'Published receipt bytes differ: '+rel);return pin(p)
def pe32(path):
 b=Path(path).read_bytes();need(b[:2]==b'MZ'and len(b)>64,'Native output MZ')
 p=struct.unpack_from('<I',b,60)[0]
 need(p+26<=len(b)and b[p:p+4]==b'PE\0\0'and struct.unpack_from('<H',b,p+4)[0]==332 and struct.unpack_from('<H',b,p+24)[0]==267,'Native output must be x86 PE32')

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('source_commit',help='full published own-branch source SHA')
 parser.add_argument('--probe-report',required=True,type=Path,help='completed E0038 raw Burnville probe report')
 parser.add_argument('--first-refusal',default='Not supplied; raw execution is not source-qualified startup acceptance.',
                     help='short root-reviewed diagnostic metadata only, never original script text')
 parser.add_argument('--include-cfg',action='store_true',help='include the test-owned exact general Burnville CFG')
 a=parser.parse_args();commit=a.source_commit;probe_path=a.probe_report.resolve()
 need(re.fullmatch('[0-9a-f]{40}',commit),'Full published SOURCE_SHA required')
 need(git('branch','--show-current')=='optimization/native-game-runtime','Own branch required')
 need(git('rev-parse','HEAD')==git('rev-parse','refs/remotes/origin/optimization/native-game-runtime')==commit,'SOURCE_SHA is not the published own branch HEAD')
 need(not git('status','--porcelain=v1'),'Preserve unknown/local changes; package only a clean published checkout')
 need(git('rev-parse','HEAD:src')==CANDIDATE_SRC,'Published source-tree does not match the actual accepted candidate')
 need(set(git('diff-tree','--no-commit-id','--name-only','-r',PARENT,commit,'--','src').splitlines())==OWNED,'Published production inventory differs')
 need(len(a.first_refusal)<=500 and not any(ord(c)<32 for c in a.first_refusal),'Short reviewed refusal metadata only')
 target=OUTPUTS/NAME;sidecar=target.with_suffix('.json')
 need(not target.exists()and not sidecar.exists(),'Preserve existing delivery archive/receipt')

 build_path=EVIDENCE/'build-manifest-v2.json';validation_path=EVIDENCE/'validation-summary.json';decision_path=EVIDENCE/'decision.json'
 build,validation,decision=map(load,(build_path,validation_path,decision_path))
 accepted=validation.get('decision','')
 need(validation.get('status')=='passed'and(accepted=='ACCEPTED'or accepted.startswith('ACCEPTED_'))and decision.get('decision')==accepted,'Final accepted production decision required')
 need(validation.get('production_changed')is True and validation.get('production_src_tree')==CANDIDATE_SRC,'Accepted source identity changed')
 need(validation.get('production_speed_claim',False)is False,'No new production speed claim is accepted for E0038')
 for key in('full_game_tick_acceptance','full_tick_claim','full_campaign_acceptance','full_campaign_claim'):
  need(validation.get(key,False)is False,'E0038 package must not acquire a full-game claim')
 need(build.get('status')=='passed'and build.get('source_parent')==PARENT and build.get('control_src_tree')==CONTROL_SRC and build.get('production_src_tree')==CANDIDATE_SRC,'Fresh full build/source did not pass')
 need(build.get('production_changed')is True and set(build.get('changed_production_files',[]))==OWNED,'Fresh full build must be the five-file case correction')
 need(build.get('archive_basename')==NAME and build.get('production_speed_claim',False)is False,'Full-build artifact role/name changed')
 receipt_pins=[published(p,commit)for p in(build_path,validation_path,decision_path)]
 candidate_descriptor=build['candidate_source_receipt'];candidate_path=Path(candidate_descriptor['path']).resolve()
 need(pin(candidate_path)==candidate_descriptor,'Candidate source receipt changed')
 candidate=load(candidate_path);need(candidate['candidate_src_tree']==CANDIDATE_SRC and candidate['source_parent']==PARENT,'Refrozen candidate identity')
 receipt_pins.append(published(candidate_path,commit))

 before={row['path']:row for row in build['production_inputs']};copied={row['path']:row for row in build['copied_production_inputs']}
 need(set(before)==set(copied)==OWNED,'Five actual compiled private inputs required')
 source_proof=[]
 for rel in sorted(OWNED):
  compiled=Path(copied[rel]['copied_path']);current=REPO/rel;raw=compiled.read_bytes();git_bytes=blob(commit,rel)
  need(sha(compiled)==before[rel]['sha256']==copied[rel]['sha256']==copied[rel]['copied_sha256'],'Copied compiler bytes changed: '+rel)
  need(raw.replace(b'\r\n',b'\n')==current.read_bytes().replace(b'\r\n',b'\n')==git_bytes,'Published/current/actual-compiler source mismatch: '+rel)
  source_proof.append({'path':rel,'compiled_raw_sha256':sha(compiled),'current_raw_sha256':sha(current),'published_LF_sha256':hashlib.sha256(git_bytes).hexdigest(),'normalization':'CRLF->LF only, exact text equality'})
 need({row['path']for row in build['configuration']}==CONFIG,'Exact original build recipe/configuration pins required')
 for row in build['configuration']:need(sha(REPO/row['path'])==row['sha256'],'Build configuration changed')
 deps=build['actual_compiler_dependencies'];need(deps['critical_GAME_inputs_verified']==5,'Five actual GAME Include bindings required')
 covered=set()
 for row in deps['records']:
  critical=row['owned_private_Include_bindings']
  if not critical:continue
  need(sha(row['path'])==row['sha256']and sha(row['Source'])==row['Source_sha256'],'Actual compiler dependency/Source changed')
  for item in critical:
   need(sha(item['actual_Include'])==item['sha256']==before[item['path']]['sha256'],'Critical emitted compiler Include changed')
   if row['target']=='game':covered.add(item['path'])
 need(covered==OWNED,'Critical GAME compiler source closure incomplete')
 binaries=build['binaries'];need(len(binaries)==4 and {row['name']for row in binaries}==MODULES,'Four fresh modules required')
 by_name={row['name']:row for row in binaries};payload=[]
 for name in sorted(MODULES):
  row=by_name[name];path=Path(row['path']).resolve();need(path.stat().st_size==row['bytes']and sha(path)==row['sha256'],'Module changed: '+name);pe32(path);payload.append((path,'bin/'+name))

 probe=load(probe_path)
 need(probe.get('status')=='EXECUTED'and probe.get('post_input_verification')is True and probe.get('production_src_tree')==CANDIDATE_SRC,'Completed unchanged-input raw probe required')
 process=probe['process'];need(process['exit_code']==0 and process['timed_out']is False and process['reaped']is True,'Bounded probe did not exit/reap normally')
 runtime={Path(row['path']).name:row for row in probe['runtime']}
 need(set(runtime)=={'WolfSP.exe','qagamex86.dll'}and runtime['WolfSP.exe']['sha256']==ENGINE_PROBE_SHA and runtime['qagamex86.dll']['sha256']==by_name['qagamex86.dll']['sha256'],'Probe runtime must bind E29 ENGINE + this exact fresh GAME')
 need(probe['map']=='burnville'and probe['root_script']=='maps/burnville.gsc','General single-map scope changed')
 for key in('startup_acceptance','full_campaign_acceptance','full_game_tick_acceptance','graph_completion_claim','ASan_graph_acceptance'):
  need(probe.get(key)is False,'Raw probe must not infer whole-game acceptance')
 config_text=probe['config']['text'];lines=config_text.splitlines()
 need(lines.count('spmap burnville')==1 and sum(line.startswith('spmap ')for line in lines)==1 and lines[-1]=='quit'
      and not any('cod1_graph' in line or 'ngr_observer' in line for line in lines),'Only general bounded Burnville commands permitted')
 need(probe['general_settings']['values'].get('sv_fps')=='20','Preserve 20 Hz profile')
 probe_pin=pin(probe_path)
 if probe_path.is_relative_to(REPO)and not probe_path.is_relative_to(REPO/'build'):receipt_pins.append(published(probe_path,commit))
 safe_probe={'status':probe['status'],'probe_report':probe_pin,'source_qualified_first_refusal_metadata':a.first_refusal,
             'map':'burnville','root_script':'maps/burnville.gsc','post_input_verification':True,
             'process':{k:process[k]for k in('exit_code','timed_out','reaped','stop_reason','wall_seconds','cpu_seconds','user_cpu_seconds','kernel_cpu_seconds','peak_working_set_bytes','peak_pagefile_bytes')},
             'test_command_markers':probe['test_command_markers'],'probe_ENGINE_SHA256':ENGINE_PROBE_SHA,
             'probe_GAME_SHA256':by_name['qagamex86.dll']['sha256'],'probe_uses_fresh_packaged_ENGINE':ENGINE_PROBE_SHA==by_name['WolfSP.exe']['sha256'],
             'startup_acceptance':False,'full_campaign_acceptance':False,'full_game_tick_acceptance':False,
             'raw_console_included':False,'raw_console_requires_original_snippet_review':True}
 info={'schema':1,'experiment':'E0038','source_commit':commit,'production_src_tree':CANDIDATE_SRC,'decision':accepted,
       'artifact_role':'Fresh four-module Windows x86 test build for general server actor-module case correction',
       'production_speed_claim':False,'full_game_tick_acceptance':False,'full_campaign_acceptance':False,
       'fresh_binary_gameplay_acceptance':False,'source_parent':PARENT,'control_src_tree':CONTROL_SRC,
       'modules':[{'name':row['name'],'bytes':row['bytes'],'sha256':row['sha256'],'machine':332}for row in binaries],
       'build_configuration':build['configuration'],'build_manifest':pin(build_path),'acceptance_receipts':receipt_pins,
       'source_transport_proof':source_proof,'toolchain':build['toolchain'],'bounded_probe':safe_probe,
       'general_profile_settings':probe['general_settings']['values'],
       'script_VM_selection':{'vm_game':'0 means native GAME DLL','g_cod1GscStackVm':'general probe does not override it; source default is 0 (legacy)','manual_probe_parameters':'+set sv_fps 20 +set vm_game 0 +set g_cod1GscStackVm 0'},
       'commercial_assets_included':False,'OpenAL_included':False,'system_DLLs_included':False,
       'package_script':pin(__file__),'optional_test_CFG_included':a.include_cfg}
 readme=f'''CODPORT-SP E0038 — Windows x86 test build

SOURCE_SHA: {commit}
Production src-tree: {CANDIDATE_SRC}
Decision: {accepted}

General server actor-module case correction. Original mixed-case stock BAR
class names resolve to canonical VFS module identity. Raw class/declaration
snapshots, owner/current/callback guards and module capacity remain separate.
No original GSC/assets, client/shared interfaces or Pathfinder edits are included.

Four fresh modules passed compilation. Functional/source/protocol acceptance
is recorded at docs/optimization/native-game-runtime/evidence/iteration-0036
at SOURCE_SHA. BUILD_INFO.json pins all four modules, recipe and source proof.
This is a test build, not a release or a claim that the campaign/player/full
active GAME tick is complete. There is no new FPS/2ms/performance claim.

Bounded general Burnville probe used the accepted E29 ENGINE with this exact
new GAME DLL, not necessarily the newly compiled packaged ENGINE. It exited
and reaped normally; raw execution is distinct from full startup acceptance.
Root-reviewed first-refusal metadata: {a.first_refusal}
Full gameplay, ASan graph and campaign/player lifecycle remain separate gates.

Simulation remains 50ms / 20Hz. Native DLL selection: +set vm_game 0.
General probe script-VM default: g_cod1GscStackVm 0 (legacy).
The existing +set g_cod1GscStackVm 1 selects Stack VM; it is not silently
substituted for the recorded general-probe configuration.

Provide an unchanged original Call of Duty installation separately. No Main,
PK3/BSP/GSC/model/animation data, OpenAL or system DLLs are bundled. A graphical
launch may need a separately provided 32-bit soft_oal.dll; the recorded dedicated
probe copied no audio/runtime dependency. Do not copy system DLLs from this zip.

For source-qualified bounded 60s reproduction, use the repository's
tools/tests/run_actor_module_engine_probe.py with its published receipts.
Typical parameters: --original-game "C:\\Program Files (x86)\\Steam\\steamapps\\common\\Call of Duty"
--game-dll <freshGameDLL> --build-manifest <build-manifest-v2.json> --output <NEW> --timeout 60
No HTTP/firewall/server operation is part of packaging.

Required gameplay checks: existing lowercase inputs, mixed-case original BAR
inputs, raw class mutation/refusal, hooks/reentry/deletion/reset/slot reuse,
campaign transitions and save/restore, with original resources and unchanged
actor cadence. Whole-game conclusions require those actual checks.
'''
 target_members={name for _,name in payload}|{'SOURCE_SHA','BUILD_INFO.json','README-ru.txt'}
 if a.include_cfg:target_members.add('profile/main/ngr_e0038_general.cfg')
 OUTPUTS.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
  for path,name in payload:z.write(path,name)
  z.writestr('SOURCE_SHA',commit+'\n');z.writestr('BUILD_INFO.json',json.dumps(info,indent=2)+'\n');z.writestr('README-ru.txt',readme)
  if a.include_cfg:z.writestr('profile/main/ngr_e0038_general.cfg',config_text)
 with zipfile.ZipFile(target)as z:
  need(z.testzip()is None and len(z.namelist())==len(target_members)and set(z.namelist())==target_members,'Exact package allowlist/CRC mismatch')
  need(z.read('SOURCE_SHA').decode().strip()==commit and json.loads(z.read('BUILD_INFO.json'))==info,'Archived source/build receipt mismatch')
  need(z.read('README-ru.txt').decode()==readme,'Archived README mismatch')
  for path,name in payload:need(hashlib.sha256(z.read(name)).hexdigest()==sha(path),'Archived module SHA mismatch')
  if a.include_cfg:need(z.read('profile/main/ngr_e0038_general.cfg').decode()==config_text,'Archived CFG changed')
 need(not git('status','--porcelain=v1')and git('rev-parse','HEAD')==commit,'Published checkout changed during packaging')
 receipt={'archive':str(target),'bytes':target.stat().st_size,'sha256':sha(target),'source_commit':commit,'production_src_tree':CANDIDATE_SRC,
          'verified_files':len(target_members),'decision':accepted,'production_speed_claim':False,'full_game_tick_acceptance':False,
          'full_campaign_acceptance':False,'module_hashes':info['modules'],'build_manifest':pin(build_path),'validation_summary':pin(validation_path),
          'probe_report':probe_pin,'package_script':pin(__file__),'commercial_resources_included':False,'OpenAL_included':False}
 with sidecar.open('x',encoding='utf-8')as handle:handle.write(json.dumps(receipt,indent=2)+'\n')
 print(json.dumps(receipt,indent=2))
if __name__=='__main__':main()
