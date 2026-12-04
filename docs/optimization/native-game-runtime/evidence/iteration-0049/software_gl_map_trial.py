"""Owned, bounded visible OpenGL runtime trial. No source/driver/system edits."""
import argparse,ctypes,datetime,hashlib,json,os,queue,re,shutil,struct,subprocess,sys,threading,time
from ctypes import wintypes
from pathlib import Path
R=Path(r'C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime');S=Path(__file__).resolve().parent
B=R/'build/native-game-runtime/iteration-0049';BUILD=R/'build/native-game-runtime/iteration-0048/build-manifest.json'
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
need=w.require

def pin(p):
 p=Path(p).resolve()
 with p.open('rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha}
def load(p):return json.loads(Path(p).read_bytes())
def save(p,v):Path(p).write_bytes((json.dumps(v,indent=2,allow_nan=False)+'\n').encode())
def pe32(p):
 b=Path(p).read_bytes();off=struct.unpack_from('<I',b,60)[0];need(b[:2]==b'MZ'and b[off:off+4]==b'PE\0\0'and struct.unpack_from('<H',b,off+4)[0]==332,'PE32 owned input')

class Module(ctypes.Structure):
 _fields_=[('size',wintypes.DWORD),('module_id',wintypes.DWORD),('pid',wintypes.DWORD),('global_usage',wintypes.DWORD),('process_usage',wintypes.DWORD),('base',ctypes.POINTER(ctypes.c_byte)),('base_size',wintypes.DWORD),('handle',wintypes.HMODULE),('name',wintypes.WCHAR*256),('path',wintypes.WCHAR*260)]
def modules(kernel,pid):
 kernel.CreateToolhelp32Snapshot.argtypes=[wintypes.DWORD,wintypes.DWORD];kernel.CreateToolhelp32Snapshot.restype=wintypes.HANDLE
 kernel.Module32FirstW.argtypes=[wintypes.HANDLE,ctypes.POINTER(Module)];kernel.Module32FirstW.restype=wintypes.BOOL;kernel.Module32NextW.argtypes=kernel.Module32FirstW.argtypes;kernel.Module32NextW.restype=wintypes.BOOL
 snap=kernel.CreateToolhelp32Snapshot(8|16,pid)
 if snap==ctypes.c_void_p(-1).value:return {'error':ctypes.get_last_error(),'drivers':[]}
 out=[]
 try:
  entry=Module();entry.size=ctypes.sizeof(entry);ok=kernel.Module32FirstW(snap,ctypes.byref(entry))
  while ok:
   name=entry.name.casefold()
   if any(x in name for x in('opengl','glu32','gallium','glapi','llvm')):
    p=Path(entry.path);out.append({**pin(p),'module':entry.name})
   ok=kernel.Module32NextW(snap,ctypes.byref(entry))
 finally:kernel.CloseHandle(snap)
 return {'drivers':out}
def glfacts(out):
 lines=[]
 for p in (out/'profile/main').glob('*.log'):
  data=p.read_bytes()
  for tag in('GL_VENDOR','GL_RENDERER','GL_VERSION'):
   for match in re.findall(rb'^'+tag.encode()+rb'[^\r\n]*',data,re.M):lines.append(match.decode('ascii','replace')[:512])
 return list(dict.fromkeys(lines))

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--go',action='store_true');p.add_argument('--seconds',type=int,default=600);p.add_argument('--case',default='system-gdi-map');a=p.parse_args()
 if not a.go:p.error('Explicit owned runtime GO')
 need(a.case=='system-gdi-map'and 30<=a.seconds<=900,'Bounded initial system driver case')
 out=B/'engine-software-system-map';need(not out.exists(),'Fresh isolated runtime only');m=load(BUILD);need(m['status']=='passed'and m['production_src_tree']=='0fe962e5eb7495f8727f177ddc42b0a228895658'and len(m['binaries'])==4,'Exact verified E50 build')
 old=load(R/'docs/optimization/native-game-runtime/evidence/iteration-0048/final-readback.json');need(old['status']=='passed','Published E50 acceptance');originals=old['original_archives_after_final_gate'];need([pin(x['path'])for x in originals]==originals,'Exact original sixteen archives before trial')
 out.mkdir(parents=True);runtime=out/'runtime';runtime.mkdir();profile=out/'profile';(profile/'main').mkdir(parents=True);files=[]
 for row in m['binaries']:
  need(pin(row['path'])=={k:row[k]for k in('path','bytes','sha256')},'Exact current module');target=runtime/row['name'];shutil.copyfile(row['path'],target);pe32(target);need(pin(target)['sha256']==row['sha256'],'Exact private copied module');files.append(pin(target))
 settings={'dedicated':'0','fs_basepath':str(profile),'fs_homepath':str(profile),'fs_cdpath':str(Path(originals[0]['path']).parent.parent),'fs_game':'main','vm_game':'0','vm_cgame':'0','vm_ui':'0','logfile':'2','com_introplayed':'1','r_allowSoftwareGL':'1','r_glDriver':'opengl32','r_fullscreen':'0','r_mode':'3','r_ignorehwgamma':'1','r_picmip':'2','sv_fps':'20','g_skill':'1','cg_drawFPS':'1','r_speeds':'1'}
 command=[str(runtime/'WolfSP.exe')]
 for k,v in settings.items():command+=['+set',k,v]
 command+=['+spmap','training']
 need(len(subprocess.list2cmdline(command[1:]).encode('mbcs'))<1024,'WinMain command argument capacity')
 (profile/'main/wolfconfig.cfg').write_text('// Isolated software OpenGL smoke profile.\n',encoding='ascii')
 report={'schema':1,'experiment':'E0051','status':'prepared','case':a.case,'source_parent':'08343d4acf5a83c37edcd74615cfeed7cc98ca49','production_src_tree':m['production_src_tree'],'build_manifest':pin(BUILD),'published_E50_readback':pin(R/'docs/optimization/native-game-runtime/evidence/iteration-0048/final-readback.json'),'launcher':pin(__file__),'runtime':files,'original_archives_before':originals,'settings':settings,'command':command,'cwd':str(runtime),'deadline_seconds':a.seconds,'no_map_command':False,'map_command':'spmap training','driver_requested_not_acceptance':True,'renderer_source_changes':0,'raw_game_console_private':True,'GAME_CPU_tick_or_FPS_claim':False,'visual_acceptance':False}
 kernel,psapi=w.windows_api();stdout=out/'stdout.log';stderr=out/'stderr.log';process=None;handle=None;q=queue.Queue();started=time.perf_counter();terminated=False
 def reader():
  for line in sys.stdin:q.put(line.strip())
 threading.Thread(target=reader,daemon=True).start()
 try:
  with stdout.open('xb')as so,stderr.open('xb')as se:
   process=subprocess.Popen(command,cwd=runtime,stdin=subprocess.DEVNULL,stdout=so,stderr=se)
   handle=kernel.OpenProcess(0x0400|0x0010,False,process.pid);need(bool(handle),'Owned child accounting handle')
   created,exited,system,user=(wintypes.FILETIME()for _ in range(4));need(kernel.GetProcessTimes(handle,ctypes.byref(created),ctypes.byref(exited),ctypes.byref(system),ctypes.byref(user)),'Owned child creation')
   kernel.QueryFullProcessImageNameW.argtypes=[wintypes.HANDLE,wintypes.DWORD,wintypes.LPWSTR,ctypes.POINTER(wintypes.DWORD)];kernel.QueryFullProcessImageNameW.restype=wintypes.BOOL;buf=ctypes.create_unicode_buffer(32768);size=wintypes.DWORD(len(buf));need(kernel.QueryFullProcessImageNameW(handle,0,buf,ctypes.byref(size))and Path(buf.value).resolve()==(runtime/'WolfSP.exe').resolve(),'Actual owned executable image')
   report['owner']={'pid':process.pid,'creation_filetime':(created.dwHighDateTime<<32)|created.dwLowDateTime,'image':buf.value};report['status']='running';save(out/'report.json',report);print(json.dumps({'status':'launched','owner':report['owner'],'command':command,'report':str(out/'report.json')}),flush=True)
   while process.poll()is None:
    try:cmd=q.get(timeout=.25)
    except queue.Empty:cmd=''
    if cmd=='status':
     report['loaded_GL_modules']=modules(kernel,process.pid);report['GL_facts']=glfacts(out);save(out/'report.json',report);print(json.dumps({'status':'running','pid':process.pid,'loaded_GL_modules':report['loaded_GL_modules'],'GL_facts':report['GL_facts']}),flush=True)
    if cmd=='terminate' or time.perf_counter()-started>a.seconds:
     report['termination_reason']='owned supervisor request'if cmd else'owned deadline';process.terminate();terminated=True;break
   code=process.wait(timeout=10);need(kernel.GetProcessTimes(handle,ctypes.byref(created),ctypes.byref(exited),ctypes.byref(system),ctypes.byref(user)),'Final owned CPU');memory=w.MemoryCounters();memory.cb=ctypes.sizeof(memory);need(psapi.GetProcessMemoryInfo(handle,ctypes.byref(memory),memory.cb),'Final owned memory');sec=lambda t:((t.dwHighDateTime<<32)|t.dwLowDateTime)/10000000
   report['process']={'exit_code':code,'owned_child_reaped':True,'terminated':terminated,'wall_seconds':time.perf_counter()-started,'user_cpu_seconds':sec(user),'kernel_cpu_seconds':sec(system),'cpu_seconds':sec(user)+sec(system),'peak_working_set_bytes':memory.PeakWorkingSetSize,'peak_pagefile_bytes':memory.PeakPagefileUsage};report['status']='executed';report['GL_facts']=glfacts(out)
 except BaseException as ex:
  report.update(status='failed',error=type(ex).__name__+': '+str(ex));raise
 finally:
  if process is not None and process.poll()is None:process.terminate();process.wait(timeout=10)
  if handle:kernel.CloseHandle(handle)
  report['original_archives_after']=[pin(x['path'])for x in originals];report['original_assets_unchanged']=report['original_archives_after']==originals
  report['runtime_unchanged']=[pin(x['path'])for x in files]==files;report['raw_logs']=[pin(p)for p in out.rglob('*.log')];save(out/'report.json',report)
 print(json.dumps({'status':report['status'],'process':report.get('process'),'GL_facts':report.get('GL_facts'),'original_assets_unchanged':report['original_assets_unchanged'],'report':pin(out/'report.json')}),flush=True)
if __name__=='__main__':main()
