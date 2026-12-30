"""Actual source classification/journal/live VM with retained source/context cases."""
from pathlib import Path
import json,shutil,hashlib,sys
e=Path(__file__).parent;base=e.parent/'iteration-0155/run_native_source_context.py';ns={'__file__':str(base),'__name__':'fixture_prepare'};exec(base.read_text().split('\nif a.asan:shutil.copyfile',1)[0],ns)
root,d,a,cc,w,fragment=[ns[x]for x in ['root','d','a','cc','w','fragment']]
p=d/'source_client_fixture.inc';t=p.read_text();needle='#include \"cg_cod1_native_sound_entity.inc\"';assert t.count(needle)==1;p.write_text(t.replace(needle,'static int CG_Cod1NativeSnapshotContext(const centity_t*c,c1nfQuery_t*q,c1nfSource_t*v){(void)c;(void)q;(void)v;return 0;}\n'+needle))
p=d/'retained_source_fixture.inc';t=p.read_text();old='memset(C1NE_Find(q.entity),0,sizeof(C1NERow));out=poison;unchanged(&n,&out,&poison);assert(!readCalls);';assert t.count(old)==1;t=t.replace(old,'memset(C1NE_Find(q.entity),0,sizeof(C1NERow));out=poison;assert(source_read(&n,&out)&&out.kind==C1NF_UNOWNED&&C1NF_SourceValid(&n,&out)&&!readCalls);');t=t.replace('context_callback();','context_callback();if(sourceBorrow&&sourceMode==99)assert(C1NE_Advance());');p.write_text(t)
t=base.with_name('native_source_context_test.c').read_text();assert t.count('int main(void)')==1;(d/'retained_context_fixture.inc').write_text(t.replace('int main(void)','int retained_context_main(void)'))
p=d/'retained_bank_test.inc';text=p.read_text();needle='#include "sv_cod1_native_sound_entity.inc"';assert text.count(needle)==1
hooks='static int voiceClearCalls,voiceRetireCalls;static c1neReceipt_t voiceRetired;\nvoid S_Cod1NativeVoiceClear(void){int i;for(i=0;i<C1NE_CAPACITY;i++)assert(!c1neRows[i].active);voiceClearCalls++;}\nvoid S_Cod1NativeVoiceRetire(const c1neReceipt_t*key){assert(key&&!C1NE_Find(key->entity));voiceRetired=*key;voiceRetireCalls++;}\n'
p.write_text(text.replace(needle,needle+'\n'+hooks))
(d/'classification_prior.inc').write_text((e.parent/'iteration-0157/source_classification_test.c').read_text().replace('int main(void){','static int ClassificationMain(void){'))
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
flags=['/nologo','/W4','/O2','/Oy-','/MT','/std:c11','/D_CRT_SECURE_NO_WARNINGS',*['/I'+str(root/x)for x in ['src/game','src/qcommon','src/server','src/client','src/cgame']],'/I'+str(d),*(['/fsanitize=address','/Zi']if a.asan else[])]
source=e/'retirement_source_test.c';inputs=['src/game/bg_cod1_native_entity_source.h','src/server/sv_cod1_native_sound_entity.inc','src/client/cl_cod1_native_sound_entity.inc','src/cgame/cg_cod1_native_sound_entity.inc'];r=dict(status='running',asan=a.asan,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),inputs=[dict(path=x,sha256=hashlib.sha256((root/x).read_bytes()).hexdigest())for x in inputs],steps=[])
try:
 for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d)+'\\']),('run',[str(d/'test.exe')])]:
  step=w.measure(cmd,d,label,w.windows_api(),150);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']
 r['result']=(d/'run.stdout.log').read_text().strip();assert 'RETIREMENT_SOURCE groups=2 passed'in r['result'];assert not(d/'run.stderr.log').read_bytes();r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
