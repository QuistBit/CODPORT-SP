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
w=root/'iteration-0596'
origin=root/'iteration-0593'
old=previous(593,'PAIR.json')
pair=read(w/'PAIR.json')
trial=pair['trial']
rdir=Path('build/native-campaign-runtime')/trial
assert pair['experiment']=='E0598' and trial=='e0598-natural-pcm'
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
before=previous(595,'PAIR.json')
assert {n for n in pair['artifacts'] if pair['artifacts'][n]!=before['artifacts'][n]}=={'WolfSP.exe'}
assert pair['overlay']==before['overlay']
assert previous(595,'ENTRY.json')['failed']['completed_voices']==0
audio=runpy.run_path(str(source/'dma.py'),run_name='verify')
assert pair['diagnostic_engine']==dict(base='E0591',pcm=digest(w/'PCM.json'),dma=digest(w/'DMA.json'))
assert pair['artifacts']['WolfSP.exe']==audio['record']['engine']
assert before['artifacts']['WolfSP.exe']==audio['record']['base_engine']
assert audio['test']['per_case_frames']==384
assert approved['observed']['course']==20 and approved['observed']['prone']==24
assert pair['overlay']['before']==approved['source']['after']
assert len(pair['overlay']['changes'])==5
assert [pair['targets'][n]['tu'] for n in ('cgame','ui')]==[33,10]
assert [pair['targets'][n]['warnings'] for n in ('cgame','ui')]==[3,0]
assert 'GAME=85 CGAME=61 player=1568 usercmd=40' in (w/'ABI_PAIR.txt').read_text('utf-8-sig')
for f in ('inputs.py','controls.py','build.cmd','live.py','QUESTION.txt','PAIR.json','ABI_PAIR.txt','receipt.py','pcm.py','pcm.cmd','entry.c','probe.cmd','dma.py','PCM.json','DMA.json','reused.json'):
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
    if name=='qagamex86.dll':assert h==approved['artifacts'][name]
    elif name=='WolfSP.exe':assert h==digest(w/'pcm/bin/WolfSP.exe')
    else:assert digest(origin/'observer/bin'/name)==h
assert len(snap)==8
assert r['process']==snap[-1]['process'] and digest(rdir/'report.json')['sha256']==snap[-1]['report']['sha256']
assert all(a['elapsed_seconds']<b['elapsed_seconds'] for a,b in zip(snap[1:-2],snap[2:-1]))
for n,item in enumerate(snap[1:-1]):
    assert item['status']=='running' and item['owner']==r['owner']
    modules={x['module']:x['sha256'] for x in item['loaded_modules']['modules']}
    present={k for k in modules if k in inputs}
    assert present==({'uix86.dll'} if n==5 else {'qagamex86.dll','uix86.dll','cgamex86.dll'})
    for name in present:assert modules[name]==inputs[name]['sha256']
controls=w/'controls'
record=read(controls/'inputs.json')
rebuilt=runpy.run_path(str(source/'controls.py'),run_name='verify')['compose'](trial)
assert record['trial']==trial and record['changes']==['range_driver.py','send_route_step.py']
assert set(record['generated'])==set(rebuilt)
original=runpy.run_path(str(origin/'controls.py'),run_name='verify')['compose'](trial)
assert {k for k in rebuilt if rebuilt[k]!=original[k]}=={'range_driver.py'}
guard=b'        if b"[R227] sound completion failed:" in self.tail():\n            raise RuntimeError("The supervised game already closed the session at R227")\n'
assert rebuilt['range_driver.py'].count(guard)==1 and rebuilt['range_driver.py'].replace(guard,b'')==original['range_driver.py']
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
    module_observations=len(snap)-2,complete_trios=5,last_sample_after_shutdown='uix86.dll',maps=maps,starts=starts,stock_buttons=buttons,states=states,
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

def validate_preview():
    preview=source/'DELIVERY.json'
    deliver=root/'delivery-20261216-E0596'
    assert lf(preview)==lf(deliver/'delivery.json')
    publication=read(preview)
    assert publication['archive']=='CODPORT-SP-E0596-Proton-Windows-x86.zip'
    assert publication['evidence_revision']==pair['parent']
    assert publication['candidate']==approved['source']['after']
    assert publication['tu']==299 and publication['crc'] and publication['unpacked_equal']
    assert publication['private_preview'] and not any(publication[n] for n in ('commercial_assets','public_download','game_started_for_packaging','proton_tested'))
    assert publication['modules']==dict(approved['artifacts'],**{'soft_oal.dll':dict(bytes=4071950,sha256='606cf8b4c22c7ae00813585279ac045115907bc66d1483eb26355907021ea4b0')})
    actual=deliver/publication['archive']
    assert digest(actual)==dict(bytes=publication['bytes'],sha256=publication['sha256'])
    assert publication['sha256']=='bf53eb9ef0c5e21faf160e42a0d9f68a7f2f9c99eb70fd34199e68f938b6e2ce'
    with zipfile.ZipFile(actual) as z:
        assert len(z.namelist())==publication['files']==17 and z.testzip() is None
        assert {k for k in z.namelist() if k.endswith(('.dll','.exe'))}==set(publication['modules'])
        for k,h in publication['modules'].items():
            assert pin(z.read(k))==h==digest(deliver/'unpacked'/k)
    return dict(name=actual.name,**digest(actual))
result['private_preview']=validate_preview()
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

map_rows=[i for i,m in matches(r'^Server: (\w+)')]
def scope_rows(start,end,expression):
    return [(i,m) for i,m in matches(expression) if start<i<end]
def scoped(start,end,expression):
    rows=scope_rows(start,end,expression)
    assert len(rows)==1,(start,end,expression,len(rows))
    return rows[0]
def briefing(first,last):
    voices=scope_rows(first,last,r'voice start.*owner=0 tick=(\d+) seq=(\d+) alias=us_introbrief_foley(\d+)\b')
    done=scope_rows(first,last,r'sound completion.*owner=0 tick=(\d+) seq=(\d+) event=sounddone woken=(\d+)')
    catalog=[int(m[3]) for i,m in voices]
    assert catalog==[v['alias'] for v in expected['authored_sounds']]==list(range(1,8))+list(range(10,23))
    pairs=[]
    for i,m in voices:
        start,seq,alias=map(int,m.groups())
        chosen=[(j,y) for j,y in done if j>i and int(y[2])==seq]
        assert len(chosen)==1
        j,r=chosen[0]
        end,_,woken=map(int,r.groups())
        assert end>start and woken>0 and (not pairs or i>pairs[-1]['completion_line'])
        pairs.append(dict(alias=alias,sequence=seq,started=start,completed=end,woken=woken,voice_line=i,completion_line=j))
    fade,m=scoped(first,last,r'\[Campaign\] CHANGELEVEL_FADE target=pathfinder tick=(\d+) deadline=(\d+)')
    queue,q=scoped(first,last,r'\[Campaign\] CHANGELEVEL_QUEUED target=pathfinder tick=(\d+)')
    assert pairs[-1]['completion_line']<fade<queue<last and int(q[1])>=int(m[2])>int(m[1])>=pairs[-1]['completed']
    return dict(cues=pairs,fade=fade,queued=queue,fade_time=int(m[1]),deadline=int(m[2]),transfer_time=int(q[1]))

def audio_rows(a,b):
    def group(sub,tag):
        return [(i,[int(x) if x.isdecimal() else x for x in m.groups()]) for i,m in scope_rows(a,b,r'^\['+sub+r'\] '+tag+'$')]
    prefix=r'owner=(\d+) generation=(\d+) sequence=(\d+) '
    start=group('voice start',r'owner=(\d+) tick=(\d+) seq=(\d+) alias=(\w+)')
    finish=group('sound completion',r'owner=(\d+) tick=(\d+) seq=(\d+) event=(.+?) woken=(\d+)')
    batches={}
    for key,label,fields in [
        ('received','CG_RECEIVE',r'time=(\d+) scope=(\d+)'),
        ('playing','ENGINE_START',r'frames=(\d+) rate=(\d+) duration=(\d+) clock=(\d+)'),
        ('drained','ENGINE_DRAIN',r'clock=(\d+)'),
        ('client','CG_FINISH',r'time=(\d+) duration=(\d+) result=(\w+)')]:
        for i,v in group('E0331 '+label,prefix+fields):
            batch=batches.setdefault(tuple(v[:3]),{})
            assert key not in batch,(v,batch)
            batch[key]=[i]+v[3:]
    for i,(owner,tick,seq,alias) in start:
        potential=[k for k in batches if k[0]==owner and k[2]==seq]
        if len(potential)!=1:continue
        row=batches[potential[0]]
        row['game']=[i,tick,alias]
        complete=[[l,t,event,woken] for l,(target,t,order,event,woken) in finish if (target,order)==(owner,seq) and l>i]
        assert len(complete)<=1
        if complete:row['event']=complete[0]
    return batches
def check_stream(k,v,require_wake):
    assert v['received'][2]==1
    i,frames,rate,ms,clock=v['playing']
    assert v['received'][0]<i and frames>0 and rate>0 and ms==(1000*frames+rate-1)//rate
    assert v['drained'][0]>i and v['drained'][1]>clock
    assert v['client'][0]>v['drained'][0] and v['client'][2]==ms and v['client'][3]=='f'
    if require_wake:
        assert v['game'][0]<v['received'][0] and i<v['event'][0]
        assert v['event'][1]>v['game'][1] and v['event'][3]>0
    return dict(owner=k[0],generation=k[1],sequence=k[2],**v)

assert r['settings']['s_e0331Pcm']=='1' and not matches(r'^Initializing DirectSound$|^\[R227\] .*failed')
out_line=one(r'^\[E0331 PCM\] software output active rate=22050 channels=2 bits=16 frames=16384$')[0]
assert out_line<map_rows[0]
pulse=[(i,*map(int,m.groups()[:3]),m[4]) for i,m in matches(r'^\[E0331 PCM\] played=(\d+) committed=(\d+) nonzero=(\d+) digest=([0-9a-f]+)$')]
assert len(pulse)>=10 and all(nz<=played<=committed<=played+16384 for i,played,committed,nz,h in pulse)
assert all(y[1]>x[1] and y[2]>=x[2] and y[3]>=x[3] for x,y in zip(pulse,pulse[1:]))
assert pulse[-1][3]>0
def stream_summary(batches):
    names=('received','playing','drained','client','game','event')
    return {n:sum(n in v for v in batches.values()) for n in names}
train_end=(map_rows[1:] or [len(rows)+1])[0]
train=audio_rows(map_rows[0],train_end)
assert not any(v['received'][2]!=1 for v in train.values() if 'received'in v)
types={'training_foley_start1':(199,228,120187,5451,'sounddone'),
       'training_elder1':(223,1,97279,4412,'animscript facesound'),
       'training_elder2':(223,1,44031,1997,'animscript facesound')}
sample=[]
for alias,(who,gen,count,time,event) in types.items():
    [(k,v)]=[(k,v) for k,v in train.items() if 'game'in v and v['game'][2]==alias]
    assert k[:2]==(who,gen) and v['playing'][1:4]==[count,22050,time]
    assert v['event'][2:]==[event,1]
    sample.append(check_stream(k,v,True))
assert sample[1]['event'][0]<sample[2]['game'][0]
assert sample[1]['event'][1]==sample[2]['game'][1]
result['audio']=dict(test_output_only=True,hardware_audibility=False,pcm_start=out_line,first=pulse[0],last=pulse[-1],
    reports=len(pulse),training_totals=stream_summary(train),verified_training_samples=sample,per_stream_pcm_identity=False)

threshold=previous(595,'ENTRY.json')['failed']['adjacent_client_snapshots'][-1]
post={}
for k,v in train.items():
    if not ('game'in v and 'event'in v):continue
    alias=v['game'][2]
    if v['game'][1]>threshold and alias in ('training_foley_obstacle05','training_foley_obstacle06'):
        assert k[:2]==(199,228) and v['received'][2]==1
        assert v['game'][0]<v['received'][0]<v['playing'][0]<v['event'][0]
        assert v['event'][1]>v['game'][1] and v['event'][2:]==['sounddone',1]
        post[alias]=dict(owner=k[0],generation=k[1],sequence=k[2],**v)
assert len(post)==2
result['audio']['training_rechecks']=post

def route_timeline(end):
    visits=[]
    for i,m in scope_rows(0,end,r'^\[E0330 ROUTE\] sample seq=(\d+) time=(\d+) snap=(\d+) cmd=(\d+) xyz=([-0-9. ]+) eye='):
        seq,time,snap,cmd=map(int,m.groups()[:4])
        visits.append((i,seq,time,snap,cmd,tuple(map(float,m[5].split()))))
    transitions=[]
    stance={}
    for i,m in scope_rows(0,end,r'^\[E0334 STANCE\] sample seq=(\d+) snap=(\d+) mode=(\w+) flags=([\da-fA-F]+) ground=(\d+)'):
        k=(int(m[1]),int(m[2]))
        assert k not in stance
        stance[k]=(m[3],int(m[4],16))
    for i,seq,time,snap,cmd,xyz in visits:
        state,flags=stance[(seq,snap)]
        key=[state,bool(flags&4)]
        if not transitions or key!=transitions[-1]['state']:
            transitions.append(dict(line=i,seq=seq,snap=snap,state=key))
    return dict(count=len(visits),last=visits[-1],stance_changes=transitions)

def victorious_training():
    assert maps[:2]==['training','us_intro']
    end=map_rows[1]
    prep,_=scoped(map_rows[0],end,r'^\[GSC R77\] prepared maps/training\.gsc')
    fade,_=scoped(map_rows[0],end,r'^\[R229\] ORIGINAL_MISSION_FADE_STARTED')
    victory,_=scoped(map_rows[0],end,r'^\[R229\] ORIGINAL_VICTORY_SCREEN_REQUESTED')
    queued,_=scoped(map_rows[0],end,r'^\[R229\] ORIGINAL_NEXT_MAP_QUEUED us_intro$')
    assert prep<starts[0][0]<buttons[0]<fade<victory<queued<end
    objectives={}
    for k in range(1,12):
        completed=[i for i,seq,v in states[str(k)] if v==3 and i<end]
        active=[i for i,seq,v in states[str(k)] if v==4 and i<end]
        assert completed and active and active[0]<completed[0],(k,completed,active)
        objectives[str(k)]=dict(active=active[0],completed=completed[0])
    assert not scope_rows(map_rows[0],end,r'^\[GSC R77\] .*failed|^\[R227\] .*failed|^\[native frame\] .*failed')
    return dict(prepared=prep,fade=fade,victory_request=victory,queued=queued,objectives=objectives)
def ran_intro():
    assert maps[1:3]==['us_intro','pathfinder']
    first,last=map_rows[1:3]
    prep,_=scoped(first,last,r'^\[GSC R77\] prepared maps/us_intro\.gsc')
    assert first<prep<starts[1][0]<buttons[1]<last
    section=briefing(first,last)
    played=audio_rows(first,last)
    voice=[check_stream(k,v,True) for k,v in played.items() if k[0]==0]
    assert len(voice)==20
    for cue,sample in zip(section['cues'],voice):
        assert sample['game'][2]=='us_introbrief_foley'+str(cue['alias'])
        assert sample['game'][0]==cue['voice_line'] and sample['sequence']==cue['sequence']
        assert sample['event'][0]==cue['completion_line'] and sample['event'][2]=='sounddone'
        assert sample['client'][0]<sample['event'][0]
    return dict(prepared=prep,**section,totals=stream_summary(played),mixer=voice)

def scenes(first):
    items=[]
    for i,m in matches(r'^\[E0595 SCENE\] (.*)'):
        assert i>first
        data={k:(list(map(float,v.split(','))) if k=='pos' else int(v))for k,v in (w.split('=',1) for w in m[1].split())}
        assert data['n']==len(items)+1 and data['flight']<=data['vehicles']
        assert not items or items[-1]['snap']<data['snap']
        items.append(dict(line=i,**data))
    return items

def spot(seq):
    ln,m=one(r'^\[E0330 ROUTE\] sample seq='+str(seq)+r' time=\d+ snap=(\d+) cmd=\d+ xyz=(.*?) eye=.*? pitch=([-0-9.]+) yaw=([-0-9.]+)')
    pl,p=one(r'^\[E0335 PLAYER\] sample seq='+str(seq)+r' snap=(\d+) weapon=(\d+).*?hint=(\d+) value=(\d+) events=(\d+)')
    assert m[1]==p[1] and ln<train_end and pl<train_end
    return dict(seq=seq,line=ln,snap=int(m[1]),xyz=list(map(float,m[2].split())),pitch=float(m[3]),yaw=float(m[4]),item=int(p[2]),hint=int(p[3]),value=int(p[4]),events=int(p[5]))
assert from_steps('first')==[['gate',0],['course',1]]
def direct(tag,seq,error=None):
    assert input_log(tag)[-1].startswith('Sample(seq='+str(seq)+',')
    err=(w/f'driver-{tag}.err').read_text('utf-8-sig')
    if error:assert error in err
    else:assert not err.strip()
    return dict(command_log=tag,stopped=bool(error),**spot(seq))
route_recovery=[spot(612),direct('course-exit',635,'Movement stopped'),direct('course-north',671),
   direct('course-passage',684),direct('course-last',698)]
assert 'Movement stopped' in (controls/(trial+'-course.log')).read_text('utf-8')
assert any(seq<612 and v==3 for i,seq,v in states['4'])
lookup=[direct('course-rest',847,'pickup hint at the table: 0'),direct('table-look',853),direct('table-look-flat',858),direct('table-interact',860),spot(861)]
assert all(p['xyz']==lookup[0]['xyz'] for p in lookup)
assert [p['hint'] for p in lookup]==[0,0,26,0,0]
use,m=one(r'^\[E0330 ROUTE\] press seq=859 time=\d+ button=V duration=160$')
assert lookup[2]['line']<use<lookup[3]['line']<lookup[4]['line']
assert lookup[2]['value']==73 and lookup[2]['events']==0 and lookup[-1]['events']==1 and lookup[-1]['item']>0
result.update(driver_first=from_steps('first'),course_recovery=route_recovery,table_interaction=dict(samples=lookup,input_line=use))
result['driver_second']=from_steps('second')
assert result['driver_second']==[[k,0] for k in ('carbine','rifle','smg','grenade-entry','grenade-rack','grenade-two','grenade-approach','grenade-far')]+[['charge',1]]
verified_script=controls/'throw_precisely.py'
assert digest(verified_script)==digest(root/'iteration-0335'/verified_script.name)
assert digest(verified_script)['sha256']=='5607cd1e197297c1ba0cbef816e6c5b1f6b5839516dbfb5b1b35f2b20531276d'
retained[verified_script.name]=digest(verified_script)
for tag,q in [('nine-replay-a',1509),('nine-replay-b',1694),('nine-replay-c',1724)]:
    assert input_log(tag)[-1].startswith('TRIAL SNAPSHOT Sample(seq='+str(q)+',')
    assert not (w/f'driver-{tag}.err').read_text('utf-8-sig').strip()
trigger_events=[(i,*map(int,m.groups()))for i,m in scope_rows(0,train_end,r'^\[R226\] .*?entity=(\d+) generation=(\d+) .*?awakened=(\d+)')]
assert [v[1:]for v in trigger_events]==[(184,1,1),(185,1,0),(186,1,0)]
after=next((i,q) for i,q,v in states['9'] if v==3)
assert spot(1493)['line']<trigger_events[0][0]<spot(1509)['line']<trigger_events[1][0]<spot(1694)['line']<trigger_events[2][0]<after[0]
assert after[1]==1724 and any(q==1724 and v==4 for i,q,v in states['10'])
result['ninth']=dict(events=trigger_events,completed=after,stopped_at=direct('nine-return',1546,'Movement stopped'),
    recovered_at=[direct('nine-bridge-'+str(i),seq) for i,seq in enumerate((1609,1639,1648),1)])
assert from_steps('third')==[['charge',0],['exit',1]]
tower=controls/'exit_tower.py'
assert digest(tower)['sha256']=='c6a1826dac14cab8bbfd0fb8cdd143da564b7b22a80a1e17b846c839038950bf'
retained[tower.name]=digest(tower)
prior_exit=(root/'iteration-0335/continue_training_south_tower.py').read_text('utf-8-sig')
assert tower.read_text('utf-8').split('p=d.sample()')[1]==prior_exit.split('p=d.sample()')[1]
assert 'Movement stopped' in (controls/(trial+'-exit.log')).read_text('utf-8')
approach=[spot(2063),direct('exit-east-1',2072),direct('exit-east-2',2087,'Movement stopped'),direct('exit-east-3',2120,'Movement stopped')]
approach +=[direct('exit-west-'+str(i),seq) for i,seq in enumerate((2134,2144,2154),1)]
assert any(q<2063 and v==3 for i,q,v in states['10'])
assert any(q<2063 and v==4 for i,q,v in states['11'])
result.update(driver_third=from_steps('third'),exit_recovery=approach)
result['timeline']=route_timeline(train_end)
assert result['timeline']['last'][1:3]==(2224,1854368)
assert result['timeline']['last'][3]==1854250
assert not scope_rows(train_end,len(rows)+1,r'^\[E0330 ROUTE\] (?:sample|press|release|input) ')
result['completed_training']=True
result['training']=victorious_training()
result['briefing']=ran_intro()
assert all(0<a['woken']==1 for a in result['briefing']['cues'])
assert all(z[0]<map_rows[2] for z in starts[:2])
assert len(result['training']['objectives'])==11 and result['training']['objectives']['11']['completed']<map_rows[1]
assert not scope_rows(map_rows[1],map_rows[2],r'^\[GSC R77\] .*failed|^\[R227\] .*failed|^\[native frame\] .*failed')
assert len(maps)==3
assert len(buttons)>=2 and len(starts)>=2
first=map_rows[2]
def prefix(s):return scoped(first,len(rows)+1,r'^'+re.escape(s))[0]
def star(n):
    padding=[' '*9]*3
    return padding+[' '*(n-i-1)+'*'*(2*i+1) for i in list(range(n))+list(range(n-2,-1,-1))]+padding
pf_steps=[prefix(p) for p in ('[Campaign] map Actor providers selected with loaded damage table',
    '[GSC R76] program compiled before BSP allocation',
    '[Actor catalog] prepared=1','[GSC R77] prepared maps/pathfinder.gsc','[GSC R109] retained BSP runtime promoted in place',
    '[GSC R110] native constructors complete','[GSC R104] prepared startup awaits completed ClientBegin; no script executed',
    '[GSC R110] pre-player graph published receipt=1 nodes=1057 links=5655 BeginRefs=8; acquisition world consumed',
    'CL_InitCGame:', '[GSC R203] ACTOR_PREFIX_COMPLETE placed=1 returned=1 resources=7 hooks=99; controller/postinit/publication held')]
assert pf_steps==sorted(pf_steps),pf_steps
pos,late=scoped(first,len(rows)+1,r'^\[Campaign\] late owners=(\d+) dynamic=(\d+) links=(\d+) traces=(\d+) blocked=(\d+) tick=(\d+)')
assert pos==pf_steps[-1]+1
sizes=[n for n in range(4,8) if rows[pos:pos+len(star(n))]==star(n)]
assert len(sizes)==1
starLast=pos+len(star(sizes[0]))
map_effect=prefix('level.script: pathfinder')
assert starLast<map_effect
ordinals=[int(m[1]) for i,m in scope_rows(first,len(rows)+1,r'\[377 locomotion resource\] ordinal=(\d+)')]
assert len(ordinals)==782 and ordinals==previous(592,'ENTRY.json')['resource_ordinals']
vehicle_prefix=prefix('CoD1 vehicle node catalog: 199 class3 nodes; ready')
with zipfile.ZipFile(assets/'pak4.pk3') as z:
    loader=z.read('maps/_load.gsc')
    assert z.read('maps/pathfinder.gsc')==scripts['maps/pathfinder.gsc']
assert pin(loader)['sha256']=='b80902856e2e266fc7eecb9b7f5edcf2a7e3f0ed1ec3d22def8f454157e2daff'
assert mission[2].strip()==b'maps\\_load::main();'
assert b'star (4 + randomint(4))' in loader.splitlines()[3] and b'level.script: ' in loader.splitlines()[59]
assert b'PATHFINDER_OBJ0' in mission[1211] and b'legbag.origin' in mission[1211]
assert b'wait (0.05);' in mission[2313] and b'"xmodel/c47"' in mission[2314]
assert b'getvehiclenode ("player plane","targetname")' in mission[2315]
assert b'plane attachPath(' in mission[2316] and b'plane startPath();' in mission[2318]
assert b'plane waittill ("reached_end_node");' in mission[2319]
assert b'plane delete();' in mission[2320]
assert previous(592,'BUILD_INPUTS.json')['catalog']['row']==1606
assert previous(591,'ENTRY.json')['effect']['vehicle_node_refused']
draw=origin/'observer/obj/inputs/src/cgame/cg_draw.c'
view=draw.read_text('utf-8-sig')
assert view.index('trap_R_RenderScene(',view.rindex('void CG_DrawActive('))<view.rindex('CG_Draw2D(')<view.rindex('CG_E0595Scene();')
assert 'cg_norender.integer' in view and 'SNAPFLAG_NOT_ACTIVE' in view
assert 'PATHFINDER_OBJ0' in view and '"xmodel/c47"' in view and 'CS_COD1_OBJECTIVES' in view
effects=dict(loader=pin(loader),ordered=pf_steps,vehicle_catalog=vehicle_prefix,ordinals=len(ordinals),late_owners_line=pos,
             owners_dynamic_links_traces_blocked_tick=list(map(int,late.groups())),
             loader_star_size=sizes[0],loader_first=pos+1,loader_last=starLast,level_script=map_effect,client_observer=digest(draw),
             pixels_read_back=False,complete_pathfinder=False,comparison_with_retail=False)
assert input_log('exit-tower')[-1].startswith('Sample(seq=2224, tick=1854250,')
assert 'TimeoutError: Missing ordinary input snapshot 2225' in (w/'driver-exit-tower.err').read_text('utf-8-sig')
assert digest(controls/'exit_tower.py')==retained[tower.name]
result['route_after_last_goal']=dict(last_training_seq=2224,driver_timed_out_waiting_for=2225,training_only=True)
assert len(starts)==len(buttons)==3
fog_i=prefix('[GSC R77] fog logical=0ms transition=0ms near=0 far=15000 density=1')
assert first<map_effect<fog_i<starts[2][0]<buttons[2] and starts[2][1]==int(late[6])==1976750
scene=scenes(first)
assert len(scene)==29
assert all(x['key']==x['org']==x['fog']==1 and x['state']==4 and x['ui']==0 and x['vehicles']==x['flight']==0 and x['slot']==-1 for x in scene)
assert all(x['snap']>starts[2][1] for x in scene)
assert len([x for x in scene if x['cmd']>starts[2][1]])==28
assert all(b[k]>a[k] for a,b in zip(scene,scene[1:]) for k in ('time','cmd','frame','snap'))
assert buttons[2]<scene[0]['line']
assert mission[2503].strip()==b'preSpawnAlive ( trigger )'
assert b'getentarray (trigger.target,"targetname")' in mission[2508]
assert b'spawnTrigger.classname != "trigger_multiple"' in mission[2514]
assert b'getentarray (spawnTrigger.target,"targetname")' in mission[2517]
assert mission[2518].strip()==b'spawnTrigger.target = "null";'
assert b'trigger waittill ("trigger")' in mission[2520]
stop=prefix('[GSC R77] frame failed: line 2519: entity target/targetname metadata is read-only [maps/pathfinder::preSpawnAlive/4818]')
err=prefix('ERROR: CoD script record lost its current owner')
shutdown=prefix('----- Server Shutdown -----')
assert scene[-1]['line']+1==stop and stop+2==err and err+2==shutdown
assert not scope_rows(first,stop,r'^\[GSC R77\] .*failed|^\[R227\] .*failed|^\[native frame\] .*failed|^ERROR:')
assert len(scope_rows(first,shutdown,r'^CoD1 SCRIPT_FX_R115: definition refused '))==14
assert len(scope_rows(first,shutdown,r'^CoD1 save refused: GSC VM/Session state is not serialized'))==3
ambient=prefix('CoD1 ambience: sound engine refused opening track')
assert scene[0]['line']<ambient<stop
effects.update(fog=fog_i,start_line=starts[2][0],start_ms=starts[2][1],stock_start=buttons[2],post_draw=scene,
    snapshots=len(scene),moving_commands=28,objective='PATHFINDER_OBJ0',state=4,origin_present=True,vehicle_in_snapshot=False,
    server_vehicle_unmeasured=True,save_refusals=3,fx_refusals=14,ambience_refused=ambient,stable_start=False)
failure=dict(script='maps/pathfinder.gsc',function='preSpawnAlive',script_line=2519,
             field='target',value_is_literal_string=True,log_line=stop,owner_error=err,server_shutdown=shutdown,
             first_failure_ms_unknown=True,adjacent_client_snapshot=scene[-1]['snap'])
result.update(status='NATURAL_PATHFINDER_OBJECTIVE_OBSERVED_THEN_TARGET_WRITE_REFUSED',pathfinder=effects,failed=failure,
    natural_entry=True,natural_entry_only=True,full_progression=False)
def match_independent_test():
    sample=w/'private-test/console.log'
    assert digest(sample)==dict(bytes=2862294,sha256='9b16bad6a6d13205053ca678a38877a67e5cee20cce06c8f5755e9477a215869')
    observed=sample.read_bytes().decode('cp1252','replace').splitlines()
    def locations(pattern):
        return [(i,m)for i,l in enumerate(observed,1) if (m:=re.search(pattern,l))]
    assert len(observed)==18942
    trial_maps=[(i,m[1]) for i,m in locations(r'^Server: (\w+)')]
    assert trial_maps==list(zip((174,16119,16688),maps))
    entry=[(i,int(m[1]))for i,m in locations(r'^\[GSC R77\] started at game time (\d+)ms')]
    assert entry==[(1329,750),(16581,272500),(18456,277350)]
    compare=course_owners(observed[:16118])
    assert len(compare)==7 and [a['slot']for a in compare]==[a['slot']for a in actors]
    assert all(x['route_count']==19 and len(x['landings'])==3 for x in compare)
    assert [i for i,m in locations(r'^\[R229\] ORIGINAL_(?:MISSION_FADE_STARTED|VICTORY_SCREEN_REQUESTED|NEXT_MAP_QUEUED us_intro)')]==[16058,16103,16116]
    assert [(i,m[1]) for i,m in locations(r'^\[voice start\] .*alias=us_introbrief_foley(\d+)$')]==[(16610,'1')]
    assert observed[16654-1]=='[Campaign] CHANGELEVEL_FADE target=pathfinder tick=275350 deadline=276350'
    assert observed[16660-1]=='[sound completion] owner=0 tick=275400 seq=2 event=sounddone woken=0'
    assert observed[16685-1]=='[Campaign] CHANGELEVEL_QUEUED target=pathfinder tick=276400'
    assert observed[18435-1]==rows[map_effect-1] and observed[18450-1]==rows[fog_i-1]
    assert [int(m[1])for i,m in locations(r'\[377 locomotion resource\] ordinal=(\d+)') if i>16688]==ordinals
    assert len([i for i,m in locations(r'^CoD1 SCRIPT_FX_R115: definition refused ')if 16688<i<18816])==14
    assert len([i for i,m in locations(r'^CoD1 save refused: GSC VM/Session state is not serialized')if 16688<i<18816])==3
    assert observed[18673-1]==rows[ambient-1]
    assert [i for i,m in locations(r'^\[GSC R77\] .*failed|^\[R227\] .*failed|^ERROR:|^----- Server Shutdown')]==[18816,18818,18820]
    assert observed[18815:18820]==rows[stop-1:shutdown]
    assert re.search(r'^\[OPT_FRAME\] stage=gsc .*first=283700 last=283900 .* ticks=5 calls=5 paused=0 failed=0 ',observed[18812-1])
    return dict(log=digest(sample),lines=len(observed),module_hashes_in_log=False,starts=entry,maps=trial_maps,
        victory_sequence=[16058,16103,16116],course=compare,briefing_skip_reported=True,briefing_aliases=[1],
        fade=16654,final_voice=16660,final_voice_wakes=0,queue=16685,landing_reported_by_user=True,
        marker=18435,fog=18450,fx_refusals=14,save_refusals=3,ambience=18673,matching_locomotion_ordinals=782,
        last_complete_gsc_window=[283700,283900],refusal=18816,record_error=18818,server_shutdown=18820,
        exact_failure_block_equal=True,failure_time_unmeasured=True)
result['user_test']=match_independent_test()
put(w/'ENTRY.json',result)
print(maps,starts,buttons,stop,result['status'],len(actors),result['landings'],result['module_observations'])
