"""Bounded real ENGINE early-adapter observation; private raw resources/logs."""
import importlib.util,json,hashlib,shutil,subprocess,sys,re
from pathlib import Path
R=Path(r'C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime');S=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'tools/tests'));import run_gsc_float32_randomfloat_test as w
OLD=S.parent/'iteration-0039/run_float32_randomfloat_engine_probe_v2.py'
assert hashlib.sha256(OLD.read_bytes()).hexdigest()=='2ef618c363129d4b26c508df56d4d85eb7a1c8e3a86d442d6ee6ffe2499ade3b'
spec=importlib.util.spec_from_file_location('e72_owned',OLD);old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
pin=lambda p:{'path':str(Path(p).resolve()),'bytes':Path(p).stat().st_size,'sha256':hashlib.sha256(Path(p).read_bytes()).hexdigest()}
game=Path(r'C:/Program Files (x86)/Steam/steamapps/common/Call of Duty')
dll=R/'build/native-game-runtime/iteration-0070/windows-x86/bin/qagamex86.dll'
out=R/'build/native-campaign-runtime/e0072/automatic-early';assert not out.exists()
assert w.git_output('branch','--show-current')=='optimization/native-game-runtime'
assert w.git_output('rev-parse','HEAD')=='73d0489075d7622ea54ffac69713749b059cec13'
src=w.actual_src_tree();report0=json.loads((R/'build/native-game-runtime/iteration-0070/provider-plain-v1/report.json').read_text());assert src==report0['inputs']['identity']['production_src_tree']
assert pin(old.ENGINE)['sha256']==old.ENGINE_SHA and pin(old.GENERAL)['sha256']==old.GENERAL_SHA
old.require_x86(dll);old.require_x86(old.ENGINE)
for name in ['g_cod1_declaration_namespace.inc','g_cod1_declaration_trees.h','g_cod1_early_program_handoff.inc']:
 assert (R/'src/game/gsc_host'/name).read_bytes()==(R/'build/native-game-runtime/iteration-0070/windows-x86/obj/inputs/src/game/gsc_host'/name).read_bytes()
assert not [p for p in (game/'Main').rglob('*')if p.is_file()and p.suffix.lower()in('.gsc','.atr','.bsp')]
before=old.original_pins(game);assert len(before)==16
out.mkdir(parents=True);runtime=out/'runtime';profile=out/'profile';runtime.mkdir();(profile/'main').mkdir(parents=True)
for name,source in [('WolfSP.exe',old.ENGINE),('qagamex86.dll',dll)]:shutil.copyfile(source,runtime/name);assert pin(source)['sha256']==pin(runtime/name)['sha256']
settings=json.loads(old.GENERAL.read_text());settings.update(g_cod1GscFloat32RandomFloat='1',g_cod1GscDeclarationTrees='"*"',g_cod1GscMoveDelta='1',g_cod1GscTestScript='maps/training.gsc')
text='\n'.join('set '+k+' '+v for k,v in settings.items())+'\necho NGR72_BEFORE_MAP\nspmap training\necho NGR72_AFTER_MAP\necho NGR72_COMPLETED\nquit\n'
cfg=profile/'main/ngr72.cfg';cfg.write_text(text,encoding='ascii');(profile/'main/wolfconfig.cfg').write_text('// Isolated E0072 observation.\n',encoding='ascii')
command=[str(runtime/'WolfSP.exe')]
for k,v in dict(dedicated='1',fs_basepath=str(profile),fs_homepath=str(profile),fs_cdpath=str(game),fs_game='main',vm_game='0',logfile='2',com_introplayed='1').items():command+=['+set',k,v]
command+=['+exec',cfg.name];assert len(subprocess.list2cmdline(command[1:]).encode('mbcs'))<1024
frozen=[pin(x)for x in [__file__,OLD,old.ENGINE,dll,old.GENERAL,cfg,runtime/'WolfSP.exe',runtime/'qagamex86.dll']]
report=dict(schema=1,experiment='E0072',question='Does genuine GameInit/prepass select the automatic provider, and can current original graph reach postlink intake?',production_src_tree=src,source_HEAD=w.git_output('rev-parse','HEAD'),status='prepared',process={},original_PK3_before=before,inputs=frozen,settings=settings,command=command,GAME_world_acceptance=False,full_training=False,original_resources_published=False)
try:
 old.run_owned(command,runtime,out,45,report['process']);report['status']='executed'
 assert report['process']['reaped'] and not report['process']['timed_out'] and report['process']['exit_code']==0
 assert old.original_pins(game)==before and w.actual_src_tree()==src and all(pin(x['path'])==x for x in frozen)
 data=(profile/'main/rtcwconsole.log').read_bytes()
 report['safe_observed']={'provider_selected':bool(re.search(rb'\[NGR72\] REQUIRED_PROVIDER selected=1 epoch=\d+ receipt=\d+ early=1 catalogs_pending=1',data)),
  'resources':[{'tree':x[0].decode('ascii'),'bytes':int(x[1]),'fnv':x[2].decode('ascii')}for x in re.findall(rb'\[NGR72\] REQUIRED_RESOURCE tree=([a-z0-9_]{1,63}) bytes=(\d+) fnv=([0-9a-f]{8})',data)],
  'R129_selected':b'[R129] GetMoveDelta bank/provider selected early=1'in data,
  'markers':{m:m.encode()in data for m in ['NGR72_BEFORE_MAP','NGR72_AFTER_MAP','NGR72_COMPLETED']}}
 report['private_raw_logs']=[pin(x)for x in [out/'stdout.log',out/'stderr.log',profile/'main/rtcwconsole.log']if x.is_file()]
 report['post_pins_unchanged']=True
finally:
 (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'status':report['status'],'process':{k:report['process'].get(k)for k in ['exit_code','timed_out','reaped','wall_seconds','cpu_seconds']},'safe_observed':report.get('safe_observed'),'report':pin(out/'report.json')}))
