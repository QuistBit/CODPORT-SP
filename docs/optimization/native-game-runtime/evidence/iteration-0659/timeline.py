"""Follow the owned Training process to the first recorded refusal or completed course."""
from pathlib import Path
import ctypes,hashlib,json,sys,os,re,subprocess,time
from ctypes import wintypes as wt
if not __debug__:raise RuntimeError('assertions required')
which=sys.argv[2]
assert which in ('baseline','candidate')
w=Path('build/native-game-runtime/iteration-0659')/which
session=w/'session'
pair=json.loads((w/'PAIR.json').read_bytes())
r=Path('build/native-campaign-runtime')/pair['trial']
console=r/'profile/main/console.log'
report=r/'report.json'
assert pair['trial']=='e0661-ordinary-'+which and r.resolve()==Path.cwd()/r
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
    sys.path.insert(0,str(controls.resolve()))
    from range_driver import Driver
    driver=Driver(r.name)
    needed={141,220,221,222,223,224,225}
    arrival={}
    last=0;tick=-1;after=[]
    next_read=time.monotonic()
    pattern=re.compile(rb'^\[\w+ route\] .*?owner=(\d+)/(\d+) .*?tick=(\d+) moving=0 blocked=0 arrived=1 notified=24 ',re.M)
    until=0
    save('course_start',source=pin(controls/'range_driver.py'),seq=driver.seq)
    with console.open('rb') as stream:
        while time.monotonic()<deadline and tick<300000:
            if (session/'launcher-exit.json').is_file():break
            data=stream.read()
            if data:
                n=data.rfind(b'\n')+1
                stream.seek(n-len(data),1)
                for m in pattern.finditer(data[:n]):
                    slot,gen,t=map(int,m.groups())
                    if slot in needed and slot not in arrival:
                        assert gen!=0
                        arrival[slot]=t
                        save('arrival24',slot=slot,gen=gen,tick=t,arrivals=len(arrival))
                terminal=[key for key in (b'[GSC R77] frame failed:',b'[R227] sound completion failed:',b'[native frame] tick=') if key in data[:n]]
                if terminal and any(key!=b'[native frame] tick=' for key in terminal):
                    save('refusal',tokens=[k.decode() for k in terminal],prefix=pin(console),arrivals=arrival)
                    time.sleep(3)
                    owner_match(a)
                    save('refusal_tail',prefix=pin(console))
                    return
                assert not any(token in data[:n] for token in (b'[E0330 ROUTE] refused',b'----- Server Shutdown -----'))
                if set(arrival)==needed:until=max(arrival.values())+500
            if time.monotonic()>=next_read or until and last!=len(arrival):
                owner_match(a)
                last=len(arrival)
                t=driver.sample()
                assert t.tick>=tick
                tick=t.tick
                save('neutral',seq=t.seq,tick=tick,arrivals=last)
                if until and t.tick>=until and (not after or after[-1]<tick):
                    after.append(t.tick)
                    if len(after)==2:
                        save('course_end',exit_code=0,arrival=arrival,tail=after,inputs=driver.seq)
                        return
                next_read=time.monotonic()+(1.0 if until else 8.0)
            time.sleep(.45)
    raise RuntimeError(('course incomplete',arrival,tick))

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
    # NPC motion does not require the player's own crouch/prone exercise.
    if code:
        b=console.read_bytes()
        if b'[GSC R77] frame failed:' in b or b'[R227] sound completion failed:' in b:
            save('refusal',gate_code=code,prefix=pin(console))
            time.sleep(3)
            save('refusal_tail',prefix=pin(console))
            close_window(a)
            return
        raise RuntimeError(('gate did not complete',code))
    course(a)
    close_window(a)
if __name__=='__main__':
    origin=time.monotonic();deadline=origin+1700
    with (session/'startup.jsonl').open('x',encoding='ascii') as out:
        def save(event,**v):
            print(json.dumps(dict(event=event,elapsed=round(time.monotonic()-origin,4),
                when_utc_ns=time.time_ns(),**v),sort_keys=True),file=out,flush=True)
            os.fsync(out.fileno())
        watch(Path(sys.argv[1]).resolve())
