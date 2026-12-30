"""Observe only the owned Training process through the current objective and any natural handover."""
from pathlib import Path
import ctypes,hashlib,json,sys,os,re,subprocess,time
from ctypes import wintypes as wt
if not __debug__:raise RuntimeError('assertions required')
which=sys.argv[2]
assert which in ('candidate',)
w=Path('build/native-game-runtime/iteration-0665')/which
session=w/'session'
pair=json.loads((w/'PAIR.json').read_bytes())
r=Path('build/native-campaign-runtime')/pair['trial']
console=r/'profile/main/console.log'
report=r/'report.json'
assert pair['trial']=='e0667-training-bound' and r.resolve()==Path.cwd()/r
controls=w/'controls'
sys.path.insert(0,str(Path('tools/automation').resolve()))
import native_campaign_runtime as native
def digest(b):return hashlib.sha256(b).hexdigest()
def pin(p):
    b=p.read_bytes()
    return dict(bytes=len(b),sha256=digest(b))
def read(p):return json.loads(p.read_bytes())
def owner_match(a):
    assert a['pid']>0 and Path(a['image']).resolve()==(r/'runtime/WolfSP.exe').resolve()
    assert a['creation_filetime']>0
    data=read(report)
    assert data['experiment']==pair['experiment'] and data['source_head']==pair['parent']
    assert data['diagnostic_scope']['candidate_sources']==pair['candidate']
    assert data['status']=='running' and data['owner']==a
    rec=json.loads((session/'plan.txt').read_bytes().splitlines()[0])
    assert rec['owner']==a and rec['status']=='launched'
    assert Path(rec['report'])==report.resolve()
    kernel,_=native.windows_api()
    handle=kernel.OpenProcess(0x1000,False,a['pid'])
    if not handle:raise ctypes.WinError()
    try:assert native.process_identity(kernel,handle,a['pid'])==a
    finally:kernel.CloseHandle(handle)

def close_window(a):
    owner_match(a)
    assert pin(Path(a['image']))==pair['artifacts']['WolfSP.exe']
    # Post the ordinary window close once, only to the actual game class.
    user=ctypes.WinDLL('user32',use_last_error=True)
    cb=ctypes.WINFUNCTYPE(wt.BOOL,wt.HWND,wt.LPARAM)
    user.GetClassNameW.argtypes=[wt.HWND,wt.LPWSTR,ctypes.c_int]
    user.GetWindowThreadProcessId.argtypes=[wt.HWND,ctypes.POINTER(wt.DWORD)]
    user.GetWindowThreadProcessId.restype=wt.DWORD
    user.EnumWindows.argtypes=[cb,wt.LPARAM]
    user.PostMessageW.argtypes=[wt.HWND,wt.UINT,wt.WPARAM,wt.LPARAM]
    def match(hwnd):
        process=wt.DWORD()
        buf=ctypes.create_unicode_buffer(256)
        return bool(user.GetWindowThreadProcessId(hwnd,ctypes.byref(process)) and process.value==a['pid'] and
                    user.GetClassNameW(hwnd,buf,256) and buf.value=='Wolfenstein')
    windows=[]
    @cb
    def collect(hwnd,_):
        if match(hwnd):windows.append(hwnd)
        return True
    assert user.EnumWindows(collect,0) and len(windows)==1,windows
    hwnd=windows[0]
    owner_match(a)
    assert match(hwnd)
    save('quit_requested',pid=a['pid'],cls='Wolfenstein',action='WM_CLOSE')
    if not user.PostMessageW(hwnd,0x10,0,0):raise ctypes.WinError()
    save('quit_posted',pid=a['pid'])

def start_gate(a,main):
    owner_match(a)
    for k,h in pair['controls']['generated'].items():assert pin(controls/k)['sha256']==h
    cmd=[sys.executable,'-B','-u',str(controls/'walk_to_gate.py'),r.name,'--main',str(main)]
    save('gate_start',argv=cmd,source=pin(controls/'inputs.json'))
    with (session/'gate.log').open('xb',buffering=0) as out:
        p=subprocess.Popen(cmd,stdout=out,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
        save('gate_running',pid=p.pid)
        code=p.wait()
        os.fsync(out.fileno())
    save('gate_end',exit_code=code,output=pin(session/'gate.log'))
    return code

def course(a):
    owner_match(a)
    for k,h in pair['controls']['generated'].items():assert pin(controls/k)['sha256']==h
    data=(session/'gate.log').read_bytes().splitlines()
    if not data or data[-1]!=b'Final snapshot objective states: [3, 3, 3, 4]':
        save('gate_incomplete',observed=pin(session/'gate.log'))
        return
    cmd=[sys.executable,'-B','-u',str(controls/'range_driver.py'),r.name,'route','--use']
    save('course_start',argv=cmd,source=pin(controls/'range_driver.py'))
    with (session/'course.log').open('xb',buffering=0) as out:
        p=subprocess.Popen(cmd,stdout=out,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
        save('course_running',pid=p.pid)
        code=p.wait()
        os.fsync(out.fileno())
    save('course_end',exit_code=code,output=pin(session/'course.log'))
    if (session/'launcher-exit.json').is_file():return
    owner_match(a)
    time.sleep(3)
    tail=console.read_bytes()
    markers=[pat.decode()for pat in (b'[GSC R77] frame failed:',b'[R227] sound completion failed:',b'[E0330 ROUTE] refused')if pat in tail]
    save('course_tail',tokens=markers,prefix=pin(console))
    if markers:return
    # Observe the final snapshot independently of the exit status of the course driver.
    sys.path.insert(0,str(controls.resolve()))
    from range_driver import Driver
    driver=Driver(r.name)
    pose=driver.sample()
    save('after_first',pose=vars(pose),prefix=pin(console))
    observed=console.read_bytes()
    if code or b'got1carbine' not in observed or b'got2carbine' in observed:
        save('course_incomplete',exit_code=code,prefix=pin(console))
        if not stop_condition():advance(a,-1)
        return
    if b'[course] original actor retired entity=' not in observed:
        save('missing_retirement',prefix=pin(console))
        return
    if b'[GSC R77] frame failed:' in observed or b'[R227] sound completion failed:' in observed:return
    driver.verify_objective(5,4,pose)
    driver.verify_objective(6,1,pose)
    owner_match(a)
    for k,h in pair['controls']['generated'].items():assert pin(controls/k)['sha256']==h
    cmd=[sys.executable,'-B','-u',str(controls/'advance_range.py'),r.name]
    save('range_start',argv=cmd,source=pin(controls/'advance_range.py'))
    with (session/'range.log').open('xb',buffering=0) as out:
        p=subprocess.Popen(cmd,stdout=out,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
        save('range_running',pid=p.pid)
        code=p.wait()
        os.fsync(out.fileno())
    save('range_end',exit_code=code,output=pin(session/'range.log'))
    if (session/'launcher-exit.json').is_file():return
    owner_match(a)
    time.sleep(3)
    tail=console.read_bytes()
    markers=[pat.decode()for pat in (b'[GSC R77] frame failed:',b'[R227] sound completion failed:',b'[E0330 ROUTE] refused')if pat in tail]
    save('range_tail',tokens=markers,prefix=pin(console))
    if markers:return
    pose=Driver(r.name).sample()
    save('final_sample',pose=vars(pose),prefix=pin(console))
    if code==0:
        driver.verify_objective(5,3,pose)
        driver.verify_objective(6,4,pose)
        advance(a,0)
    elif not stop_condition():
        advance(a,-1)


ROUTE='range_driver.py'
schedule=[
 ('rifle','advance_sniper.py'),
 ('smg','advance_smg.py'),
 ('frag-approach','advance_grenade_entry.py'),
 ('frag-rack','collect_stock_grenades.py'),
 ('frag-two','throw_stock_grenades.py','2','3'),
 ('frag-position',ROUTE,'walk','4955','-8060','--tolerance','12'),
 ('frag-one','throw_stock_grenades.py','1','--aim-x','3995','--pitch-offset','-0.22','--tolerance','.31'),
 ('charge','advance_charge.py'),
 ('exit','exit_tower.py')]
def sequence():
    return max((int(p.stem[4:]) for p in (console.parent/'e0330route').glob('step*.bin')),default=0)
def stop_condition():
    if (session/'launcher-exit.json').is_file():return 'closed'
    b=console.read_bytes()
    if b'[R229] ORIGINAL_MISSION_FADE_STARTED' in b or b'Server: us_intro' in b or b'Server: pathfinder' in b:return 'transition'
    if any(v in b for v in (b'[GSC R77] frame failed:',b'[R227] sound completion failed:',b'[E0330 ROUTE] refused',
              b'[R229] finale frame refused',b'[GSC] paused frame lost',b'----- Server Shutdown')):return 'stopped'
    if re.search(rb'(?m)^\[native frame\] .*failed',b):return 'stopped'
    return '' if time.monotonic()<deadline else 'deadline'
def after_map(a):
    end=min(deadline,time.monotonic()+360)
    before=sequence()
    save('handover',end_input=before,prefix=pin(console))
    seen=None
    posted=False
    stage=0
    while time.monotonic()<end and not (session/'launcher-exit.json').is_file():
        owner_match(a)
        assert before==sequence()
        record=console.read_bytes()
        if any(v in record for v in (b'[GSC R77] frame failed:',b'[R229] finale frame refused',b'----- Server Shutdown',
                                     b'[R227] sound completion failed:',b'[E0330 ROUTE] refused')):break
        if b'Server: us_intro' in record:
            intro=record.split(b'Server: us_intro')[-1]
            if b'[E0330 ROUTE]' in intro or b'[E0334 STANCE] request' in intro or b'[E0330 OBJ]'in intro:
                save('input_replayed',prefix=pin(console))
                break
            if stage==0:
                stage=1
                save('intro',prefix=pin(console),end_input=before)
            if stage==1 and b'[sound completion] owner=0 'in intro:
                stage=2
                save('briefing',prefix=pin(console),end_input=before)
            if stage==2 and b'[Campaign] CHANGELEVEL_QUEUED target=pathfinder' in intro:
                stage=3
                save('changelevel',prefix=pin(console),end_input=before)
            if b'Server: pathfinder' in intro:
                land=intro.split(b'Server: pathfinder')[-1]
                if stage==3:
                    stage=4
                    save('pathfinder',prefix=pin(console),end_input=before)
                if b'[E0337 UI] stock pregame click start=1 pause=0 catcher=0'in land and (
                    b'[GSC R77] started at game time' in land or b'[GSC R78] applied initial authored fog maps/pathfinder.gsc' in land):
                    save('pathfinder_entry',prefix=pin(console),end_input=before)
                    time.sleep(20)
                    break
        elif b'[R229] ORIGINAL_VICTORY_SCREEN_REQUESTED' in record and b'[R229] ORIGINAL_NEXT_MAP_QUEUED' not in record and not posted:
            if seen is None:seen=time.monotonic()
            elif time.monotonic()-seen>=6:
                owner_match(a)
                driver=w.parent/'victory_ui.py'
                cmd=[sys.executable,'-B','-u',str(driver),sys.argv[1],which]
                save('menu_start',argv=cmd,source=pin(driver),prefix=pin(console))
                with (session/'menu.log').open('xb',buffering=0)as f:
                    p=subprocess.Popen(cmd,stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
                    save('menu_running',pid=p.pid)
                    code=p.wait()
                    os.fsync(f.fileno())
                save('menu_end',exit_code=code,output=pin(session/'menu.log'),prefix=pin(console))
                posted=True
                if code:break
        time.sleep(1)
    assert before==sequence()
    save('handover_end',end_input=before,prefix=pin(console))
def run_step(a,tag,script,args):
    owner_match(a)
    for k,h in pair['controls']['generated'].items():assert pin(controls/k)['sha256']==h
    assert script in pair['controls']['generated'] and re.fullmatch('[a-z0-9-]+',tag)
    if stop_condition():return None
    output=session/(tag+'.log')
    cmd=[sys.executable,'-B','-u',str(w.parent/'late.py'),script,r.name,*args]
    save('step_start',label=tag,argv=cmd,source=pin(controls/script),steps=sequence(),prefix=pin(console))
    with output.open('xb',buffering=0) as f:
        p=subprocess.Popen(cmd,stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
        save('step_running',label=tag,pid=p.pid)
        code=p.wait()
        os.fsync(f.fileno())
    save('step_end',label=tag,exit_code=code,output=pin(output),steps=sequence(),prefix=pin(console))
    return code

def manual(order):
    assert isinstance(order,list) and order and all(isinstance(s,str)and len(s)<=40 for s in order)
    name,*args=order
    if name in ('walk','turn','aim','sample','pulse','route'):
        if name=='pulse':
            assert args and args[0] in list('CNTWYHULRDFBASJVXQMlrud') and len(args)<=2
            assert len(args)==1 or (args[1].isdigit() and 20<=int(args[1])<=3000 and not int(args[1])%10)
        elif name=='route':
            assert set(args)<={'--use','--after-pipes','--after-course'}
        else:
            assert len(args)<=5 and all(v=='--tolerance' or re.fullmatch(r'-?\d{1,5}(\.\d{1,6})?',v) for v in args)
        return ROUTE,order
    extra={'precise':'throw_precisely.py','range':'advance_range.py','old-exit':'advance_training_end.py',
           'grenade':'throw_stock_grenades.py'}
    scripts={q[0]:q[1] for q in schedule}
    script=(extra|scripts)[name]
    assert script!=ROUTE
    assert len(args)<=10 and all(re.fullmatch(r'-?\d{1,5}(\.\d{1,6})?',v)or v in
        ('--after-table','--resume-range','--resume-smg','--tolerance','--pitch-offset','--yaw-offset','--aim-x')for v in args)
    return script,args
def advance(a,start=0):
    # A pause in a driver leaves the same world under observation. Any recovery
    # input is sequenced after that driver's exit and tied to this exact prefix.
    next_stage=start
    count=0
    queue=session/'continuations'
    queue.mkdir()
    while True:
        while 0<=next_stage<len(schedule) and not stop_condition():
            tag,script,*args=schedule[next_stage]
            count+=1
            code=run_step(a,'auto-%03d-'%count+tag,script,args)
            if code!=0:break
            next_stage+=1
        if not stop_condition() and next_stage==len(schedule):
            for _ in range(24):
                if stop_condition():break
                time.sleep(1)
        if stop_condition():break
        order_id=count+1
        path=queue/f'order-{order_id:03d}.json'
        seq=sequence()
        save('observing',order=order_id,stage=next_stage,steps=seq,prefix=pin(console))
        end=min(deadline,time.monotonic()+540)
        while time.monotonic()<end and not path.exists():
            if stop_condition():break
            time.sleep(2)
        if stop_condition():break
        if not path.exists():
            save('no_more_input',steps=seq)
            return
        owner_match(a)
        order=read(path)
        assert order['trial']==r.name and order['parent']==pair['parent'] and seq==order['seq']==sequence()
        assert order['order']==order_id
        steps=order['actions']
        assert isinstance(steps,list)and len(steps)<=18
        tasks=[manual(parts) for parts in steps]
        mode=order['then']
        assert mode in ('observe','close') or mode in [t[0] for t in schedule]
        save('continuation',order=order_id,request=pin(path),then=mode)
        count=order_id
        for script,args in tasks:
            count+=1
            code=run_step(a,'input-%03d'%count,script,args)
            if code!=0:
                mode='observe'
                break
        if stop_condition():break
        if mode=='close':return
        next_stage=-1 if mode=='observe' else [t[0]for t in schedule].index(mode)
    why=stop_condition()
    save('boundary',reason=why,steps=sequence(),prefix=pin(console))
    if why=='transition':after_map(a)
    elif why=='stopped':time.sleep(3)

def watch(main):
    a=None
    while time.monotonic()<deadline:
        if (session/'launcher-exit.json').is_file():break
        if a is None:
            try:row=read(report)
            except (FileNotFoundError,PermissionError,ValueError):
                time.sleep(.4);continue
            if row['status']=='running' and (session/'plan.txt').stat().st_size:
                a=row['owner'];owner_match(a)
                save('launch',pid=a['pid'],creation=a['creation_filetime'],trial=pair['trial'])
        if a and console.exists():
            b=console.read_bytes()
            if b'[E0337 UI] stock pregame click start=1 pause=0 catcher=0' in b:
                save('click',prefix=dict(bytes=len(b),sha256=digest(b)))
                break
        time.sleep(.5)
    else:raise TimeoutError('no UI click')
    assert a and not (session/'launcher-exit.json').exists()
    code=start_gate(a,main)
    if code:
        b=console.read_bytes()
        if b'[GSC R77] frame failed:' in b or b'[R227] sound completion failed:' in b:
            save('refusal',gate_code=code,prefix=pin(console))
            time.sleep(3)
            save('refusal_tail',prefix=pin(console))
            close_window(a)
            return
        save('gate_incomplete',exit_code=code,prefix=pin(console))
        close_window(a)
        return
    try:
        course(a)
    finally:
        if not (session/'launcher-exit.json').is_file():close_window(a)
if __name__=='__main__':
    origin=time.monotonic();deadline=origin+5200
    with (session/'startup.jsonl').open('x',encoding='ascii') as out:
        def save(event,**v):
            print(json.dumps(dict(event=event,elapsed=round(time.monotonic()-origin,4),
                when_utc_ns=time.time_ns(),**v),sort_keys=True),file=out,flush=True)
            os.fsync(out.fileno())
        watch(Path(sys.argv[1]).resolve())