"""E0037 source-unchanged finite ASan batching after the retained 60s refusal."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(r'C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime')
BASE=ROOT/'build/native-game-runtime/iteration-0035'
RUNNER=ROOT/'tools/tests/run_weapon_registry_cost_test.py'
MAIN=Path(r'C:\Program Files (x86)\Steam\steamapps\common\Call of Duty\Main')
PROTOCOL=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0035/functional-batches-v2.json'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,value):path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')


def run(start,end):
    dest=BASE/'functional-v2';label=f'asan-{start}-{end}';out=dest/label
    cmd=[sys.executable,'-B',str(RUNNER),'--reuse-build',str(BASE/'build-v3/asan'),
         '--main',str(MAIN),'--output',str(out),'--mode','check',
         '--byte-start',str(start),'--byte-count',str(end-start)]
    begin=time.time();result=subprocess.run(cmd,cwd=ROOT,capture_output=True,timeout=90)
    save(dest/(label+'-outer.json'),{'argv':cmd,'exit':result.returncode,
        'started_unix':begin,'wall_seconds':time.time()-begin,
        'stdout':result.stdout.decode('utf-8'),'stderr':result.stderr.decode('utf-8')})
    report=out/'report.json';record=json.loads(report.read_bytes())
    row={'configuration':'asan','start':start,'end':end,'runner_exit':result.returncode,
         'runner_stderr_empty':not result.stderr,'report':str(report),'report_sha256':sha(report),
         'status':record['status']}
    if not result.returncode and not result.stderr and record['status']=='passed':
        actual=record['validation']['check']
        if actual['byte_start']!=start or actual['byte_count']!=end-start:raise ValueError('Range mismatch')
    else:row['failed']=True
    print(json.dumps({'child':label,'status':row['status'],'raw_byte_cases':end-start}),flush=True)
    return row


def main():
    dest=BASE/'functional-v2';dest.mkdir(exist_ok=False)
    plan=json.loads(PROTOCOL.read_bytes());receipt={'schema':1,'status':'INCOMPLETE',
        'protocol_sha256':sha(PROTOCOL),'driver_sha256':sha(Path(__file__)),
        'maximum_parallel_functional_children':2,'performance_measurement':False,'runs':[]}
    try:
        for start,end in plan['plain_accepted_ranges']:
            path=BASE/f'functional/plain-{start}-{end}/report.json';r=json.loads(path.read_bytes())
            assert r['status']=='passed' and r['validation']['check']['byte_count']==end-start
            receipt['runs'].append({'configuration':'plain','start':start,'end':end,
                'report':str(path),'report_sha256':sha(path),'status':'passed','reused_completed_receipt':True})
        ranges=plan['asan_followup_ranges']
        with ThreadPoolExecutor(max_workers=2)as pool:
            for index in range(0,len(ranges),2):
                futures=[pool.submit(run,start,end)for start,end in ranges[index:index+2]]
                rows=[f.result()for f in futures]
                receipt['runs']+=rows;save(dest/'functional.json',receipt)
                if any(r.get('failed')for r in rows):raise ValueError('Followup functional child failed')
        for config in ('plain','asan'):
            rows=sorted((r for r in receipt['runs']if r['configuration']==config),key=lambda r:r['start'])
            cursor=0
            for row in rows:
                assert row['start']==cursor and row['end']>cursor;cursor=row['end']
            assert cursor==19440
        receipt['status']='PASS_BOUNDED_FUNCTIONAL_COVERAGE'
        receipt['counts']={c:{'children':n,'raw_byte_cases':19440,'selected_row_cases':144*n,
            'state_cases':18*n,'recovery_pairs':19440+162*n}for c,n in [('plain',4),('asan',38)]}
        receipt['excluded_from_accepted_coverage']=['original timed-out ASan4860 child','ASanone-byte diagnostic probe']
    except Exception as error:receipt['failure']=repr(error);raise
    finally:save(dest/'functional.json',receipt)


if __name__=='__main__':main()
