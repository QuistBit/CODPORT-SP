"""Help/refusal only. Never supply credentials, endpoints or authenticated sessions."""
import hashlib,json,os,subprocess,time
from pathlib import Path
OUT=Path(__file__).resolve().parent
CLIENT=OUT.parent/'stage-session-lifetime-1/codport-rdp-probe.exe'
KEY='CODPORT_RDP_SESSION_SECONDS'
def main():
 assert CLIENT.is_file()
 cfg=OUT/'offline-config';cfg.mkdir(exist_ok=False)
 rows=[]
 invalid=[('empty',''),('zero','0'),('negative','-60'),('positive_sign','+60'),('below_minimum','59'),('above_maximum','7201'),('leading_zero','060'),('leading_zero_default','0180'),('prefix_space',' 60'),('suffix_space','60 '),('tab','\t60'),('newline','60\n'),('junk','60x'),('fraction','60.0'),('exponent','6e1'),('hexadecimal','0x3c'),('very_long','9'*10000),('fullwidth','\uff11\uff18\uff10'),('arabic_indic','\u0661\u0668\u0660'),('non_ascii_suffix','180\u00e9')]
 base=os.environ.copy()
 for name in ['CODPORT_RDP_CAPTURE_DIR','CODPORT_RDP_CAPTURE_GATE']:
  base.pop(name,None)
 base['CODPORT_RDP_CONFIG_DIR']=str(cfg)
 for label,value in invalid:
  env=base.copy();env[KEY]=value
  # stdin stays OPEN without bytes until child exits: a misplaced validation
  # that reaches /args-from:stdin would block and fail this bounded test.
  start=time.monotonic();p=subprocess.Popen([str(CLIENT),'/args-from:stdin'],env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  timed_out=False
  try:p.wait(timeout=4)
  except subprocess.TimeoutExpired:timed_out=True;p.kill();p.wait()
  stdout,stderr=p.communicate();combined=stdout+stderr
  passed=not timed_out and p.returncode==64 and stderr.strip()==b'CODPORT_RDP_SESSION_LIMIT_INVALID' and not stdout
  rows.append({'case':'refuse_'+label,'passed':passed,'returncode':p.returncode,'timed_out':timed_out,'elapsed_ms':round((time.monotonic()-start)*1000,3),'stdin_held_open_without_bytes':True,'winsock_marker':b'CODPORT_WINSOCK_STARTUP' in combined,'caller_marker':b'CODPORT_RDP_CALLER' in combined,'raw_invalid_value_recorded':False})
 for label,value,expected,default in [('absent',None,180,1),('minimum','60',60,0),('default_explicit','180',180,0),('configured_240','240',240,0),('maximum','7200',7200,0)]:
  env=base.copy();env.pop(KEY,None)
  if value is not None:env[KEY]=value
  start=time.monotonic();r=subprocess.run([str(CLIENT),'/help'],env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10)
  marker=f'CODPORT_RDP_SESSION_LIMIT seconds={expected} default={default}'.encode()
  rows.append({'case':'help_'+label,'passed':r.returncode==0 and marker in r.stderr,'returncode':r.returncode,'configured_seconds':expected,'used_default':bool(default),'elapsed_ms':round((time.monotonic()-start)*1000,3),'help_only':True})
 # Invalid env wins even over missing private config and malformed command args.
 env=base.copy();env[KEY]='7201';env['CODPORT_RDP_CONFIG_DIR']=str(OUT/'must-not-exist-config')
 r=subprocess.run([str(CLIENT),'/definitely-invalid-argument'],env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=5)
 rows.append({'case':'refusal_precedes_config_and_argument_validation','passed':r.returncode==64 and r.stderr.strip()==b'CODPORT_RDP_SESSION_LIMIT_INVALID' and not r.stdout,'returncode':r.returncode})
 report={'schema':1,'passed':all(r['passed'] for r in rows),'case_count':len(rows),'client_sha256':hashlib.sha256(CLIENT.read_bytes()).hexdigest(),'tests':rows,'credentials_supplied':False,'connection_endpoint_supplied':False,'authenticated_sessions':False}
 (OUT/'offline-client-results.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({k:report[k] for k in ['passed','case_count','client_sha256']},indent=2))
 assert report['passed'],'Inspect scalar offline-client-results.json'
if __name__=='__main__':main()
