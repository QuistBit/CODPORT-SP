"""E0667. Verify the isolated Training queue on the E0666 GAME."""
from pathlib import Path
import json,sys,hashlib,subprocess,re,shutil,struct,os
if not __debug__:raise RuntimeError('checks required')
root=Path.cwd()
ev=root/'docs/optimization/native-game-runtime/evidence'
w=root/'build/native-game-runtime/iteration-0665'
base=w.parent/'iteration-0301/game/windows-x86'
obj=base/'obj/game'
tree=base/'obj/inputs'
companion=w.parent/'delivery-fa1c2ac'
parent='fec10e0ab8d566401efcc79c91af0cceeef19648'
original='136ba3d3267c61b9bd5e00014de171c0ce730218'
host='src/game/gsc_host/g_cod1_entity_host.c'
aim,weight='src/game/gsc_host/g_cod1_actor_aim_at_pos.inc','src/qcommon/cod1_actor_aim_weight14.h'
test='tools/tests/xanim_commands_test.c'
def git(*a):return subprocess.check_output(['git',*a])
def rev(value):return git('rev-parse',value).decode().strip()
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def seal(p):return pin(p.read_bytes())
def aggregate(m):return pin(json.dumps(m,sort_keys=True,separators=(',',':')).encode())
def lf(b):return b.replace(b'\r\n',b'\n')
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def put(p,b):
    if p.exists():assert p.read_bytes()==b,p
    else:
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
def write(p,m):put(p,(json.dumps(m,indent=2,sort_keys=True)+'\n').encode())

import runpy,argparse
which=sys.argv[1]
assert which in ('candidate',)
side=w/which
pair=read(side/'PAIR.json')
assert pair['side']==which and pair['experiment']=='E0667'
assert pair['parent']==rev('HEAD')==rev('origin/optimization/native-game-runtime')==parent
assert not git('status','--porcelain')
assert pin(lf((w/'LIVE_QUESTION.txt').read_bytes()))==pair['question']
assert pair['production_src_tree']==rev('HEAD:src')
assert pair['candidate']==rev('HEAD:src')
assert pair['trial']=='e0667-training-bound'
assert pair['settings']==dict(cg_e0330Route='maps/training.bsp',s_e0331Pcm='1',ui_e0337ClickPregame='1',cl_anglespeedkey='0.1',g_debugMove='2')
s=ev/'iteration-0315/run_partial_child.py'
assert pin(lf(s.read_bytes()))==read(s.parent/'MANIFEST.json')['files'][s.name]
earlier=runpy.run_path(str(s))
native=earlier['native']
out=root/'build/native-campaign-runtime'/pair['trial']
commands=out.with_name(out.name+'-commands')
manifest=out.with_name(out.name+'-build-manifest.json')
assert not any(k.exists() for k in (out,commands,manifest))
files=[root/pair['files'][k] for k in ('WolfSP.exe','qagamex86.dll','cgamex86.dll','uix86.dll')]
assert {k.name:seal(k) for k in files}==pair['artifacts']
assert seal(files[1])['sha256']=='7917dfa1c225fb0d071ccf9ce3a00e03967b2b71fa69ad75e85907ff55399060'
assert seal(files[2])==read(w/'CGAME.json')['dll'] and seal(w/'CGAME.json')==pair['observer_receipt']
write(manifest,dict(status='passed',production_src_tree=pair['production_src_tree'],variant_src_tree=pair['candidate'],
    binaries=[dict(**native.pin(p),name=p.name) for p in files],side=which,
    scope='E0666 ordinary GAME, scoped E0337 input controller checked against maps/training.bsp',
    source_head=parent,recipe=pin(lf((side/'PAIR.json').read_bytes()))))
config=argparse.Namespace(case='port',experiment='E0667',capture_crash=False,record_events=False,
    steam_dir=None,mesa_extension_max_year=None,
    mesa_manifest=root/'build/native-campaign-runtime/dependencies/mesa-26.3.1-msvc/mesa-wgl-x86-manifest.json',
    test_mouse_controls=False,test_mouse_preset='basic',out=out,map='training',menu=False,
    seconds=5400,build_manifest=manifest,assets_manifest=ev/'iteration-0049/map-process-report.json')
plan=native.make_plan(config)
assert plan['command'][-2:]==['+spmap','training'] and plan['settings']['sv_fps']=='20'
for key,value in pair['settings'].items():
    assert key not in plan['settings']
    plan['command'][-2:-2]=['+set',key,value]
    plan['settings'][key]=value
assert len(subprocess.list2cmdline(plan['command'][1:]).encode('mbcs'))<1024
plan['diagnostic_scope']=dict(question='Does the map guard prevent post-Training playback while preserving all 11 Training objectives?',
      candidate_sources=pair['candidate'],side=which,command_files=str(commands),profile='ordinary',
      expected='Inspect all 11 Training objectives, normal release, Next Level, input isolation, 20 replies and actual Pathfinder startup.',
      outside_scope='Speed, package acceptance, saves and progress beyond the observed sequence.')
commands.mkdir()
sys.stdin=earlier['CommandFiles'](commands)
native.run(plan)
