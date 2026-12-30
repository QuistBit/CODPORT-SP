"""Independent duration profile through whole VM/Session and actual GAME query."""
import argparse,hashlib,json,os,shutil,subprocess,zipfile
from pathlib import Path
import run_gsc_game_declaration_provider_test as support
ROOT=support.ROOT
SOURCE=ROOT/'tools/tests/gsc_declaration_length_test.c'
w=support.w
need,pin,save=support.need,support.pin,support.save

def duration(frames,fps,rc):
 if not frames:return 0
 e=frames.bit_length()-fps.bit_length()
 if (e>=0 and frames<fps<<e) or (e<0 and frames<<-e<fps):e-=1
 shift=23-e;n=frames<<shift if shift>=0 else frames;d=fps if shift>=0 else fps<<-shift
 q,r=divmod(n,d);q+=int((2*r>d or (2*r==d and q&1)) if rc==0 else bool(r) and rc==2)
 if q==1<<24:q>>=1;e+=1
 return ((e+127)<<23)|(q&0x7fffff)

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');p.add_argument('--main',type=Path,default=Path(r'C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main'));a=p.parse_args();d=a.build_dir.resolve()
 if os.name!='nt' or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86' or not shutil.which('cl'):p.error('Initialized Windows/MSVC x86 required')
 if not d.is_relative_to(ROOT/'build/native-game-runtime') or (d.exists() and any(d.iterdir())):p.error('Fresh private build directory required')
 d.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[],'genuine_GAME_authority':False,'original_payload_published':False}
 try:
  cc=str(Path(shutil.which('cl')).resolve());ld=str(Path(shutil.which('link')).resolve());ref=support.base.load(w.REFERENCE);need(w.sha(cc)==ref['compiler']['sha256'] and w.sha(ld)==ref['linker']['sha256'],'Accepted exact toolchain')
  lib=next((Path(q)/'kernel32.lib' for q in os.environ['LIB'].split(';') if (Path(q)/'kernel32.lib').is_file()),None);need(lib is not None,'Explicit SDK library')
  scope=support.base.shared();scope.update(SOURCE=SOURCE,EXE='gsc-declaration-length.exe');commands,link=scope['commands'](d,cc,ld,str(lib.resolve()),a.asan,False);factory,origin=support.base.support.factory(False)
  identity={'production_src_tree':w.actual_src_tree(),'source_HEAD':w.git_output('rev-parse','HEAD'),'configuration':'asan' if a.asan else 'plain','compiler':pin(cc),'linker':pin(ld),'compile_commands':commands,'link_command':link,'factory':origin,'tool_sources':[pin(q) for q in sorted({Path(__file__).resolve(),SOURCE,Path(support.__file__).resolve(),*support.base.tools()},key=str)]};bid=w.digest(identity)
  (d/'gsc_declaration_namespace_build.h').write_text('#define NS_BUILD_ID "'+bid+'"\n#define NS_CONFIGURATION "'+identity['configuration']+'"\n#define NS_AVAILABLE 1\n');(d/'gsc_declaration_namespace_factory.inc').write_bytes(factory);(d/'dependencies').mkdir()
  for i,command in enumerate([*commands,link]):
   step=w.measure(command,d,'build-'+str(i),w.windows_api(),180);report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out'],'Actual whole production compile/link')
  capture=scope['capture'](d,False);report['inputs']={'identity':identity,'capture':capture,'binary':pin(d/'gsc-declaration-length.exe'),'runner':pin(__file__)}
  if a.asan:shutil.copy2(Path(cc).parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  packs=[pin(q) for q in sorted(a.main.glob('*.pk3'))];need(len(packs)==16,'Accepted local original16PK3 layout');matches=[]
  for pack in packs:
   with zipfile.ZipFile(pack['path']) as z:
    for name in z.namelist():
     if name.lower()=='xanim/ladder_climbup':matches.append((pack,name,z.read(name)))
  need(len(matches)==1,'Unique matching original XAnim');pack,name,data=matches[0];private=d/'original-xanim-private.bin';private.write_bytes(data);report['original_XAnim']={'PK3':pack,'entry':name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
  try:
   step=w.measure([str(d/'gsc-declaration-length.exe'),str(private)],d,'native',w.windows_api(),60);report['steps'].append(step);need(step['exit_code']==0 and not step['timed_out'] and not Path(step['stderr']).read_bytes(),'Actual native completion/ASan')
  finally:private.unlink(missing_ok=True)
  lines=Path(step['stdout']).read_text().splitlines();need([v.split(' ',1)[0] for v in lines]==['LENGTH_CASE']*54+['LENGTH_RESULT'],'Exact finite marker count/order');rows=[json.loads(v.split(' ',1)[1]) for v in lines];expected=[(stack,k,pc,rc) for stack in ('control','stack') for k,pc,rc in ([(0,pc,rc) for pc in (24,53,64) for rc in range(4)]+[(k,53,0) for k in range(2,17)])]
  for row,(stack,k,pc,rc) in zip(rows[:-1],expected):
   good=k in (0,12,13,15,16);need((row['backend'],row['case'],row['pc'],row['rc'])==(stack,k,pc,rc) and row['success']==good and row['outputs']==(2 if k==15 else int(good)),'Exact backend/profile/case outcome');need(row['bits']==(duration(row['frames'],row['fps'],rc) if good else 0),'Independent exact-rational duration bits');need(row['allocations']==row['frees'] and row['closes']==row['opens']-(k==2),'Owned resource cleanup')
  need(rows[-1]=={'status':'passed','cases':54,'actual_GAME_query_and_decoder':True,'genuine_GAME_authority':False},'Bounded native result');need(packs==[pin(q) for q in sorted(a.main.glob('*.pk3'))] and w.actual_src_tree()==identity['production_src_tree'],'Immutable original packs and frozen source')
  for item in [*identity['tool_sources'],identity['compiler'],identity['linker'],report['inputs']['binary']]:need(pin(item['path'])==item,'Frozen tools and binary')
  for record in capture:
   for item in record['inputs']:need(pin(item['path'])==item,'Frozen actual Source/Includes')
  report['validation']={'cases':rows[:-1],'result':rows[-1]};report['status']='passed'
 finally:save(d/'report.json',report)
 print(json.dumps({'status':report['status'],'cases':54,'configuration':identity['configuration'],'source':identity['production_src_tree']}))
if __name__=='__main__':main()
