"""Verify an owned native campaign run locally without embedding user assets."""
from pathlib import Path
import hashlib,json,sys,re,runpy
root=Path('build/native-game-runtime').resolve()
docs=Path('docs/optimization/native-game-runtime/evidence')
source=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def digest(p):return pin(p.read_bytes())
def lf(p):return p.read_bytes().replace(b'\r\n',b'\n')
def prev(n,name):
    f=docs/('iteration-%04d'%n)/name
    m=read(f.parent/'MANIFEST.json')
    b=lf(f)
    assert pin(b)==m.get('files',m)[f.name],f
    return b
def previous(n,name):return json.loads(prev(n,name))
def put(p,d):p.write_bytes((json.dumps(d,indent=2,sort_keys=True)+'\n').encode())
w=root/'iteration-0595'
origin=root/'iteration-0593'
old=previous(593,'PAIR.json')
pair=read(w/'PAIR.json')
trial=pair['trial']
rdir=Path('build/native-campaign-runtime')/trial
assert pair['experiment']=='E0597' and trial=='e0597-natural-course'
game=root/pair['game_iteration']
assert game.parent==root and game.name=='iteration-0594'
approved=previous(594,'BUILD_INPUTS.json')
assert pair['candidate']==approved['source']['after']['sha256']
assert read(game/'BUILD_INPUTS.json')==approved and old['overlay']==read(origin/'observer/overlay.json')
assert pair['observer_iteration']==origin.name and pair['targets']==old['targets']
assert pair['overlay']['changes']==old['overlay']['changes']
assert old['overlay']['before']==approved['source']['before']
scan={p.relative_to(game/'candidate-src').as_posix():digest(p) for p in (game/'candidate-src/src').rglob('*') if p.is_file()}
def aggregate(mapping):return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
assert aggregate(scan)==approved['source']['after']
assert aggregate({**scan,**pair['overlay']['changes']})==pair['overlay']['after']
assert {n for n in pair['artifacts'] if pair['artifacts'][n]!=old['artifacts'][n]}=={'qagamex86.dll'}
assert prev(593,'controls.py').strip()==lf(source/'controls.py').strip()
assert approved['observed']['course']==20 and approved['observed']['prone']==24
assert pair['overlay']['before']==approved['source']['after']
assert len(pair['overlay']['changes'])==5
assert [pair['targets'][n]['tu'] for n in ('cgame','ui')]==[33,10]
assert [pair['targets'][n]['warnings'] for n in ('cgame','ui')]==[3,0]
assert 'GAME=85 CGAME=61 player=1568 usercmd=40' in (w/'ABI_PAIR.txt').read_text('utf-8-sig')
for f in ('inputs.py','controls.py','build.cmd','live.py','QUESTION.txt','PAIR.json','ABI_PAIR.txt','receipt.py'):
    assert lf(source/f).rstrip()==lf(w/f).rstrip(),f
for name,x in pair['targets'].items():
    deps=read(origin/(name+'-inputs.json'))
    assert not set(deps)&set(approved['source']['changes'])
    assert pin(json.dumps(deps,sort_keys=True,separators=(',',':')).encode())==x['revision_aware_inputs']
    for k,h in deps.items():
        path=origin/'observer/obj/inputs'/k if k in pair['overlay']['changes'] else game/'candidate-src'/k
        assert digest(path)==h,k
    for k,h in pair['overlay']['changes'].items():
        if k.startswith('src/'+name+'/'):assert k in deps and deps[k]==h
r=read(rdir/'report.json')
snap=[json.loads(line) for line in (w/'plan.txt').read_text(encoding="utf-8-sig").splitlines()]
assert snap[0]['status']=='launched' and snap[-1]['status']=='executed'
assert r['status']=='executed' and r['experiment']==pair['experiment'] and r['source_head']==pair['parent']
assert r['production_src_tree']=='3ceeb3d9e35de33e46a14e4a81128693cc2e243b'
assert r['diagnostic_scope']['candidate_sources']==pair['candidate'] and r['map']=='training'
assert r['command'][-2:]==['+spmap','training'] and r['command'].count('+spmap')==1
assert r['settings']['cg_e0330Route']=='maps/training.bsp'
assert r['settings']['ui_e0337ClickPregame']=='1' and r['settings']['sv_fps']=='20'
assert r['termination_reason']=='owned supervisor request'
assert r['process']['owned_child_reaped'] and r['process']['terminated']
assert r['owner']==snap[0]['owner'] and r['owner']['pid']>0
assert Path(r['owner']['image']).resolve()==(rdir/'runtime/WolfSP.exe').resolve()
assert len(snap)>=4
checks={k:r[k] for k in ('original_assets_unchanged','original_runtime_unchanged','runtime_unchanged','steam_inputs_unchanged','mesa_inputs_unchanged')}
assert all(v is True for v in checks.values())
inputs={v['name']:{k:v[k] for k in ('bytes','sha256')} for v in r['runtime_inputs']}
assert inputs==pair['artifacts']
for name,h in inputs.items():
    assert digest(rdir/'runtime'/name)==h
    if name in ('WolfSP.exe','qagamex86.dll'):assert h==approved['artifacts'][name]
    else:assert digest(origin/'observer/bin'/name)==h
for item in snap[1:-1]:
    assert item['status']=='running' and item['owner']==r['owner']
    modules={x['module']:x['sha256'] for x in item['loaded_modules']['modules']}
    for name in ('qagamex86.dll','uix86.dll','cgamex86.dll'):
        assert modules[name]==inputs[name]['sha256']
controls=w/'controls'
record=read(controls/'inputs.json')
rebuilt=runpy.run_path(str(source/'controls.py'),run_name='verify')['compose'](trial)
assert record['trial']==trial and record['changes']==['range_driver.py','send_route_step.py']
assert set(record['generated'])==set(rebuilt)
for k,raw in rebuilt.items():
    assert (controls/k).read_bytes()==raw and pin(raw)['sha256']==record['generated'][k]
console=rdir/'profile/main/console.log'
rows=console.read_bytes().decode('cp1252','replace').splitlines()
def matches(pat):return [(i,m) for i,l in enumerate(rows,1) if (m:=re.search(pat,l))]
def one(pat):
    answer=matches(pat)
    assert len(answer)==1,(pat,len(answer))
    return answer[0]
maps=[m[1] for i,m in matches(r'^Server: (\w+)')]
starts=[(i,int(m[1]))for i,m in matches(r'^\[GSC R77\] started at game time (\d+)ms')]
buttons=[i for i,m in matches(r'^\[E0337 UI\] stock pregame click start=1 pause=0 catcher=0')]
states={}
for i,m in matches(r'^\[E0330 OBJ\] seq=(\d+) index=(\d+) state=(\d+) '):
    seq,index,value=map(int,m.groups())
    x=states.setdefault(str(index),[])
    if not x or x[-1][2]!=value:x.append((i,seq,value))
assert all(any(v==3 for i,seq,v in states[str(k)]) for k in (1,2,3))
retained={f.name:digest(f) for f in [console,rdir/'report.json',w/'plan.txt',w/'driver-first.txt',w/'driver-first.err',w/'run.err',controls/'inputs.json',*sorted(controls.glob(trial+'-*.log'))]}
result=dict(experiment=pair['experiment'],parent=pair['parent'],source_set=approved['source']['after'],candidate_build=pair['game_iteration'],
    active_src=r['production_src_tree'],runtime_inputs=inputs,checks=checks,reaped=True,termination=r['termination_reason'],
    module_observations=len(snap)-2,maps=maps,starts=starts,stock_buttons=buttons,states=states,
    private_hashes=retained,performance_measured=False)

import zipfile
expected=previous(336,'NATURAL_CAMPAIGN.json')['e0330-full-continuous']
assets=Path(sys.argv[1])
scripts={}
for arch in sorted(assets.glob("pak*.pk3"),reverse=True):
    with zipfile.ZipFile(arch) as pack:
        for path in pack.namelist():
            k=path.casefold()
            if k in expected['original_roots'] and k not in scripts:
                scripts[k]=pack.read(path)
    if len(scripts)==3:break
assert {k:pin(v)['sha256'] for k,v in scripts.items()}==expected['original_roots']
mission=scripts['maps/pathfinder.gsc'].splitlines()
assert b'thread objectives();' in mission[70] and b'thread plane_intro();' in mission[73]
assert b'objective_add(0, "active",' in mission[1211] and b'objective_current(0);' in mission[1212]
result['original_roots']=expected['original_roots']

extra=sorted(w.glob('driver-*.txt'))+sorted(w.glob('driver-*.err'))
for f in extra:retained[f.name]=digest(f)
result['driver_outputs']=len(extra)
def input_log(tag):
    return (w/f'driver-{tag}.txt').read_text('utf-8-sig').splitlines()
def from_steps(tag):
    lines=input_log(tag)
    actions=[]
    for i in range(0,len(lines),2):
        m=re.fullmatch(r'Starting ([a-z0-9-]+), ordinary input',lines[i])
        assert m
        step=m[1]
        m=re.fullmatch('Completed driver stage '+step+' exit=(\\d+)',lines[i+1])
        assert m
        actions.append([step,int(m[1])])
    return actions
assert from_steps('first')==[['gate',0],['course',1]]
course_log=(controls/(trial+'-course.log')).read_text('utf-8-sig').splitlines()
assert course_log[-1].endswith('Objective 4 did not reach state 3')
assert input_log('course-check')[-1].startswith('Sample(seq=446, tick=254250,')
assert matches(r'^\[E0330 OBJ\] seq=446 index=4 state=4 ')

def course_owners(lines):
    order={141:"Davis",220:"Lawrence",221:"Mantarro",222:"Murphy",223:"Elder",224:"Ambrose",225:"Cline"}
    output=[]
    for slot,label in order.items():
        gen=1
        owner=f'{slot}/{gen}'
        selected=[(i,x) for i,x in enumerate(lines,1) if ('owner='+owner+' ') in x]
        def filter_rows(marker):return [i for i,x in selected if x.startswith(marker)]
        def indices(k):return filter_rows(f'[Training] {label} {k} ')
        def events(k):return filter_rows(f'[{label} dive] {k} ')
        samples=[]
        for i,x in selected:
            if x.startswith(f'[{label} route] ') and 'arrived=1' in x:
                m=re.search(r'tick=(\d+) .*notified=(\d+) ',x)
                if m:samples.append((i,int(m[1]),int(m[2])))
        assert len(indices('placed'))==1
        assert samples and samples==sorted(samples,key=lambda v:v[1])
        route={n:[i,t] for i,t,n in samples}
        assert len(route)==len(samples)
        assert all(n in route for n in (15,16,17,21,24)) and route[15][1]<route[16][1]<route[17][1]<route[21][1]<route[24][1]
        dive=[(i,x) for i,x in selected if x.startswith(f'[{label} dive] ')]
        assert len(dive)==9
        for offset in (0,3,6):
            (ai,a),(bi,b),(ci,c)=dive[offset:offset+3]
            assert ' start ' in a and ' gravity on ' in b and ' landed ' in c and ai<bi<ci<route[15][0]
            assert re.search(r'assignment=(\d+)',a)[1]==re.search(r'assignment=(\d+)',c)[1]
        assert len(indices('at ladder_down Begin'))==1
        assert route[17][0]<indices('at ladder_down Begin')[0]<route[24][0]
        output.append(dict(slot=slot,generation=gen,placed=indices('placed')[0],route_count=len(samples),
            key_notifications={str(n):route[n] for n in (15,16,17,21,24)},dive_starts=events('start'),
            landings=events('landed'),ladder_down=indices('at ladder_down Begin')))
    return output
actors=course_owners(rows[:next((i-1 for i,m in matches(r'^Server: us_intro$')),len(rows))])
assert len(actors)==7 and {a['route_count'] for a in actors}=={19}
assert all(len(a['dive_starts'])==len(a['landings'])==3 for a in actors)
prior_stop=previous(593,'ENTRY.json')['failed']
assert prior_stop['slot']==actors[1]['slot']==220 and prior_stop['generation']==actors[1]['generation']==1
assert prior_stop['script_line']==1062 and prior_stop['phase']==1 and prior_stop['leaf']==282
result.update(placed_course_actors=actors,previous_update_prone_refusal_repeated=False,
              update_prone_calls_measured=False,prone_clip_restarts_measured=False,
              down_ladder_event_actors=len(actors),landings=sum(len(a['landings']) for a in actors))

assert maps==['training'] and starts==[(1464,950)] and buttons==[1592]
assert not matches(r'^\[GSC R77\] (?:start|frame) failed:|^ERROR:|^----- Server Shutdown|^\[E0595 SCENE\]')
assert [states[str(k)][-1][2] for k in range(1,5)]==[3,3,3,4]
assert r['settings']['s_e0331Pcm']=='1'
assert old['artifacts']['WolfSP.exe']==approved['artifacts']['WolfSP.exe']
direct=one(r'^Initializing DirectSound$')[0]
assert rows[direct]=='failed' and not matches(r'^\[E0331 PCM\]|^\[sound completion\]|^\[E0331 CG_FINISH\]')
voice=[(i,*map(int,m.groups())) for i,m in matches(r'^\[E0331 CG_RECEIVE\] owner=(\d+) generation=(\d+) sequence=(\d+) time=(\d+) scope=(\d+)$')]
assert voice==[(1635,199,228,2,4034,0),(3163,223,1,95,49754,0),(3369,199,228,99,54833,0)]
emitted=[(i,*map(int,m.groups()[:3]),m[4]) for i,m in matches(r'^\[voice start\] owner=(\d+) tick=(\d+) seq=(\d+) alias=(\w+)$')]
assert emitted==[(1634,199,4000,2,'training_foley_start1'),(3157,223,49700,95,'training_elder1')]
fail=one(r'^\[R227\] sound completion failed: streamed voice duration/drain timed out; no dialog_done generated$')[0]
assert fail==6686
before=one(r'^\[E0330 ROUTE\] sample seq=277 time=125861 snap=125850 ')[0]
after=one(r'^\[E0330 ROUTE\] sample seq=278 time=126089 snap=126000 ')[0]
assert before<fail<after
assert all(a['key_notifications']['24'][0]<fail for a in actors)
assert len(extra)==10 and all(f.stat().st_size==0 for f in extra if f.suffix=='.err')
assert one(r'^\[E0330 ROUTE\] press seq=447 time=\d+ button=F duration=60$')[0]>fail
assert one(r'^\[E0330 ROUTE\] sample seq=459 .*snap=331650 ')[0]>fail
assert one(r'^\[E0330 OBJ\] seq=459 index=4 state=4 ')[0]>fail
def src(k):return (game/'candidate-src/src'/k).read_text('utf-8-sig')
assert 's_e0331Pcm' not in src('win32/win_snd.c')
assert 'if ( !SNDDMA_InitDS() )' in src('win32/win_snd.c')
dma=src('client/snd_dma.c')
offset=dma.index('r = SNDDMA_Init();')
assert offset<dma.index('if ( r )',offset)<dma.index('snd.s_soundStarted = 1;',offset)
assert '!snd.s_soundStarted' in src('client/snd_cod1_voice.inc').split('if(!input)return -1;r=*input;')[1].split('return -1;')[0]
voice_cg=(origin/'observer/obj/inputs/src/cgame/cg_cod1_voice.inc').read_text('utf-8-sig')
assert 'if(!scope||!CGV_Current(epoch,inc)||packet.sound.sound.sequence<=cgvSequence)return;' in voice_cg
assert 'C1N_MAX_DURATION_MS 120000' in src('game/bg_cod1_sound_notify.h')
assert 'now-pending->start>C1N_MAX_DURATION_MS+2000' in src('game/gsc_host/g_cod1_script_sound_notify_host.inc')
assert 'GscTestDrop();' in src('game/gsc_host/g_cod1_gsc_test.c').split('[R227] sound completion failed:')[1].splitlines()[0]
assert b'e0331Committed - e0331Cursor' in prev(329,'e0331_pcm.inc')
assert b's_e0331Pcm' in prev(329,'build_voice_engine.py')
result.update(status='TRAINING_VOICE_SCOPE_UNAVAILABLE',completed_training=False,briefing=False,pathfinder=False,
   course_goal_reached=False,retirement_not_observed=True,
   failed=dict(direct_sound_init_failed_line=direct+1,private_pcm_callback_present=False,
       cg_receive_line_owner_generation_sequence_time_scope=voice,voice_start_line_owner_tick_sequence_alias=emitted,
       completed_voices=0,timeout_line=fail,adjacent_client_snapshots=[125850,126000],actual_timeout_tick_unknown=True,
       first_elapsed_limit=122000,timeout_owner_not_logged=True,session_dropped=True),
   input_rechecks=dict(last_client_snapshot=331650,last_player_seq=459,after_route_failure=True,objective4_state=4))
put(w/'ENTRY.json',result)
print(maps,starts,buttons,fail,result['status'],len(actors),result['landings'],result['module_observations'])
