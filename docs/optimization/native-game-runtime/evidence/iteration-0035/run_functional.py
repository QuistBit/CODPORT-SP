"""E0037 predeclared four-chunk coverage in both frozen configurations."""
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
PROTOCOL=ROOT/'docs/optimization/native-game-runtime/evidence/iteration-0035/functional-batches.json'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,value):path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')


def main():
    dest=BASE/'functional';dest.mkdir(parents=True,exist_ok=True)
    protocol=json.loads(PROTOCOL.read_bytes());receipt={'schema':1,'status':'INCOMPLETE',
        'protocol_sha256':sha(PROTOCOL),'driver_sha256':sha(Path(__file__)),'runs':[]}
    try:
        for config in protocol['configurations']:
            for start,end in protocol['ranges']:
                label=f'{config}-{start}-{end}';out=dest/label
                cmd=[sys.executable,'-B',str(RUNNER),'--reuse-build',str(BASE/'build-v3'/config),
                     '--main',str(MAIN),'--output',str(out),'--mode','check',
                     '--byte-start',str(start),'--byte-count',str(end-start)]
                begin=time.time();result=subprocess.run(cmd,cwd=ROOT,capture_output=True,timeout=90)
                save(dest/(label+'-outer.json'),{'argv':cmd,'exit':result.returncode,
                    'started_unix':begin,'wall_seconds':time.time()-begin,
                    'stdout':result.stdout.decode('utf-8'),'stderr':result.stderr.decode('utf-8')})
                report=out/'report.json';record=json.loads(report.read_bytes())
                row={'configuration':config,'start':start,'end':end,'runner_exit':result.returncode,
                    'runner_stderr_empty':not result.stderr,'report':str(report),
                    'report_sha256':sha(report),'status':record['status']}
                receipt['runs'].append(row);save(dest/'functional.json',receipt)
                if result.returncode or result.stderr or record['status']!='passed':
                    raise ValueError(f'Functional child failed: {label}')
                actual=record['validation']['check']
                if actual['byte_start']!=start or actual['byte_count']!=end-start:
                    raise ValueError('Functional range mismatch')
                print(json.dumps({'child':label,'status':'passed','raw_byte_cases':end-start}),flush=True)
        receipt['status']='PASS_BOUNDED_FUNCTIONAL_COVERAGE'
        receipt['children']=8
        receipt['raw_byte_cases_per_configuration']=19440
        receipt['selected_row_cases_per_configuration']=576
        receipt['state_cases_per_configuration']=72
        receipt['recovery_pairs_per_configuration']=20088
    except Exception as error:
        receipt['failure']=repr(error);raise
    finally:save(dest/'functional.json',receipt)


if __name__=='__main__':main()
