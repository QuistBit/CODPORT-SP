"""Clone only the cached Sample project; never edit/rebuild cached dependencies."""
import datetime, difflib, hashlib, json, os, shutil, subprocess
from pathlib import Path
import xml.etree.ElementTree as ET
OUT=Path(__file__).resolve().parent
DEP=OUT.parent
SOURCE=DEP/'source/freerdp-3.34.1'
ORIGINAL=SOURCE/'client/Sample/tf_freerdp.c'
PROJECT=DEP/'rdpbuild/client/Sample/sfreerdp.vcxproj'
MSBUILD=Path('C:/Program Files/Microsoft Visual Studio/18/Community/MSBuild/Current/Bin/MSBuild.exe')
NS='http://schemas.microsoft.com/developer/msbuild/2003'
ET.register_namespace('',NS)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
 p=Path(p).resolve();return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def pins(paths):return [pin(p) for p in sorted(set(paths))]
def save(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def main():
 assert sha(DEP/'stage-bootstrap2/codport-rdp-probe.exe')=='65f7f6ee00fd7bd2586d62ebef76c58a068512e705b10859a939269a68a8d904'
 original=ORIGINAL.read_bytes()
 newline='\r\n' if original.count(b'\n')==original.count(b'\r\n') else '\n'
 text=original.decode('utf-8').replace('\r\n','\n').replace('\n','\r\n')
 old='#include "tf_freerdp.h"\r\n';assert text.count(old)==1
 text=text.replace(old,old+'#include "codport_session_limit_env.h"\r\n\r\nstatic unsigned probeSessionSeconds = CODPORT_SESSION_DEFAULT;\r\n')
 old='\t\tif (GetTickCount64() - probeStart >= 180000)';assert text.count(old)==1
 text=text.replace(old,'\t\tif (GetTickCount64() - probeStart >= (UINT64)probeSessionSeconds * 1000U)')
 old='\t\t\tfprintf(stderr, "CODPORT_RDP_LIMIT 180 seconds\\n");';assert text.count(old)==1
 text=text.replace(old,'\t\t\tfprintf(stderr, "CODPORT_RDP_LIMIT %u seconds\\n", probeSessionSeconds);')
 old='int main(int argc, char* argv[])\r\n{\r\n\tint rc = -1;';assert text.count(old)==1
 text=text.replace(old,old+'\r\n\tint probeSessionDefault = 0;\r\n\t/* Refuse before context/config/argument parsing, secret input or Winsock. */\r\n\tif (!codport_read_session_limit(&probeSessionSeconds, &probeSessionDefault))\r\n\t{\r\n\t\tfprintf(stderr, "CODPORT_RDP_SESSION_LIMIT_INVALID\\n");\r\n\t\treturn 64;\r\n\t}\r\n\tfprintf(stderr, "CODPORT_RDP_SESSION_LIMIT seconds=%u default=%d\\n",\r\n\t        probeSessionSeconds, probeSessionDefault);')
 text=text.replace('\r\n',newline)
 target=OUT/'sample/tf_freerdp.c';target.write_bytes(text.encode('utf-8'))
 for name in ['tf_freerdp.h','tf_channels.h']:
  shutil.copyfile(SOURCE/'client/Sample'/name,OUT/'sample'/name)
 patch=''.join(difflib.unified_diff(original.decode('utf-8').splitlines(True),text.splitlines(True),fromfile='accepted/client/Sample/tf_freerdp.c',tofile='session-lifetime-1/sample/tf_freerdp.c'))
 (OUT/'sample.patch').write_text(patch,encoding='utf-8',newline='')
 tree=ET.parse(PROJECT);root=tree.getroot()
 for parent in root.iter():
  for node in list(parent):
   tag=node.tag.rsplit('}',1)[-1]
   if tag=='ProjectReference':parent.remove(node)
   elif tag=='PostBuildEvent':parent.remove(node)
   elif tag=='ClCompile' and node.get('Include','').lower().endswith('tf_freerdp.c'):
    node.set('Include',str(target))
   elif tag in ['OutDir','IntDir','TargetName']:
    node.text={'OutDir':str(OUT/'bin')+'\\','IntDir':str(OUT/'obj')+'\\','TargetName':'codport-rdp-probe'}[tag]
   elif tag in ['ImportLibrary','ProgramDataBaseFile']:
    node.text=str(OUT/'bin'/('codport-rdp-probe.lib' if tag=='ImportLibrary' else 'codport-rdp-probe.pdb'))
   elif tag=='AdditionalDependencies' and node.text:
    node.text=';'.join(str((PROJECT.parent/part.replace('\\','/')).resolve()) if part.startswith('..\\') else part for part in node.text.split(';'))
 privateProject=OUT/'sfreerdp-session-lifetime.vcxproj';tree.write(privateProject,encoding='utf-8',xml_declaration=True)
 # Pin all cached source headers, Sample sources/configuration, cached linkable libraries,
 # accepted staged payload and tools; no old build target is writable from this project.
 tracked=[PROJECT,DEP/'rdpbuild/CMakeCache.txt',MSBUILD]
 tracked += list((DEP/'stage-bootstrap2').glob('*'))
 tracked += [p for p in SOURCE.rglob('*') if p.is_file() and p.suffix.lower() in ['.h','.in']]
 tracked += [p for p in (SOURCE/'client/Sample').glob('*') if p.is_file()]
 tracked += [p for p in (DEP/'rdpbuild').rglob('*') if p.is_file() and (p.suffix.lower()=='.lib' or (p.suffix.lower()=='.h' and 'Debug' not in p.parts))]
 tracked += [p for p in (DEP/'vcpkg_installed/x64-windows/lib').glob('*.lib')]
 tracked += [p for p in (DEP/'vcpkg_installed/x64-windows/include').rglob('*') if p.is_file()]
 before=pins([p for p in tracked if p.is_file()]);save(OUT/'inputs-before.json',before)
 cmd=[str(MSBUILD),str(privateProject),'/t:Build','/p:Configuration=Release','/p:Platform=x64','/p:BuildProjectReferences=false','/p:TargetName=codport-rdp-probe','/p:OutDir='+str(OUT/'bin')+'\\','/p:IntDir='+str(OUT/'obj')+'\\','/m:1','/nologo','/verbosity:minimal']
 save(OUT/'command.json',{'argv':cmd,'cwd':str(OUT),'project_derivation':'Cached generated Sample config; only patched tf_freerdp source, absolute cached library paths, removed ProjectReferences/PostBuild copy, private outputs. No configure/dependency rebuild.'})
 with (OUT/'build.log').open('wb') as log:
  rc=subprocess.run(cmd,cwd=OUT,stdout=log,stderr=subprocess.STDOUT).returncode
 after=pins([p for p in tracked if p.is_file()]);save(OUT/'inputs-after.json',after)
 report={'schema':1,'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'passed' if rc==0 and before==after else 'failed','build_returncode':rc,'existing_inputs_unchanged':before==after,'source':pin(target),'source_patch':pin(OUT/'sample.patch'),'original_source':pin(ORIGINAL),'original_project':pin(PROJECT),'private_project':pin(privateProject),'command':cmd,'script':pin(__file__),'session_lifetime':{'kind':'environment','name':'CODPORT_RDP_SESSION_SECONDS','minimum':60,'maximum':7200,'default':180},'parser_headers':[pin(OUT/'sample'/n) for n in ['codport_session_limit.h','codport_session_limit_env.h']],'old_input_count':len(before),'inputs_before':pin(OUT/'inputs-before.json'),'inputs_after':pin(OUT/'inputs-after.json'),'game_launches':False,'rdp_sessions':False,'credentials_read':False}
 if rc==0:
  built=OUT/'bin/codport-rdp-probe.exe';assert built.is_file()
  stage=DEP/'stage-session-lifetime-1';stage.mkdir(exist_ok=False)
  shutil.copyfile(built,stage/'codport-rdp-probe.exe')
  for n in ['libcrypto-3-x64.dll','libssl-3-x64.dll']:shutil.copyfile(DEP/'stage-bootstrap2'/n,stage/n)
  report['client']=pin(stage/'codport-rdp-probe.exe');report['stage_files']=pins(list(stage.iterdir()))
  report['dll_dirs']=[str(stage)]
 save(OUT/'manifest.json',report)
 assert rc==0,f'Sample build failed rc={rc}'
 assert before==after,'Cached inputs changed'
 print(json.dumps({k:report[k] for k in ['status','client','session_lifetime','existing_inputs_unchanged','old_input_count']},indent=2),flush=True)
if __name__=='__main__':main()
