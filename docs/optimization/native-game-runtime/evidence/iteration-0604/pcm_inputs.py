from pathlib import Path
import runpy,json,hashlib,copy,sys
source=Path(__file__).parent
w=Path('build/native-game-runtime/iteration-0604').resolve()
def read(p):return json.loads(p.read_bytes())
def digest(p):
    b=p.read_bytes()
    return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def text(p):return p.read_text('utf-8-sig').strip()
def run(p):return runpy.run_path(str(p),run_name='verify')
for k in ('pcm.py','dma.py','entry.c','pcm_probe.cmd','pcm.cmd','pcm_live.py','pcm_timeline.py','pcm_inputs.py','PCM_QUESTION.txt','reused.json','DMA.json','PCM.json'):
    assert text(w/k)==text(source/k),k
prior=read(source/'PRIMARY.json')
approved=read(source/'BUILD_INPUTS.json')
assert prior['experiment']=='E0606' and prior['reaped'] and prior['failed'] is None
assert prior['audio_device']==False and prior['pathfinder']['snapshots']==384
old=read(source/'PAIR.json')
assert old['artifacts']==prior['runtime_inputs'] and old['trial']=='e0606-resident-loop'
assert old['candidate']==approved['source']['after']['sha256']
qa=run(source/'dma.py')
assert qa['record']==read(w/'PCM.json') and qa['test']==read(w/'DMA.json')
assert qa['test']['committed_only'] and qa['test']['actual_qpc']
assert qa['record']['engine']['sha256']=='954ba990ae3a07277dc019cf64426fb7b30f9f7ce7b453330d5cf80e6262df77'
assert qa['record']['warnings']==0 and qa['record']['base_engine']==old['artifacts']['WolfSP.exe']
p=copy.deepcopy(old)
p.update(diagnostic_engine=True,trial='e0606-pcm-loop',diagnostic_record=digest(w/'PCM.json'))
p['artifacts']['WolfSP.exe']=qa['record']['engine']
for k,v in p['artifacts'].items():
    loc='pcm/bin' if k=='WolfSP.exe' else 'game-fields/bin' if k=='qagamex86.dll' else 'observer/bin'
    assert digest(w/loc/k)==v
dst=w/'PCM_PAIR.json'
if not dst.exists() and source.resolve()==w and __name__!='verify':
    with dst.open('xb') as f:f.write((json.dumps(p,indent=2,sort_keys=True)+'\n').encode())
assert read(dst)==p
print(p['experiment'],p['trial'],p['artifacts']['WolfSP.exe']['sha256'])
