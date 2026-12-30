"""Actual source service/CG trap/VM boundary; authored outer state/GAME leaves."""
from pathlib import Path
import json,shutil,hashlib,sys
e=Path(__file__).parent;base=e.parent/'iteration-0144/run_native_sound_client_test.py'
# Reuse the qualified actual VM/publication fixture generator and retained tests.
ns={'__file__':str(base),'__name__':'fixture_prepare'};exec(base.read_text().split('if a.asan:',1)[0],ns)
root,d,a,cc,w,fragment=[ns[x]for x in ['root','d','a','cc','w','fragment']]
t=(d/'retained_bank_test.inc').read_text();old='static int native_client_dispatch(const void*);';assert t.count(old)==1;t=t.replace(old,old+'\nstatic int native_source_dispatch(const void*,void*);')
old='assert(operation==C1NS_SYSCALL||operation==C1NE_SYSCALL||operation==C1NC_SYSCALL);';assert t.count(old)==1;t=t.replace(old,'assert(operation==C1NS_SYSCALL||operation==C1NE_SYSCALL||operation==C1NC_SYSCALL||operation==C1NF_SYSCALL);if(operation==C1NF_SYSCALL){const void*q;void*out;va_start(ap,operation);q=va_arg(ap,const void*);out=va_arg(ap,void*);va_end(ap);return native_source_dispatch(q,out);}')
(d/'retained_bank_test.inc').write_text(t)
t=base.with_name('native_sound_client_test.c').read_text();assert t.count('int main(void)')==1;t=t.replace('int main(void)','int retained_snapshot_main(void)');assert t.count('return result;\n}')==1;t=t.replace('return result;\n}','source_callback();return result;\n}');(d/'source_client_fixture.inc').write_text(t)
(d/'source_trap.inc').write_text(fragment(root/'src/cgame/cg_syscalls.c','trap_Cod1NativeEntitySourceRead'))
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
flags=['/nologo','/W4','/O2','/Oy-','/MT','/std:c11','/D_CRT_SECURE_NO_WARNINGS',*['/I'+str(root/x)for x in ['src/game','src/qcommon','src/server','src/client','src/cgame']],'/I'+str(d),*(['/fsanitize=address','/Zi']if a.asan else[])]
source=e/'native_entity_source_test.c';inputs=['src/game/bg_cod1_native_entity_source.h','src/server/sv_cod1_native_sound_entity.inc','src/client/cl_cod1_native_sound_entity.inc','src/cgame/cg_syscalls.c','src/game/bg_cod1_native_sound_resource.h'];receipt={'asan':a.asan,'status':'running','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'inputs':[dict(path=x,sha256=hashlib.sha256((root/x).read_bytes()).hexdigest())for x in inputs],'steps':[]}
try:
 for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\']),('run',[str(d/'test.exe')])]:
  step=w.measure(cmd,d,label,w.windows_api(),150);receipt['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']
 receipt['result']=(d/'run.stdout.log').read_text().strip();assert 'native full source groups;'in receipt['result'];receipt['status']='passed';print(receipt['result'])
finally:(d/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
