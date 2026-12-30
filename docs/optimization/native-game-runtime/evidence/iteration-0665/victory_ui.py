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

def menu_window(a):
    owner_match(a)
    assert pin(Path(a['image']))==pair['artifacts']['WolfSP.exe']
    # Only the owned game window receives normal keyboard events.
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
    return user,hwnd,match

import zipfile
def now():return time.time_ns()
def stage():
    j=[json.loads(line) for line in (session/'startup.jsonl').read_bytes().splitlines()]
    assert j[-1]['event']=='menu_running'
    assert j[-1]['pid']==os.getpid() and j[-2]['event']=='menu_start' and j[-3]['event']=='handover'
    assert 0<now()-j[-3]['when_utc_ns']<90*10**9
    b=console.read_bytes()
    assert b.count(b'Server: training')==1 and b'ORIGINAL_NEXT_MAP_QUEUED' not in b
    assert b.count(b'[R229] ORIGINAL_VICTORY_SCREEN_REQUESTED')==1
    assert b.count(b'[R229] ORIGINAL_MISSION_FADE_STARTED')==1
    assert b'----- Server Shutdown'not in b and b'original victoryscreen unavailable'not in b
    assert b'Server: us_intro'not in b and b'[GSC R77] frame failed'not in b
    assert b'[R227] sound completion failed'not in b and b'[E0330 ROUTE] refused' not in b
    assert b'[R229] finale frame refused'not in b and b'Three keys down for a button!'not in b
    presses=re.findall(rb'(?m)^\[E0330 ROUTE\] press seq=(\d+) ',b)
    releases=re.findall(rb'(?m)^\[E0330 ROUTE\] release seq=(\d+) ',b)
    assert presses and presses==releases
    seq=int(re.findall(rb'(?m)^\[E0330 ROUTE\] (?:release|sample) seq=(\d+) ',b)[-1])
    for goal in range(1,12):
        assert b.count(('[E0330 OBJ] seq=%d index=%d state=3 '%(seq,goal)).encode())==1
    q=console.parent/'e0330route'
    assert len(list(q.glob('step*.bin')))==j[-3]['end_input']
    assert seq<=j[-3]['end_input']<=seq+1
    if seq<j[-3]['end_input']:assert (q/f'step{seq+1:04d}.bin').read_bytes()==b'P000\n'
    return dict(bytes=len(b),sha256=digest(b))
def act():
    end=time.monotonic()+5
    while time.monotonic()<end:
        if (session/'startup.jsonl').read_bytes().splitlines()[-1].find(b'menu_running')>=0:break
        time.sleep(.2)
    a=read(report)['owner']
    owner_match(a)
    user,hwnd,match=menu_window(a)
    with zipfile.ZipFile(Path(sys.argv[1])/'localized_english_pak0.pk3') as z:
        b=z.read('ui/victoryscreen.menu')
    active=re.sub(rb'//[^\n]*|/\*.*?\*/',b'',b,flags=re.S)
    first=active.split(b'ITEM_TYPE_BUTTON',1)[0].split(b'itemDef')[-1]
    assert b'continue' in first and b'256 440 128 16' in first
    assert b'@MENU_NEXT_LEVEL' in active.split(b'ITEM_TYPE_BUTTON')[1]
    assert b'close victoryscreen' in active.split(b'ITEM_TYPE_BUTTON')[1]
    pre=stage()
    with (session/'victory-ui.jsonl').open('x',encoding='ascii')as f:
        def entry(e,**other):
            print(json.dumps(dict(event=e,when_utc_ns=now(),**other),sort_keys=True),file=f,flush=True)
            os.fsync(f.fileno())
        entry('verified',pid=a['pid'],creation=a['creation_filetime'],prefix=pre,menu=digest(b),script=pin(Path(__file__)))
        for key,v,scan in [('TAB',9,15),('ENTER',13,28)]:
            owner_match(a)
            before=stage()
            entry('request',key=key,prefix=before)
            for msg,extra in [(0x100,0),(0x101,0xc0000000)]:
                assert match(hwnd)
                if not user.PostMessageW(hwnd,msg,v,1|(scan<<16)|extra):raise ctypes.WinError()
                entry('posted',key=key,msg=msg)
                time.sleep(.09)
            time.sleep(.4)
        entry('returned',prefix=pin(console),code=0)
        print('Original Next Level, Tab Enter',a['pid'])
if __name__=='__main__':act()
