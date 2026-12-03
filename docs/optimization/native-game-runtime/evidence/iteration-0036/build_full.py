"""E0038 fresh Windows x86 four-module build, infrastructure retry v2.

Execute only after root GO. V1 failed before any compiler because inherited
PSModulePath prevented host Utility autoload. Exact v1 helper/wrapper are kept.

Usage from plain Python, not an inherited vcvars shell:
  python -B build_full.py <root-provided candidate src-tree SHA>
Source verification uses a private Git index and the refrozen source receipt.
No previous Look substitutions or stale candidate SHA are assumed.
"""
import argparse,hashlib,json,os,re,struct,subprocess,sys
from pathlib import Path

REPO=Path(r'C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime')
SCRATCH=Path(__file__).resolve().parent
BASE=REPO/'build/native-game-runtime/iteration-0036'
WINDOWS=BASE/'windows-x86-v2'
EVIDENCE=REPO/'docs/optimization/native-game-runtime/evidence/iteration-0036'
PARENT='6b1260f143ccb06b11f480124fbde7e5b94a4ed9'
CONTROL_SRC='5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a'
OWNED=(
 'src/game/g_cod1_actor_module_name.h',
 'src/game/gsc_host/g_cod1_actor_bootstrap_host.inc',
 'src/game/gsc_host/g_cod1_actor_aitype_resources.inc',
 'src/game/gsc_host/g_cod1_actor_entity_hooks.inc',
 'src/game/gsc_host/g_cod1_actor_bsp_construction.inc',
)
CONFIG=('tools/build_windows.ps1','tools/windows-x86.json','tools/windows-headers.json')
MODULES=('WolfSP.exe','qagamex86.dll','cgamex86.dll','uix86.dll')
sys.path.insert(0,str(REPO/'tools/tests'))
from run_native_game_runtime import measure,windows_api

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
def record(path):
 p=Path(path).resolve();return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def git(*args,environment=None):return subprocess.check_output(['git',*args],cwd=REPO,env=environment).decode().strip()
def key(path):return os.path.normcase(os.path.abspath(os.fspath(path)))
def load(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def source_tree(receipt_path,expected_src):
 need(git('rev-parse','HEAD')==PARENT,'Accepted parent HEAD changed')
 need(git('rev-parse','HEAD:src')==CONTROL_SRC,'Parent source is not the accepted control')
 receipt=load(receipt_path)
 need(receipt['source_parent']==PARENT and receipt['parent_src_tree']==CONTROL_SRC,'Candidate receipt parent')
 need(receipt['production_changed']is True and receipt['candidate_src_tree']==expected_src,'Refrozen candidate receipt/tree')
 need(len(receipt['source_paths'])==5 and set(receipt['source_paths'])==set(OWNED),'Exact five-path candidate inventory')
 rows={x['file']:x for x in receipt['files']};need(set(rows)==set(OWNED),'Exact receipt raw/Git file pins')
 changed=set(git('diff','--name-only','HEAD','--','src').splitlines())
 untracked=set(git('ls-files','--others','--exclude-standard','--','src').splitlines())
 need(changed|untracked==set(OWNED),'Only five declared tracked/untracked production paths may differ')
 environment=os.environ.copy();environment['GIT_INDEX_FILE']=str(SCRATCH/'candidate-fullbuild-v2.index')
 git('read-tree',PARENT,environment=environment)
 before=[]
 for name in OWNED:
  path=REPO/name;raw=path.read_bytes();row=rows[name]
  need(len(raw)==row['raw_bytes']and sha(path)==row['raw_sha256'],'Refrozen raw file changed: '+name)
  blob=git('hash-object','-w','--path',name,name,environment=environment)
  actual_git=subprocess.check_output(['git','cat-file','blob',blob],cwd=REPO)
  need(raw.replace(b'\r\n',b'\n')==actual_git,'Only CRLF->LF transport normalization allowed: '+name)
  need(blob==row['Git_blob']and hashlib.sha256(actual_git).hexdigest()==row['Git_LF_sha256'],'Refrozen Git file changed: '+name)
  git('update-index','--add','--cacheinfo','100644,'+blob+','+name,environment=environment)
  before.append({'path':name,'bytes':len(raw),'sha256':row['raw_sha256'],'Git_blob':blob,'Git_LF_sha256':row['Git_LF_sha256']})
 tree=git('write-tree',environment=environment);src=git('rev-parse',tree+':src')
 need(src==expected_src and src!=CONTROL_SRC,'Root-provided candidate source differs from actual bytes')
 need(tree==receipt['candidate_full_tree_source_only'],'Independent private source-only root tree mismatch')
 # These private files must never be replaced by the historical header recipe.
 header_sets=load(REPO/'tools/windows-headers.json')
 need(not any(set(group)&set(OWNED)for group in header_sets.values()),'Owned private file appears in historical override recipe')
 return tree,src,before

def pe32(path):
 b=Path(path).read_bytes();need(b[:2]==b'MZ'and len(b)>64,'Native output MZ')
 p=struct.unpack_from('<I',b,60)[0]
 need(p+26<=len(b)and b[p:p+4]==b'PE\0\0'and struct.unpack_from('<H',b,p+4)[0]==0x14c and struct.unpack_from('<H',b,p+24)[0]==0x10b,'Actual x86 PE32 output')
 return {'machine':332,'optional_magic':267}

def dependencies(copied):
 expected={key(x['copied_path']):x for x in copied};seen=set();rows=[];targets={}
 for path in sorted((WINDOWS/'obj').glob('*/dependencies/*.json')):
  target=path.parent.parent.name;data=load(path).get('Data',{});source=data.get('Source');includes=data.get('Includes')
  need(isinstance(source,str)and Path(source).is_file(),'Actual compiler Source file missing: '+str(path))
  need(isinstance(includes,list)and all(isinstance(x,str)and Path(x).is_file()for x in includes),'Actual compiler Includes missing/malformed: '+str(path))
  hits=sorted(set(map(key,includes))&set(expected));critical=[]
  for item in hits:
   pin=expected[item];need(sha(pin['copied_path'])==pin['sha256'],'Actual copied compiler input hash mismatch')
   critical.append({'path':pin['path'],'actual_Include':pin['copied_path'],'sha256':pin['sha256']})
   if target=='game':seen.add(item)
  row={**record(path),'target':target,'Source':source,'Source_sha256':sha(source),'Includes_count':len(includes),'owned_private_Include_bindings':critical}
  # Retain exact critical-TU Includes, not a duplicated all-SDK payload archive.
  if critical:row['Includes']=includes
  rows.append(row);targets[target]=targets.get(target,0)+1
 need(seen==set(expected),'Actual GAME compiler Includes must cover all five private inputs')
 need(all(targets.get(x,0)>0 for x in('game','cgame','ui')),'Missing module compiler dependency captures')
 return {'records':rows,'per_target_dependency_count':targets,'critical_GAME_inputs_verified':len(seen),
         'limits':'Raw dependency JSON SHA/Source/Includes emitted by actual compiler. Critical private bytes are checked; historical shared-header generations follow pinned recipe, not a false postbuild compile-time hash of every overwritten header.'}

WRAPPER=r'''param([string]$TaskRepo,[string]$TaskBuild,[string]$TaskToolchain)
$ErrorActionPreference='Stop'
Set-StrictMode -Version 2
# Use this Windows PowerShell host's module, not inherited pwsh PSModulePath.
$utilityManifest=[IO.Path]::Combine($PSHOME,'Modules','Microsoft.PowerShell.Utility','Microsoft.PowerShell.Utility.psd1')
if(-not [IO.File]::Exists($utilityManifest)){throw "Missing host Utility manifest $utilityManifest"}
Import-Module -Name $utilityManifest -ErrorAction Stop
$hashCommand=Get-Command -Name Get-FileHash -ErrorAction Stop
if($hashCommand.ModuleName -cne 'Microsoft.PowerShell.Utility'){throw 'Unexpected Get-FileHash module'}
. (Join-Path $TaskRepo 'tools/build_windows.ps1')
Initialize-MsvcEnvironment
function Capture-E38Tools {
 $rows=@()
 foreach($tool in @('cl.exe','link.exe','lib.exe')) {
  $command=Get-Command -Name $tool -CommandType Application | Select-Object -First 1
  if(-not $command){throw "Missing compiler tool $tool"}
  $p=$command.Source;$f=Get-Item -LiteralPath $p
  $rows+=[ordered]@{name=$tool;path=$p;bytes=$f.Length;sha256=(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant();file_version=$f.VersionInfo.FileVersion}
 }
 return ,$rows
}
$before=Capture-E38Tools
$envWitness=@{}
foreach($name in @('INCLUDE','LIB','LIBPATH','VSCMD_ARG_TGT_ARCH','VSCMD_VER','VCToolsInstallDir','WindowsSdkDir','WindowsSDKVersion')) {
 $envWitness[$name]=[Environment]::GetEnvironmentVariable($name)
}
$utilityHost=[ordered]@{PSHOME=$PSHOME;PSEdition=$PSVersionTable.PSEdition;PSVersion=$PSVersionTable.PSVersion.ToString();manifest_path=$utilityManifest;manifest_sha256=(Get-FileHash -LiteralPath $utilityManifest -Algorithm SHA256).Hash.ToLowerInvariant();command_module_path=$hashCommand.Module.Path;command_module_version=$hashCommand.Module.Version.ToString()}
$receipt=@{status='running';tools_before=$before;environment=$envWitness;utility_host=$utilityHost;recipe='Unmodified Invoke-WindowsBuild from pinned tools/build_windows.ps1'}
$exitCode=0
try {
 Invoke-WindowsBuild -Root $TaskRepo -Build $TaskBuild
 $after=Capture-E38Tools
 if(($before|ConvertTo-Json -Depth 6 -Compress)-cne($after|ConvertTo-Json -Depth 6 -Compress)){throw 'Tool binaries changed during compilation'}
 $receipt['tools_after']=$after;$receipt['status']='passed'
} catch {
 $receipt['status']='failed';$receipt['error']=$_.Exception.Message;$exitCode=1
} finally {
 [IO.File]::WriteAllText($TaskToolchain,($receipt|ConvertTo-Json -Depth 8),(New-Object Text.UTF8Encoding($false)))
}
exit $exitCode
'''

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('candidate_src_tree',help='Full refrozen source-tree SHA independently supplied by root')
 parser.add_argument('--candidate-source',type=Path,default=EVIDENCE/'candidate-source.json')
 a=parser.parse_args();need(re.fullmatch('[0-9a-f]{40}',a.candidate_src_tree),'Full candidate source-tree SHA required')
 receipt_path=a.candidate_source.resolve();report_path=EVIDENCE/'build-manifest-v2.json'
 need(EVIDENCE.is_dir()and not report_path.exists()and not WINDOWS.exists(),'Preserve prior build receipts/outputs')
 tree,src,before=source_tree(receipt_path,a.candidate_src_tree)
 config=[{'path':x,**{k:v for k,v in record(REPO/x).items()if k!='path'}}for x in CONFIG]
 BASE.mkdir(parents=True,exist_ok=True)
 wrapper=SCRATCH/'fullbuild-wrapper-v2.ps1';need(not wrapper.exists(),'Preserve existing generated build wrapper')
 wrapper.write_text(WRAPPER,encoding='utf-8',newline='\n');toolchain_path=BASE/'fullbuild-toolchain-v2.json'
 need(not toolchain_path.exists(),'Preserve existing compiler identity receipt')
 command=['powershell.exe','-NoLogo','-NoProfile','-ExecutionPolicy','Bypass','-File',str(wrapper),'-TaskRepo',str(REPO),'-TaskBuild',str(WINDOWS),'-TaskToolchain',str(toolchain_path)]
 shared_index=REPO/'.git/index';index_before=sha(shared_index)if shared_index.is_file()else None
 report={'schema':1,'status':'running','source_parent':PARENT,'control_src_tree':CONTROL_SRC,'production_src_tree':src,'candidate_source_root_tree':tree,'production_changed':True,'production_speed_claim':False,'performance_claim':False,'candidate_source_receipt':record(receipt_path),'production_inputs':before,'changed_production_files':list(OWNED),'configuration':config,'command':command,'build_driver':record(__file__),'build_wrapper':record(wrapper),'actual_shared_index_modified_by_helper':False,'source_tree_method':'Private GIT_INDEX_FILE starts at accepted parent; exact five raw/Git-LF receipt files overlay only src','measurement_scope':'GetProcessTimes of PowerShell build supervisor only; excludes compiler/linker and vcvars child CPU. Wall covers whole build. Not server/tick CPU or a performance experiment.','archive_basename':'CODPORT-SP-native-game-runtime-E0038-windows-x86.zip','commercial_resources_in_archive':False,'full_campaign_acceptance':False,'full_game_tick_acceptance':False}
 report['build_attempt']=2
 report['prior_infrastructure_attempt']={'helper':record(SCRATCH/'build_full-v1.py'),'wrapper':record(SCRATCH/'fullbuild-wrapper-v1.ps1'),'report':record(EVIDENCE/'build-manifest.json'),'reason':'Get-FileHash unavailable before Invoke-WindowsBuild/any compiler; inherited pwsh PSModulePath, not GAME/source failure'}
 try:
  report['process']=measure(command,BASE,'fullbuild-v2',windows_api(),cwd=REPO)
  need(report['process']['exit_code']==0,'Fresh four-module build failed; retain original logs/receipt')
  need(source_tree(receipt_path,a.candidate_src_tree)==(tree,src,before),'Refrozen source changed during compilation')
  need(all(sha(REPO/x['path'])==x['sha256']for x in config),'Build configuration changed')
  copied=[]
  for row in before:
   path=WINDOWS/'obj/inputs'/row['path'];need(path.is_file()and sha(path)==row['sha256']==sha(REPO/row['path']),'Copied candidate private input changed: '+row['path'])
   copied.append({**row,'copied_path':str(path),'copied_sha256':sha(path)})
  report['copied_production_inputs']=copied;report['actual_compiler_dependencies']=dependencies(copied)
  tools=load(toolchain_path);need(tools['status']=='passed'and tools['tools_before']==tools['tools_after'],'Actual compiler/linker identity receipt')
  for item in tools['tools_before']:need(sha(item['path'])==item['sha256'],'Compiler tool changed after build')
  report['toolchain']={**record(toolchain_path),'identity':tools}
  report['binaries']=[{'name':name,**record(WINDOWS/'bin'/name),**pe32(WINDOWS/'bin'/name)}for name in MODULES]
  report['actual_response_files']=[record(p)for p in sorted((WINDOWS/'obj').glob('*/*.rsp'))]
  report['actual_compile_link_logs']=[record(p)for p in sorted((WINDOWS/'obj').glob('*/*.log'))]
  report['required_gameplay_checks']=['Original mixed-case stock BAR declarations map to canonical compiled module identity without changing raw classname/owner snapshots','Existing lowercase Training and other map program/resource bootstrap remain admitted under their prior profile','Deletion, reset, reentry, raw classname mutation and private-stage aliases retain refusal/identity fences','General Burnville bounded ENGINE probe records exact later preflight/refusal; no full campaign/player/graph/tick inference','Campaign transitions/save-restore and actual gameplay remain separately checked with original resources']
  report['gameplay_parameters']='+set dedicated 1 +set sv_fps 20 +set vm_game 0; explicit map/root/profile chosen before spmap; no Training-feature carryover'
  report['status']='passed'
 except BaseException as error:
  report.update(status='failed',error=type(error).__name__+': '+str(error));raise
 finally:
  report['shared_index_observation']={'before_sha256':index_before,'after_sha256':sha(shared_index)if shared_index.is_file()else None,'helper_index':str(SCRATCH/'candidate-fullbuild-v2.index'),'note':'Helper mutations address only private index; shared index may independently change through root publication staging.'}
  report_path.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
 print(json.dumps({'status':report['status'],'production_src_tree':src,'report':str(report_path)}))
if __name__=='__main__':main()
