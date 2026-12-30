"""Real public Session + both VM executors, actual GAME row/fences/router."""
import argparse,hashlib,json,os,re,shutil,sys
from pathlib import Path
import run_factory_frame as f
ROOT=f.ROOT;w=f.w

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--proposal-root',type=Path,required=True);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve();o=a.proposal_root.resolve();e=Path(__file__).parent
 if os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86' or not d.is_relative_to(ROOT/'build/native-game-runtime')or(d.exists()and any(d.iterdir())):p.error('Fresh MSVC x86 private directory required')
 d.mkdir(parents=True);(d/'dependencies').mkdir();pins=f.prepare(d,o)
 g=o/'src/game/cod1_gsc';text=(g/'gsc_session.c').read_text();name='gsc_session_create_with_dynamic_randomfloat';match=re.search(r'^GscSession\s*\*'+name+r'\((.*?)\)\s*\{',text,re.M|re.S);w.require(match is not None,'Exact public Session constructor')
 names=[re.search(r'([A-Za-z_]\w*)\s*$',v).group(1)for v in match[1].split(',')]
 values={'host':'&host','entities':'&entities','access':'&access','controls':'&controls','native_queries':'&native','console':'&console','randomfloat':'&randomfloat','err':'error','cap':'sizeof(error)'}
 ctor='static GscSession*note_create(void){GscSessionHost host={1,NULL,note_read,note_release,note_fog};GscEntityHost entities={NULL,note_lookup,note_record,note_live};GscEntityAccessHost access={0};GscEntityControlHost controls={0};GscSessionNativeQueryHost native={NULL,note_query};GscSessionConsoleHost console={NULL,note_gate,note_emit,note_emit};GscSessionRandomFloatHost randomfloat={NULL,note_draw};controls.setorigin=note_record;return '+name+'('+','.join(values.get(n,'NULL')for n in names)+');}\n'
 (d/'state_session_constructor.inc').write_text(ctor);pins.append({'source':w.pin(g/'gsc_session.c'),'signature':match[0],'parameters':names,'arguments':[values.get(n,'NULL')for n in names]})
 cc=Path(shutil.which('cl'));ld=Path(shutil.which('link'));ref=json.loads(w.REFERENCE.read_text());w.require(w.sha(cc)==ref['compiler']['sha256']and w.sha(ld)==ref['linker']['sha256'],'Accepted exact tools')
 lib=next(Path(q)/'kernel32.lib'for q in os.environ['LIB'].split(';')if(Path(q)/'kernel32.lib').is_file());sources=[e/'state_notify_test.c',g/'gsc_fixture.c',g/'gsc_session.c',g/'gsc_native_imports.c']
 flags=['/nologo','/c','/O2','/Ob1','/Oy-','/MD','/GS','/Gy','/W3','/fp:precise','/TC','/std:c11','/arch:SSE2','/DWIN32','/DCOD1_GSC_TEST_WIP=1','/DCOD1_GSC_R216_GAMEPLAY_WIP=1','/DNDEBUG','/D_CRT_SECURE_NO_WARNINGS','/I'+str(o/'src/game'),'/I'+str(o/'src/game/gsc_host'),'/I'+str(g),'/I'+str(d)]+(['/fsanitize=address','/Zi']if a.asan else['/GL'])
 commands=[[str(cc),*flags,str(q),'/Fo:'+str(d/(q.stem+'.obj')),'/sourceDependencies',str(d/'dependencies')]for q in sources]
 commands+=[[str(ld),'/NOLOGO','/MACHINE:X86','/SUBSYSTEM:CONSOLE','/DYNAMICBASE:NO','/INCREMENTAL:NO','/STACK:8388608',*[str(d/(q.stem+'.obj'))for q in sources],str(lib),'/OUT:'+str(d/'state.exe'),'/OPT:REF',*(['/DEBUG']if a.asan else['/LTCG'])],[str(d/'state.exe')]]
 report={'status':'running','source_HEAD':w.git_output('rev-parse','HEAD'),'production_src_tree':w.actual_src_tree(),'sources':[w.pin(q)for q in sources],'runner':w.pin(__file__),'actual_functions':pins,'compiler':w.pin(cc),'linker':w.pin(ld),'commands':commands,'steps':[],'actual_public_Session_load_start_notify_advance':True,'executors':2,'production_applied':False,'genuine_GAME':False,'authored_leaves':['map epoch/phase/cursor','metadata and model resource data','entity allocation and faulting validation host','bootstrap/renderer/loader/CM not executed']}
 try:
  if a.asan:shutil.copy2(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
  for k,cmd in enumerate(commands):
   step=w.measure(cmd,d,'step-'+str(k),w.windows_api(),240);report['steps'].append(step);w.require(step['exit_code']==0 and not step['timed_out'],'Compile/link/actual Session notify probe')
  output=Path(report['steps'][-1]['stdout']).read_text();w.require(output.strip()=='STATE_NOTIFY_RESULT cases=46 passed executors=2 genuine_GAME=0 actual_Session=1','Complete actual Session case matrix');w.require(not Path(report['steps'][-1]['stderr']).read_bytes(),'No unexpected output/ASan')
  for step in report['steps'][:4]:w.require('C4013'not in Path(step['stdout']).read_text(errors='replace'),'No missing prototype')
  deps=[json.loads(q.read_text(encoding='utf-8-sig'))for q in(d/'dependencies').glob('*.json')];w.require(len(deps)==4,'Four actual dependency records')
  report.update(status='passed',cases=46,output=output,binary=w.pin(d/'state.exe'),dependencies=deps,inputs=[w.pin(q)for q in sorted({q for dep in deps for q in dep['Data']['Includes']})]);w.require(w.actual_src_tree()==report['production_src_tree'],'Active source unchanged');print(output,end='')
 finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
