"""Actual typed source/CG native CNC/VM boundary; authored outer state/GAME leaves."""
from pathlib import Path
import json,shutil,hashlib,sys
e=Path(__file__).parent;base=e.parent/'iteration-0153/run_native_entity_source.py'
ns={'__file__':str(base),'__name__':'fixture_prepare'};exec(base.read_text().split('if a.asan:shutil.copyfile',1)[0],ns)
root,d,a,cc,w,fragment=[ns[x]for x in ['root','d','a','cc','w','fragment']]
t=base.with_name('native_entity_source_test.c').read_text();assert t.count('int main(void)')==1;t=t.replace('int main(void)','int retained_source_main(void)');assert t.count('static void source_callback(void){')==1;t=t.replace('static void source_callback(void){','static void source_callback(void){context_callback();');(d/'retained_source_fixture.inc').write_text(t)
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
flags=['/nologo','/W4','/O2','/Oy-','/MT','/std:c11','/D_CRT_SECURE_NO_WARNINGS',*['/I'+str(root/x)for x in ['src/game','src/qcommon','src/server','src/client','src/cgame']],'/I'+str(d),*(['/fsanitize=address','/Zi']if a.asan else[])]
source=e/'native_source_context_test.c';inputs=['src/game/bg_cod1_native_sound_client.h','src/game/bg_cod1_native_sound_bind.h','src/client/cl_cod1_native_sound_entity.inc','src/cgame/cg_cod1_native_sound_entity.inc','src/cgame/cg_syscalls.c','src/game/bg_cod1_native_sound_resource.h'];receipt={'asan':a.asan,'status':'running','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'inputs':[dict(path=x,sha256=hashlib.sha256((root/x).read_bytes()).hexdigest())for x in inputs],'steps':[]}
# Only a size expression uses this header; the real binding path is a separate
# retained regression because its embedded CNC request layout also changes.
t=source.read_text();assert '#include "retained_source_fixture.inc"'in t
try:
 for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\']),('run',[str(d/'test.exe')])]:
  step=w.measure(cmd,d,label,w.windows_api(),150);receipt['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']
 receipt['result']=(d/'run.stdout.log').read_text().strip();assert 'native full-source CNC groups;'in receipt['result'];receipt['status']='passed';print(receipt['result'])
finally:(d/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
