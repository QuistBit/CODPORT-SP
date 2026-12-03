"""Read exact x86 E35 PDB types offline. No GAME entry point or target access."""
import ctypes as C
from ctypes import wintypes as W
import hashlib,importlib.util,json,os,subprocess
from pathlib import Path
R=Path(r'C:\Users\Administrator\Documents\Codex\CODPORT-SP-native-game-runtime')
B=R/'build/native-game-runtime/iteration-0033/final/asan'
OUT=R/'docs/optimization/native-game-runtime/evidence/iteration-0035/type-size.json'
S=Path(__file__).parent.parent/'iteration-0034'
PARENT='7eea153f6da40a9f8c7814768ab14178475874c7'
SRC='5aee7d6580afe01f02b3a7f65e7c7050ae8fd85a'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def loadmodule(name,path,expected):
 need(sha(path)==expected,'Exact offline helper '+name)
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def main():
 need(not OUT.exists(),'Do not overwrite resolution evidence')
 need(subprocess.check_output(['git','rev-parse','HEAD:src'],cwd=R,text=True).strip()==SRC and not subprocess.check_output(['git','diff','HEAD','--','src'],cwd=R),'Unchanged actual source')
 m=loadmodule('captured',S/'resolve_captured_pdb.py','a441601bd119387d49c214d170dca495f83d3816d7a5cd9209ac4f71e28b1f87')
 t=loadmodule('pdbtypes',S/'resolve_pdb_offline.py','389ffc9da6dfbf7f8416c1212606d4c63c1b95d4ff17fc9974ca0d1575e452c0')
 need(all(sha(B/n)==s for n,s in m.PINS.items()),'Exact E35 DLL/MAP/PDB')
 identity=m.identities()
 path=Path(os.environ['WINDIR'])/'System32/dbghelp.dll';dbg=C.WinDLL(str(path),use_last_error=True);k=C.WinDLL('kernel32',use_last_error=True)
 k.GetCurrentProcess.restype=W.HANDLE;k.LocalFree.argtypes=[C.c_void_p];k.LocalFree.restype=C.c_void_p;h=k.GetCurrentProcess();base=identity['preferred_base']
 report={'schema':1,'status':'running','source_parent':PARENT,'production_src_tree':SRC,'production_changed':False,'scope':'Offline DbgHelp PDB type metadata only; no GAME loading/execution or target-process access','game_entry_points_called':False,'target_process_opened':False,'source_sha256':sha(__file__),'identity':identity,'inputs':[{'path':str(B/n),'bytes':(B/n).stat().st_size,'sha256':v}for n,v in m.PINS.items()],'dbghelp':{'path':str(path),'sha256':sha(path)},'types':[],'variable_symbols':[]};initialized=False
 dbg.SymSetOptions.argtypes=[W.DWORD];dbg.SymSetOptions.restype=W.DWORD
 dbg.SymInitializeW.argtypes=[W.HANDLE,W.LPCWSTR,W.BOOL];dbg.SymInitializeW.restype=W.BOOL
 dbg.SymLoadModuleExW.argtypes=[W.HANDLE,W.HANDLE,W.LPCWSTR,W.LPCWSTR,C.c_uint64,W.DWORD,C.c_void_p,W.DWORD];dbg.SymLoadModuleExW.restype=C.c_uint64
 dbg.SymGetTypeFromNameW.argtypes=[W.HANDLE,C.c_uint64,W.LPCWSTR,C.POINTER(t.Symbol)];dbg.SymGetTypeFromNameW.restype=W.BOOL
 dbg.SymGetTypeInfo.argtypes=[W.HANDLE,C.c_uint64,W.ULONG,C.c_int,C.c_void_p];dbg.SymGetTypeInfo.restype=W.BOOL
 dbg.SymCleanup.argtypes=[W.HANDLE];dbg.SymCleanup.restype=W.BOOL
 def info(index,kind,ctype=W.DWORD,optional=False):
  out=ctype();C.set_last_error(0)
  ok=dbg.SymGetTypeInfo(h,base,index,kind,C.byref(out))
  if not ok:
   if optional:return {'error':C.get_last_error()}
   raise C.WinError(C.get_last_error())
  return out.value
 def nameinfo(index):
  out=C.c_void_p()
  if not dbg.SymGetTypeInfo(h,base,index,1,C.byref(out)):return None
  try:return C.wstring_at(out.value)if out.value else None
  finally:
   if out.value:k.LocalFree(out)
 def describe(index):
  row={'type_index':index,'tag':info(index,0),'name':nameinfo(index),'length':info(index,2,C.c_uint64,True)}
  target=info(index,4,optional=True)
  if isinstance(target,int)and target!=index:row['underlying_type_index']=target
  actual=target if row['tag']==17 and isinstance(target,int)else index
  row['udt_type_index']=actual;row['udt_tag']=info(actual,0)
  count=info(actual,13,optional=True)
  if isinstance(count,int)and count<=1000:
   row['children_count']=count
   buf=(W.DWORD*(count+2))();buf[0]=count;buf[1]=0
   if count:need(dbg.SymGetTypeInfo(h,base,actual,7,C.byref(buf)),'TI_FINDCHILDREN')
   row['fields']=[]
   for child in list(buf)[2:]:
    tag=info(child,0);item={'type_index':child,'tag':tag,'name':nameinfo(child),'offset':info(child,10,optional=True),'underlying_type_index':info(child,4,optional=True)}
    if isinstance(item['underlying_type_index'],int):item['length']=info(item['underlying_type_index'],2,C.c_uint64,True)
    row['fields'].append(item)
  return row
 try:
  report['options']=dbg.SymSetOptions(0x2|0x4|0x10|0x200|0x400|0x1000|0x80000)
  need(dbg.SymInitializeW(h,str(B),False),'SymInitializeW');initialized=True
  need(dbg.SymLoadModuleExW(h,None,str(B/'qagamex86.dll'),None,base,identity['image_size'],None,0)==base,'Offline symbol namespace load')
  for name in ('cwDef_t','C1WeaponDefinition','cod1AmmoRegistryCache_t','cod1AmmoRegistryReceipt_t','cod1AmmoRegistryWeapon_t','cod1AmmoRegistryPool_t'):
   buf=C.create_string_buffer(C.sizeof(t.Symbol)+2048);ptr=C.cast(buf,C.POINTER(t.Symbol));ptr.contents.SizeOfStruct=C.sizeof(t.Symbol);ptr.contents.MaxNameLen=1024
   C.set_last_error(0);ok=bool(dbg.SymGetTypeFromNameW(h,base,name,ptr));row={'requested_name':name,'resolved':ok}
   if ok:row.update(describe(ptr.contents.TypeIndex));row['resolved_name']=C.wstring_at(C.addressof(buf)+t.Symbol.Name.offset,ptr.contents.NameLen)
   else:row['error']=C.get_last_error()
   report['types'].append(row)
  CB=C.WINFUNCTYPE(W.BOOL,C.POINTER(t.Symbol),W.ULONG,C.c_void_p)
  def collect(ptr,size,ctx):
   x=ptr.contents;name=C.wstring_at(C.addressof(x)+t.Symbol.Name.offset,x.NameLen)
   report['variable_symbols'].append({'name':name,'rva':x.Address-base,'size':x.Size,'tag':x.Tag,'type_index':x.TypeIndex,'type':describe(x.TypeIndex)});return True
  callback=CB(collect);dbg.SymEnumSymbolsW.argtypes=[W.HANDLE,C.c_uint64,W.LPCWSTR,CB,C.c_void_p];dbg.SymEnumSymbolsW.restype=W.BOOL
  need(dbg.SymEnumSymbolsW(h,base,'*carCurrentCache*',callback,None),'Enumerate actual cache symbols')
  need(all(x['resolved']and isinstance(x['length'],int)for x in report['types']),'All requested actual PDB types resolved')
  need(report['variable_symbols']and all(x['size']==x['type']['length']for x in report['variable_symbols']),'Variable extent/type corroboration')
  report['status']='resolved_exact_x86_PDB_types'
 finally:
  if initialized:report['cleanup_ok']=bool(dbg.SymCleanup(h))
  OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
 print(json.dumps({'status':report['status'],'types':[(x['requested_name'],x.get('length'))for x in report['types']],'variables':len(report['variable_symbols']),'cleanup_ok':report.get('cleanup_ok'),'output':str(OUT)}))
if __name__=='__main__':main()
