import datetime,hashlib,json,re
from pathlib import Path
O=Path(__file__).resolve().parent
D=O.parent
def pin(p):
 p=Path(p).resolve();return {'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def libraries(path,working):
 result=[]
 for token in re.findall(r'"[^"\r\n]*"|\S+',path.read_text(encoding='utf-16')):
  token=token.strip('"')
  if token.startswith('/') or not token.lower().endswith('.lib'):continue
  if '\\' in token or '/' in token:
   p=Path(token)
   if not p.is_absolute():p=working/p
   token=str(p.resolve())
  result.append(token.lower())
 return result
def main():
 old=D/'rdpbuild/client/Sample/sfreerdp.dir/Release/sfreerdp.tlog/link.command.1.tlog'
 assert old.is_file()
 new=O/'obj/sfreerdp.tlog/link.command.1.tlog'
 a=libraries(old,D/'rdpbuild/client/Sample');b=libraries(new,O)
 assert a==b,(a,b)
 assert len(a)==32
 log=(O/'build.log').read_text(encoding='utf-8',errors='replace')
 warnings={k:len(re.findall(r'warning '+k+r'\b',log))for k in sorted(set(re.findall(r'warning (C\d+)',log)))}
 T=Path('C:/Program Files/Microsoft Visual Studio/18/Community/VC/Tools/MSVC/14.52.37025/bin/Hostx64/x64')
 r={'schema':1,'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'passed','manifest':pin(O/'manifest.json'),'actual_binary_offline_results':pin(O/'offline-client-results.json'),'native_parser_results':pin(O/'tests/parser-environment-results.json'),'native_parser_build':pin(O/'tests/parser-environment-build.json'),'tools':[pin(T/'cl.exe'),pin(T/'link.exe')],'link_library_inputs':{'accepted_command':pin(old),'candidate_command':pin(new),'ordered_library_count':len(a),'ordered_libraries_identical':a==b,'libraries':a},'source_review':{'diff_hunks':3,'code_insertions':14,'code_deletions':2,'early_validation_before_wlog_context_config_arguments_winsock':True,'tls_nla_audio_decoder_gate_changes':False},'warnings':{'codes':warnings,'scope':'C4324 from unchanged WinPR sspi header; C4701/C4702 emitted while LINK performs LTCG of cached libraries; no dependency project recompilation.'},'old_accepted_stage':pin(D/'stage-bootstrap2/codport-rdp-probe.exe'),'old_cached_binary':pin(D/'rdpbuild/client/Sample/Release/sfreerdp3.exe'),'old_cached_source':pin(D/'source/freerdp-3.34.1/client/Sample/tf_freerdp.c'),'new_client':pin(D/'stage-session-lifetime-1/codport-rdp-probe.exe'),'live_session_test':'NOT_RUN_BY_BUILD_AGENT','credentials_or_endpoint_supplied':False,'script':pin(__file__)}
 assert r['old_accepted_stage']['sha256']==r['old_cached_binary']['sha256']=='65f7f6ee00fd7bd2586d62ebef76c58a068512e705b10859a939269a68a8d904'
 (O/'validation.json').write_text(json.dumps(r,indent=2)+'\n')
 print(json.dumps({'status':r['status'],'library_count':len(a),'warnings':warnings,'validation':pin(O/'validation.json')},indent=2))
if __name__=='__main__':main()
