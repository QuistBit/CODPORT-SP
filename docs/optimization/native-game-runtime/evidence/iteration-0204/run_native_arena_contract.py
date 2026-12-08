"""Replace E0205's authored arena with the actual original MT allocator/free/init."""
from pathlib import Path
import argparse,sys,shutil,json,hashlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',required=True,type=Path);p.add_argument('--image',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);p.add_argument('--asan',action='store_true');a=p.parse_args();R=a.root.resolve();sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
from run_actor_eye_query_test import function
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();d=a.build_dir.resolve();d.mkdir(parents=True,exist_ok=False);E=Path(__file__).parent;prior=E.parent/'iteration-0203/config_owner_contract.c';cc=Path(shutil.which('cl.exe'));assert sha(a.image)=='16beb420c4da64f8a9a059d208fb08e766ec49965b5eebfac3fa9ac1def59375'
s=prior.read_text()
for signature in ['static unsigned __cdecl arena_alloc(','static void arena_free_body(','__declspec(naked)static void arena_free(','static void arena_reset(']:s=s.replace(function(s,signature).rstrip(),'')
s=s.replace('static void debug_leaf(', '#include "native_arena_boundary.inc"\nstatic void debug_leaf(',1).replace('next_unit,','').replace('fail_alloc,','').replace('pool=malloc(524288);','mt_data=malloc(0x80500);pool=mt_data?mt_data+0x308:NULL;').replace('bank=(void*)(image+', 'native_mt_load();bank=(void*)(image+',1)
s=s.replace('observed_old_id=old;set_bank(7,"beta",3);','old_generation=generation[old];observed_old_id=old;set_bank(7,"beta",3);').replace('bank[7]!=old&&!live_bytes[old]','!strcmp(row(bank[7])->data,"beta")&&(bank[7]!=old||generation[old]>old_generation)')
s=s.replace('fail_alloc=1;','fill_native_arena();').replace('set_bank(7,"fatal-new",3)','set_bank(7,exhausted_value,3)').replace('load_original(argv[1]);test_intern();','load_original(argv[1]);test_native_arena();test_intern();').replace('assert(groups==18)','assert(groups==32)').replace('free(pool);','assert(VirtualFree(mt_code,0,MEM_RELEASE));free(mt_data);').replace('full_game_initializations=0\\n','full_game_initializations=0 native_MT=CONNECTED capacity_units=65535 max_request=65535 reused_ID=OBSERVED\\n')
assert 'fail_alloc'not in s and 'next_unit'not in s
source=d/'native_arena_contract.c';source.write_text(s);shutil.copyfile(E/'native_arena_boundary.inc',d/'native_arena_boundary.inc');shutil.copyfile(E/'mt_relocations.inc',d/'mt_relocations.inc')
if a.asan:shutil.copyfile(cc.parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
flags=['/nologo','/W4','/we4013','/O2','/MT','/Gy','/Oy-','/fp:strict','/std:c11','/DWIN32','/D_CRT_SECURE_NO_WARNINGS',*(['/fsanitize=address','/Zi']if a.asan else[])]
r=dict(status='running',asan=a.asan,source_sha256=sha(source),runner_sha256=sha(Path(__file__)),prior_fixture_sha256=sha(prior),boundary_sha256=sha(E/'native_arena_boundary.inc'),relocations_sha256=sha(E/'mt_relocations.inc'),original_ENGINE_sha256=sha(a.image),steps=[],scope='Actual native MT size table/tree/init/alloc/free composed with E0205 complete native interner/reference/bank callers. Diagnostics/oversize reporting/VM nonlocal transfer/reset/tail remain authored, outside-VM failure flag0. Original code is not ASan-instrumented. No connected port runtime or full map/server/GSC lifecycle acceptance.')
try:
 for label,cmd in [('compile',[str(cc),*flags,str(source),'/Fe:'+str(d/'test.exe'),'/Fo:'+str(d/'test.obj'),'/link','/OPT:REF']),('run',[str(d/'test.exe'),str(a.image.resolve())])]:
  step=w.measure(cmd,d,label,w.windows_api(),120);r['steps'].append(step);assert not step['exit_code']and not step['timed_out']and step['owned_child_reaped']and not Path(step['stderr']).read_bytes(),step
 r['result']=(d/'run.stdout.log').read_text();assert 'PASS CONFIG_OWNER groups=32 native_config_slots=2048 empty_ref_word=2047'in r['result']and 'native_MT=CONNECTED capacity_units=65535 max_request=65535 reused_ID=OBSERVED'in r['result'];assert 'C4013'not in(d/'compile.stdout.log').read_text(errors='replace');r['status']='passed';print(r['result'])
finally:(d/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
