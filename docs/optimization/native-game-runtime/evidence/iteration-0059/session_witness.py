"""Query-only identity/session/timing witness for one explicitly owned RDP trial."""
import argparse
import ctypes as C
from ctypes import wintypes as W
import datetime
import json
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'tools/automation'))
from native_campaign_runtime import pin,process_identity,windows_api
from native_rdp_probe import session_state

def load(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
p=argparse.ArgumentParser(description=__doc__)
for name in ['profile','report','out']:p.add_argument('--'+name,type=Path,required=True)
p.add_argument('--previous',type=Path)
a=p.parse_args()
assert not a.out.exists()
profile,report=load(a.profile),load(a.report)
assert profile['client_sha256']==report['client_sha256']==pin(profile['client'])['sha256']
assert report['pre_credential_job_barrier'] and report['credential_write_phase_started']
assert report['session_lifetime']['capability']=='environment-v1'
k,_=windows_api();handle=k.OpenProcess(0x1000,False,report['owned_pid'])
assert handle
try:
 owner=process_identity(k,handle,report['owned_pid'])
 assert Path(owner['image'])==Path(profile['client']).resolve()
 if a.previous:assert owner==load(a.previous)['owner']
 sid=W.DWORD();assert k.ProcessIdToSessionId(owner['pid'],C.byref(sid))
 state=session_state()
 assert sid.value==state['session_id']==report['supervisor_session_before']['session_id']
 utc_filetime=time.time_ns()//100+116444736000000000
 result={'schema':1,'utc':datetime.datetime.now(datetime.UTC).isoformat(),'owner':owner,
         'client':pin(profile['client']),'session':state,'client_session_id':sid.value,
         'process_age_seconds_UTC':(utc_filetime-owner['creation_filetime'])/10000000,
         'session_lifetime':report['session_lifetime'],'query_only':True,
         'process_writes':False,'credential_access':False,'raw_capture_gate_absent':not (a.report.parent/'capture-approved').exists(),
         'scope':'Process age and current WTS state only, not exact connected elapsed time or desktop usability proof'}
 a.out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({key:result[key] for key in ['process_age_seconds_UTC','session','raw_capture_gate_absent']}))
finally:k.CloseHandle(handle)
