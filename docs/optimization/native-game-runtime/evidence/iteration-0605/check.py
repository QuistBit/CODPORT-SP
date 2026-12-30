from pathlib import Path
import runpy,re,json,hashlib,sys
source=Path(__file__).parent
ev=Path('docs/optimization/native-game-runtime/evidence')
def run(p):return runpy.run_path(str(p),run_name='verify')
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text('utf-8-sig')
def seal(p):return '\n'.join(k.rstrip()for k in text(p).rstrip().splitlines())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def digest(p):return pin(p.read_bytes())
def agg(o):return pin(json.dumps(o,separators=(',',':'),sort_keys=True).encode())
def old(n,f):
 p=ev/f'iteration-{n:04d}'/f
 r=p.read_bytes().replace(b'\r\n',b'\n')
 assert pin(r)==read(p.parent/'MANIFEST.json')['files'][f]
 return json.loads(r)

w=Path('build/native-game-runtime/iteration-0605').resolve()
parent=w.parent/'iteration-0604'
for name in ['prepare.py','QUESTION.txt','fixture.py','probe.cmd','cases.inc','stream.c','engine.cmd','engine.py','check.py',
             'ABI_GAME.txt','ABI_PAIR.txt','source.json','MEDIA.json','ENGINE.json','reused.json','control.txt','plain.txt','asan.txt']:
    assert seal(w/name)==seal(source/name),name
previous=old(604,'BUILD_INPUTS.json')
assert previous['source']['after']==read(w/'source.json')['before']
prep=run(source/'prepare.py')
assets=run(source/'fixture.py')
instance=run(source/'engine.py')
engine=instance['record']
assert engine==read(w/'ENGINE.json') and engine['warnings']==0
assert engine['input_count']==56 and engine['linked_old_objects']==61
assert engine['engine']['sha256']=='38da293017e2ff52be8e7d6ac38ab46e10f02097b6b705f661f67b7b366f4e3b'
assert engine['pcm']['sha256']=='f09bce9b435fe9fbe7a20aa27ea4ea4fff7a3542fef0663ed7c935827bf02a1d'
s=w/'candidate-src'
artifacts={k:digest(w/'game-fields/bin'/k)for k in previous['artifacts']}
assert artifacts=={**previous['artifacts'],'WolfSP.exe':engine['engine']}
assert read(w/'source.json')['after']==agg(prep['after'])
for name in ('abi.exe','pair.exe'):assert digest(w.parent/'iteration-0458'/name)==previous['inputs'][name]
assert digest(ev/'iteration-0101/build_proposal_game.py')==previous['inputs']['build_proposal_game.py']
assert 'GAME=85 CGAME=61 player=1568 usercmd=40 bad_sizes=8 syscalls=0' in text(w/'ABI_PAIR.txt')
assert 'PASS configured GAME ABI=85' in text(w/'ABI_GAME.txt')
assert b'#define COD1_STATE_PROTOCOL 61 ' in (s/'src/game/q_shared.h').read_bytes()
media=assets['catalog']
assert media['wav_rows']==13 and sum(m.get('tail',0)>0 for m in media['resource_pins'].values())==6
components={}
for name in ('control','plain','asan'):
    output=text(w/(name+'.txt'))
    cases=re.findall(r'asset=(\d+) input=(\d+) tail=(\d+) admitted=(\d+) natural_alias=(\d+)',output)
    ctl=name=='control'
    assert len(cases)==7
    for i,k in enumerate(assets['wav']):
        m=media['resource_pins'][k]
        assert list(map(int,cases[i]))==[i,m['frames'],m['tail'],int(not ctl or m['tail']==0),int(k.endswith('amb_night03.wav'))]
    assert 'mp3_frames=6966144 bytes=27864620 writes=2 hit=1 repaired=1' in output
    if ctl:assert 'admitted=1 total=7 stereo_pairs=2656068 nonzero=2656065 updates=163' in output
    else:
        for item in ('admitted=7 total=7 stereo_pairs=13623118 nonzero=13620740 updates=837',
          'synthetic offsets=44,56,70054 high_rate=192000 repeats=12 bad=23 kept=23',
          'lifetime alias_reuse=1 file_reuse=1 stale=2 stop_noop=1 crossfade=1 replace=1 drain=1 reserved=1',
          'callbacks checks=98 prepare_reads=26 prepare_seeks=2 retired=24',
          'PASS opens=173 closes=173 begins=116 ends=116 reads=16552 streamed=2557 seeks=320 table_reads=24'):
            assert item in output
    assert 'PASS opens=' in output and 'AddressSanitizer' not in output
    build=w/name
    log=(build/'compile.log').read_bytes()
    assert log.strip()==b'stream.c',log[-200:]
    dep=read(build/'deps/stream.c.json')['Data']
    inputs={}
    for path in [dep['Source']]+dep['Includes']:
        f=Path(path).resolve()
        src=(parent if ctl else w)/'candidate-src'
        if f.is_relative_to(src):
            key=f.relative_to(src).as_posix().lower()
        elif f.parent==w:
            key=f.name
        else:
            assert 'microsoft visual studio' in path.lower() or 'windows kits' in path.lower(),path
            continue
        inputs[key]=digest(f)
    assert len(inputs)==(37 if ctl else 39)
    assert 'src/client/snd_cod1_ambient.inc' in inputs and 'src/client/cod1_mp3.h' in inputs
    assert ('src/client/snd_cod1_stream_wav.h'in inputs)!=ctl
    components[name]=dict(inputs=agg(inputs),count=len(inputs),run=digest(w/(name+'.txt')),
                          binary=digest(build/'test.exe'),warnings=0,tu=1)
assert components['plain']['inputs']==components['asan']['inputs']
assert components['plain']['run']==components['asan']['run']
assert components['plain']['run']['sha256']=='3acd9ce957e1f3169865d72c7ed02c106d7dc564371034cd380c541c778a428e'
observed=dict(previous_refusal=True,source_files=7,file_admissions_before=1,file_admissions_after=7,
    full_alias_and_plan='ambient_pathfinder_quiet',synthetic_requests_other_files=6,
    frames=13623118,nonzero=13620740,passes=2,callback_cases=98,rejections=23,clock_and_files_controlled=True,
    max_offset=70054,max_hz=192000,mp3_cache_checked=True,hardware_output=False)
targets=previous['targets']
t=targets['wolf']
t['revision_aware_inputs']=engine['full_catalog']
t['parent_logs']=t.pop('compiler_logs')
t['rebuilt_log']=engine['compile_and_link']
normal={k:pin((s/k).read_bytes().replace(b'\r\n',b'\n'))for k in read(w/'wolf-inputs.json')}
t['normalized']=agg(normal)
assert sum(t['tu'] for t in targets.values())==299 and sum(t['warnings']for t in targets.values())==2127
out=dict(experiment='E0607',parent='41c79ea146271f636cc721438353ee5218b1eb59',source=read(w/'source.json'),artifacts=artifacts,targets=targets,components=components,
    abi=[85,61],protocol=61,total_units=299,warnings=2127,observed=observed,inputs=previous['inputs'],
    build_origin='E0606 independent client package. One recompiled TU in the 299-TU closure. Earlier 2127 warnings retained, no compiler or link warnings in the new step.',
    compiled_with_parent='41c79ea146271f636cc721438353ee5218b1eb59',common_protocol=previous['common_protocol'])
p=w/'BUILD_INPUTS.json'
if not p.exists() and source.resolve()==w and __name__!='verify':
    with p.open('xb') as f:f.write((json.dumps(out,indent=2,sort_keys=True)+'\n').encode())
assert read(p)==json.loads(json.dumps(out))
print(out['experiment'],out['source']['after']['sha256'],observed['frames'])
