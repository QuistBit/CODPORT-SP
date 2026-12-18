"""Follow the single E0669 operation in the existing checkpoint manager."""
from pathlib import Path
import hashlib,json,os,runpy,subprocess,sys
if not __debug__:raise RuntimeError('checks required')
w=Path('build/native-game-runtime/iteration-0667')
manager=w.parent/'recovery/manager.py'
assert hashlib.sha256(manager.read_bytes()).hexdigest()=='519b9c32af2a86866b07c19f97010d235055c98562fc9408d0579c8cbff3dd5d'
m=runpy.run_path(str(manager))
plan=json.loads(sys.stdin.buffer.read().decode('utf-8-sig'))
assert plan['name']=='training' and plan['argv'][:3]==['python','-B',str(w/'launch_local.py').replace('\\','/')]
assert plan['argv'][-1]=='candidate' and len(plan['argv'])==5
assert (w/'track.py').as_posix() in plan['inputs']
session=w/'candidate/session'
events=session/'startup.jsonl'
assert not session.exists()
assert session.as_posix() in plan['outputs']
d,dest,log=m['begin'](plan)
op=d['last_operation']
feed=b''
def checkpoint():
    global feed
    if not events.is_file():return
    b=events.read_bytes()
    b=b[:b.rfind(b'\n')+1]
    if not b or b==feed:return
    assert b.startswith(feed)
    changes=[json.loads(line)for line in b[len(feed):].splitlines()]
    status=list(op.get('stage_results',[]))
    for row in changes:
        event=row['event']
        if 'exit_code' in row and 'output'in row:
            key=row.get('label',event.removesuffix('_end'))
            assert key and Path(key).name==key
            p=session/(key+'.log')
            assert m['mark'](p)==row['output']
            status.append(dict(stage=key,exit_code=row['exit_code'],log=m['key'](p),output=row['output']))
            if not row['exit_code']:
                d['last_completed']='E0669. Завершена операция управления '+key+'. Приёмка требует проверки завершённого журнала игры.'
    last=changes[-1]
    op.update(stage_results=status,current_stage=last.get('label',last['event']),stage_event=last['event'],
        stage_log=dict(path=m['key'](events),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),
                       records=b.count(b'\n'),utc_ns=last['when_utc_ns']))
    d['next_step']='Сверить сохранённый префикс, состояние владельца и код завершения. Не повторять уже выданные действия.'
    m['write'](d)
    feed=b

errors=[]
with log.open('xb',buffering=0) as f:
    try:
        proc=subprocess.Popen(plan['argv'],stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
    except Exception as exc:
        f.write((str(exc)+'\n').encode());os.fsync(f.fileno())
        op.update(status='spawn_failed',error=str(exc))
        m['write'](d)
        raise
    op['pid']=proc.pid
    m['snapshot'](dest/'process.json',{'pid':proc.pid,'start':m['utc'](),'manager':os.getpid()})
    m['write'](d)
    while True:
        try:
            code=proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            code=None
        try:checkpoint()
        except Exception as exc:
            what=repr(exc)
            if what not in errors:
                errors.append(what)
                f.write(('stage checkpoint error '+what+'\n').encode())
                os.fsync(f.fileno())
        if code is not None:break
    os.fsync(f.fileno())
assert code==proc.returncode
complete=bool(feed and events.is_file() and events.read_bytes()==feed and not errors)
rc=m['end'](d,code,dict(stage_log_complete=complete,stage_errors=errors))
for line in log.read_bytes().decode('utf-8','replace').splitlines()[-9:]:print(line[:350])
print('exits',code,'manager',rc,'verified stage log',complete,'checkpoints',len(op.get('stage_results',[])))
sys.exit(rc or int(not complete))
