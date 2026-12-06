"""Reproduce current parser HOLD on pinned original loaded turret aliases."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,sys,zipfile
R=Path(__file__).resolve().parents[5];E=Path(__file__).parent
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--game-main',type=Path,default=Path(r'C:/Program Files (x86)/Steam/steamapps/common/Call of Duty/Main'));p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve();asan=a.asan;label='asan'if asan else'plain'
if os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86' or not d.is_relative_to(R/'build/native-game-runtime')or(d.exists()and any(d.iterdir())):p.error('Fresh private build directory and MSVC x86 console required')
d.mkdir(parents=True);(d/'dependencies').mkdir();cc=Path(shutil.which('cl'));link=Path(shutil.which('link'));ref=json.loads(w.REFERENCE.read_text());assert w.sha(cc)==ref['compiler']['sha256']and w.sha(link)==ref['linker']['sha256']
row={'archive':str(a.game_main/'pak1.pk3'),'entry':'soundaliases/iw_sound.csv','sha256':'5fc788128d85ac7199b9e80462d09259d580d6d0b0063326c46eb993b8ce4c3b'}
with zipfile.ZipFile(row['archive'])as z:data=z.read(row['entry'])
assert hashlib.sha256(data).hexdigest()==row['sha256'];resource=d/'original-private.csv';resource.write_bytes(data)
source=E/'loaded_alias_hold_test.c';flags=['/nologo','/c','/O2','/Ob1','/Oy-','/MD','/GS','/Gy','/W3','/fp:precise','/TC','/std:c11','/arch:SSE2','/DWIN32','/DNDEBUG','/D_CRT_SECURE_NO_WARNINGS','/I'+str(R/'src/game')]+(['/fsanitize=address','/Zi']if asan else['/GL'])
lib=next(Path(q)/'kernel32.lib'for q in os.environ['LIB'].split(';')if(Path(q)/'kernel32.lib').is_file());commands=[[str(cc),*flags,str(source),'/Fo:'+str(d/'test.obj'),'/sourceDependencies',str(d/'dependencies')],[str(link),'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/DYNAMICBASE:NO','/INCREMENTAL:NO','/STACK:8388608',str(d/'test.obj'),str(lib),'/OUT:'+str(d/'test.exe'),'/OPT:REF',*(['/DEBUG']if asan else['/LTCG'])],[str(d/'test.exe'),str(resource)]]
report={'status':'running','source_HEAD':w.git_output('rev-parse','HEAD'),'production_src_tree':w.actual_src_tree(),'source':w.pin(source),'runner':w.pin(__file__),'compiler':w.pin(cc),'linker':w.pin(link),'commands':commands,'steps':[],'original_resource':{'archive':w.pin(row['archive']),'entry':row['entry'],'bytes':len(data),'sha256':row['sha256']},'raw_resource_published':False,'native_playback':False}
try:
 if asan:shutil.copy2(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
 for k,cmd in enumerate(commands):
  step=w.measure(cmd,d,'step-'+str(k),w.windows_api(),180);report['steps'].append(step);assert step['exit_code']==0 and not step['timed_out']and step['owned_child_reaped']
 output=Path(report['steps'][-1]['stdout']).read_text();assert output.strip()=='LOADED_ALIAS_HOLD_RESULT cases=4 passed original_CSV=1 native_playback=0'and not Path(report['steps'][-1]['stderr']).read_bytes()
 deps=[json.loads(p.read_text(encoding='utf-8-sig'))for p in(d/'dependencies').glob('*.json')];assert len(deps)==1
 report.update(status='passed',cases=4,output=output,binary=w.pin(d/'test.exe'),dependencies=deps,inputs=[w.pin(q)for q in deps[0]['Data']['Includes']]);assert w.actual_src_tree()==report['production_src_tree']
finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'status':report['status'],'cases':report.get('cases'),'configuration':label}))
