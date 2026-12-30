from pathlib import Path
import runpy,re,json,hashlib,zipfile,sys,struct
source=Path(__file__).parent
def run(p):return runpy.run_path(str(p),run_name='verify')
def read(p):return json.loads(p.read_bytes())
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def agg(o):return pin(json.dumps(o,sort_keys=True,separators=(',',':')).encode())
def digest(p):return pin(p.read_bytes())
def put(p,x):
 t=(json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
 if __name__!='verify' and not p.exists():
    with p.open('xb') as f:f.write(t)
 assert p.read_bytes()==t,p
w=source.resolve()
top=w.parents[2]
assert top.name=='iteration-0602'
fixture=run(w/'fixture.py')
run(w/'extract.py')
al=run(w/'al_setup.py')
audio='sound/misc/german_pissing.wav'
raw=(w/'files'/Path(audio).name).read_bytes()
assert pin(raw)==dict(bytes=579704,sha256=fixture['origins'][audio])
assert struct.unpack_from('<HHIIHH',raw,20)==(1,1,44100,88200,2,16)
assert raw[36:40]==b'data' and struct.unpack_from('<I',raw,40)[0]==579586
assert raw[44+579586:44+579590]==b'LIST'
samples=struct.unpack_from('<289793h',raw,44)
output=290703
nz=0
fnv=14695981039346656037
for j in range(output):
 value=samples[(j%144896)*2]*68
 nz+=value!=0
 fnv=((fnv^(value&0xffffffff))*1099511628211)&0xffffffffffffffff
assert nz==289405 and fnv==0x8c11937814392a4b
with zipfile.ZipFile(Path(sys.argv[1])/'pak4.pk3') as z:mission=z.read('maps/pathfinder.gsc')
assert pin(mission)['sha256']=='7d42c29df4d94e5801984a5c0bf31f039bf31c03145d6e120b21a4164a36a984'
assert b'ai playloopsound ("Pissing_Guy");' in mission.splitlines()[1567]
with zipfile.ZipFile(Path(sys.argv[1])/'pak2.pk3') as z:assert z.read('sound/misc/German_pissing.wav')==raw
table=fixture['tables']['soundaliases/iw_sound.csv']
assert pin(table)['sha256']=='5fc788128d85ac7199b9e80462d09259d580d6d0b0063326c46eb993b8ce4c3b'
matches=[(k+1,row.split(b','))for k,row in enumerate(table.splitlines())if row.lower().startswith(b'pissing_guy,')]
assert len(matches)==1 and matches[0][0]==2037
v=matches[0][1]
assert v[2]==b'misc/german_pissing.wav' and v[3:9]==[b'0.67',b'0.67',b'',b'',b'400',b'2000']
assert v[9:15]==[b'',b'',b'',b'looping',b'',b'pathfinder']
obs=dict(inputs=pin(fixture['rawtable']),resources=fixture['origins'],command_line=1568,resource_line=2037,
    source_frames=289793,source_hz=44100,mix_hz=22050,mix_frames=144896,verified=output,nonzero=nz,
    digest='%016x'%fnv,wraps=2,openal_blocks=265,openal_position=911,openal_alias_preserved=True,
    loaded_callbacks_rejected=32,loaded_malformed=4,guard_cases=10,receipts=18,streamed_callbacks=60,streamed_bytes=4098048,
    previous_refusal=True,hardware_output=False,controlled_panning=True,session_fixture=True)
inputs={};components={}
for name,count in [('control',1),('plain',3),('asan',3),('loopback',6),('loopback-asan',6)]:
 folder=w/name
 deps=list((folder/'deps').glob('*.json'))
 obj={p.name:digest(p)for p in folder.glob('*.obj')}
 assert len(deps)==len(obj)==count,(len(deps),len(obj))
 local={}
 for f in deps:
    r=read(f)['Data']
    for entry in [r['Source'],*r['Includes']]:
        p=Path(entry).resolve()
        if p.is_relative_to(top.parent):local[p.relative_to(top.parent).as_posix()]=digest(p)
        else:assert 'microsoft visual studio' in entry.lower() or 'windows kits' in entry.lower(),entry
 names={Path(p).name.lower()for p in local}
 assert {'g_cod1_loop_sound_host.inc','g_cod1_loop_delivery_host.inc','bg_cod1_loop_sound.h','tables.inc'}<=names
 rawout=(w/(name+'.txt')).read_bytes()
 if name=='control':
    assert rawout.decode().strip()=='old auto=1 loaded=1 plan=1 refused=1 unsupported=1 rollback=1 reads=7'
    assert any('readers-src/src/game/gsc_host/g_cod1_loop_sound_host.inc' in k for k in local)
 else:
    assert {'host.c','reader.inc','paint.inc','snd_cod1_loaded_owner.inc','snd_cod1_loop_sample.inc',
            'snd_cod1_loaded_al.inc','snd_cod1_loaded_loop.inc','cg_cod1_loop_sound.inc'}<=names
    assert any('sample-loop/candidate-src/src/game/gsc_host/g_cod1_loop_sound_host.inc' in k for k in local)
    if name.startswith('loopback'):
        assert {'al_pcm.c','al_backend.cpp','snd_al_lab.cpp','snd_al_loaded.inc','chunk.cpp','ealman.cpp'}<=names
        local['runtime/soft_oal.dll']=digest(folder/'soft_oal.dll')
        assert local['runtime/soft_oal.dll']==pin(al['raw'])
        assert pin(rawout)['sha256']=='3bc70e5c3e349cb7328875faa29640fc7f5269f490bde5420032e61a51bef8b9'
    else:
        assert pin(rawout)['sha256']=='8350557b53b1ea57c339f9b51cce7b3b1c0011d0e4d411e920b6af22fd766d55'
    assert rawout.decode().splitlines()[-1]=='PASS'
 log=(folder/'compile.log').read_bytes()
 assert not any(word in log for word in (b'warning C',b'error C',b'error LNK',b'error D'))
 inputs[name]=local
 components[name]=dict(count=len(local),inputs=agg(local),objects=obj,output=pin(rawout),compile=pin(log),warnings=0)
 print(name,len(local),len(obj),pin(rawout)['sha256'][:12])
for a,b in [('plain','asan'),('loopback','loopback-asan')]:
 assert inputs[a]==inputs[b]
 assert components[a]['output']==components[b]['output']
report=dict(components=components,observed=obs,service=read(w/'service.json'),sources=read(w/'sources.json'))
put(w/'TESTS.json',report)
