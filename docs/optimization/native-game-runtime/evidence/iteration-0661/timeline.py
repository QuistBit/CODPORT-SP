"""Follow the owned Training process to the first recorded refusal or active goal 6."""
from pathlib import Path
import ctypes,hashlib,json,sys,os,re,subprocess,time
from ctypes import wintypes as wt
if not __debug__:raise RuntimeError('assertions required')
which=sys.argv[2]
assert which in ('candidate',)
w=Path('build/native-game-runtime/iteration-0661')/which
session=w/'session'
pair=json.loads((w/'PAIR.json').read_bytes())
r=Path('build/native-campaign-runtime')/pair['trial']
console=r/'profile/main/console.log'
report=r/'report.json'
assert pair['trial']=='e0663-ordinary-'+which and r.resolve()==Path.cwd()/r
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
    origin=time.monotonic();deadline=origin+1700
    with (session/'startup.jsonl').open('x',encoding='ascii') as out:
        def save(event,**v):
            print(json.dumps(dict(event=event,elapsed=round(time.monotonic()-origin,4),
                when_utc_ns=time.time_ns(),**v),sort_keys=True),file=out,flush=True)
            os.fsync(out.fileno())
        watch(Path(sys.argv[1]).resolve())
