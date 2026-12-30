"""Read only geometry for a launcher-owned window; never sends UI input."""
import argparse, ctypes as C, json
from ctypes import wintypes as W
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument('--hwnd',type=int,required=True)
p.add_argument('--report',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
a=p.parse_args()
owner=json.loads(a.report.read_text(encoding='utf-8-sig'))['owner']
k=C.WinDLL('kernel32',use_last_error=True)
u=C.WinDLL('user32',use_last_error=True)
u.SetProcessDPIAware()
u.GetWindowThreadProcessId.argtypes=[W.HWND,C.POINTER(W.DWORD)]
u.GetWindowRect.argtypes=[W.HWND,C.POINTER(W.RECT)]
u.GetClientRect.argtypes=[W.HWND,C.POINTER(W.RECT)]
u.ClientToScreen.argtypes=[W.HWND,C.POINTER(W.POINT)]
u.GetForegroundWindow.restype=W.HWND
k.OpenProcess.argtypes=[W.DWORD,W.BOOL,W.DWORD];k.OpenProcess.restype=W.HANDLE
k.GetProcessTimes.argtypes=[W.HANDLE]+[C.POINTER(W.FILETIME)]*4
k.QueryFullProcessImageNameW.argtypes=[W.HANDLE,W.DWORD,W.LPWSTR,C.POINTER(W.DWORD)]
k.CloseHandle.argtypes=[W.HANDLE]
pid=W.DWORD();u.GetWindowThreadProcessId(a.hwnd,C.byref(pid))
if pid.value!=owner['pid']: raise RuntimeError('Window owner mismatch')
h=k.OpenProcess(0x1000,False,pid.value)
if not h: raise C.WinError(C.get_last_error())
try:
    born,ended,kernel,user=[W.FILETIME() for _ in range(4)]
    if not k.GetProcessTimes(h,*map(C.byref,[born,ended,kernel,user])): raise C.WinError(C.get_last_error())
    creation=(born.dwHighDateTime<<32)|born.dwLowDateTime
    name=C.create_unicode_buffer(32768);size=W.DWORD(len(name))
    if not k.QueryFullProcessImageNameW(h,0,name,C.byref(size)): raise C.WinError(C.get_last_error())
    if creation!=owner['creation_filetime'] or name.value.casefold()!=owner['image'].casefold():
        raise RuntimeError('Process creation/image mismatch')
    rect,client=W.RECT(),W.RECT();origin,cursor=W.POINT(),W.POINT()
    for call,args in [(u.GetWindowRect,[a.hwnd,C.byref(rect)]),(u.GetClientRect,[a.hwnd,C.byref(client)]),
                      (u.ClientToScreen,[a.hwnd,C.byref(origin)]),(u.GetCursorPos,[C.byref(cursor)])]:
        if not call(*args): raise C.WinError(C.get_last_error())
    width,height=u.GetSystemMetrics(0),u.GetSystemMetrics(1)
    center=[(max(0,rect.left)+min(width-1,rect.right))//2,
            (max(0,rect.top)+min(height-1,rect.bottom))//2]
    data={'pid':pid.value,'creation_filetime':str(creation),'image':name.value,
          'foreground':u.GetForegroundWindow()==a.hwnd,
          'outer':[rect.left,rect.top,rect.right,rect.bottom],
          'client_size':[client.right,client.bottom],'client_origin':[origin.x,origin.y],
          'cursor_screen':[cursor.x,cursor.y],'calculated_center_screen':center,
          'center_relative_outer':[center[0]-rect.left,center[1]-rect.top],
          'center_relative_client':[center[0]-origin.x,center[1]-origin.y],
          'cursor_equals_center':[cursor.x,cursor.y]==center,'input_sent':False}
    a.out.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(data))
finally: k.CloseHandle(h)
