from pathlib import Path
import sys,json,runpy,hashlib,re
from collections import Counter
w=Path('build/native-game-runtime/iteration-0627').resolve()
where=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text('utf-8-sig')
def write(p,m):
    buf=(json.dumps(m,indent=2,sort_keys=True)+'\n').encode()
    if where.resolve()==w and not p.exists():p.write_bytes(buf)
    assert p.read_bytes()==buf,p
ev=Path('docs/optimization/native-game-runtime/evidence')
def event_text(n,f):
    p=ev/f'iteration-{n:04d}'
    blob=(p/f).read_bytes().replace(b'\r\n',b'\n')
    assert pin(blob)==read(p/'MANIFEST.json')['files'][f],f
    return blob.decode('utf-8-sig')
def previous(n,f):
    p=ev/f'iteration-{n:04d}'
    blob=(p/f).read_bytes().replace(b'\r\n',b'\n')
    assert pin(blob)==read(p/'MANIFEST.json')['files'][f],f
    return json.loads(blob)
def pin(buf):return dict(bytes=len(buf),sha256=hashlib.sha256(buf).hexdigest())
def summary(rows):return pin(json.dumps(rows,sort_keys=True,separators=(',',':')).encode())
for name in ["QUESTION.txt","brush_setup.py","inputs.json","brush.c","model.c","brush.cmd","contact.py","CONTACT.json","check.py"]:
    assert text(w/name).rstrip()==text(where/name).rstrip(),name
root=w.parent/'iteration-0625/candidate-src'
earlier=previous(625,'BUILD_INPUTS.json')
source=previous(626,'BUILD_INPUTS.json')['source']
assert source['after']==source['before']==earlier['source']['after'] and not source['changes']
catalog={p.relative_to(root).as_posix():pin(p.read_bytes())for p in (root/'src').rglob('*')if p.is_file()}
assert len(catalog)==1990 and source['after']==summary(catalog)
for k,v in source['revision_headers'].items():
    assert pin((root/k).read_bytes())==v==catalog['src/game/q_shared.h']
raw=read(w.parent/'iteration-0624/wolf-inputs.json')
recipe=read(w.parent/'iteration-0624/REBUILT.json')['targets']['wolf']
assert summary(raw)==recipe['revision_aware_inputs'] and len(raw)==304
assert recipe==previous(624,'REBUILT.json')['targets']['wolf']
engine={k.lower():v for k,v in raw.items()}
assert len(engine)==len(raw)
fixture=runpy.run_path(str(where/'brush_setup.py'),run_name='verify')
parts=read(w/'inputs.json')
assert len(parts)==4 and parts==fixture['inputs']
for k,v in parts.items():assert catalog[k]==engine[k.lower()]==v
proof=read(w/'CONTACT.json')
assert proof['game']['cases']==240 and proof['damage_models']==51
assert proof['results']==proof['server']['plain']==proof['server']['asan']
assert proof['results']['sha256']=='6eb2e2c2f13cc91e768d777dfa25b81c7f701c7aeedbd59b11262469289d1b0f'
assert previous(625,'CURRENT.json')['game']==proof['original_game']['sha256']
assert previous(625,'CURRENT.json')['engine']==proof['original_engine']['sha256']
assert pin((w.parent/'iteration-0623/plain/test.exe').read_bytes())==previous(623,'BUILD_INPUTS.json')['components']['plain']['test']
before=previous(626,'ENTRY.json')['pathfinder']['controller']
assert before['compound_guard']==119 and before['pass_number']==1 and before['reported_count']==0 and before['team_mask']==0x40000
assert before['unfiltered_ok'] and not before['inner_condition_observed']
if len(sys.argv)>3:
    arguments=sys.argv[:]
    sys.argv=[sys.argv[0],sys.argv[2],sys.argv[3],sys.argv[1]]
    runpy.run_path(str(where/'contact.py'),run_name='verify')
    sys.argv=arguments
else:raise ValueError('original assets, GAME and ENGINE required')
components={}
for mode in ('plain','asan'):
    output=event_text(625,mode+'.txt')
    assert output.count('contact-refusal=2 leaf=914 boxes=1 areas=1 pose=1 link=2')==1
    assert pin(output.encode())==earlier['components'][mode]['output']
    folder=w/mode
    paths=list((folder/'deps').glob('*.json'))
    assert len(paths)==10
    files={}
    for path in paths:
        d=read(path)['Data']
        for k in [d['Source'],*d['Includes']]:
            p=Path(k).resolve()
            if p.is_relative_to(root):
                key=p.relative_to(root).as_posix().lower()
                assert pin(p.read_bytes())==engine[key]
            elif p.is_relative_to(w):
                key=p.relative_to(w).as_posix().lower()
                assert key in ('brush.c','model.c','contact.inc','state.inc')
            else:
                assert not p.is_relative_to(Path.cwd()),p
                continue
            files[key]=pin(p.read_bytes())
    assert len(files)==64 and 'src/qcommon/cm_trace.c'in files
    log=(folder/'compile.log').read_bytes()
    warnings=Counter(re.findall(r'warning (C\d+):',log.decode('latin1')))
    assert warnings=={'C4101':7,'C4244':1} and b'error 'not in log
    components[mode]=dict(dependencies=summary(files),local_files=len(files),units=len(paths),
        warnings=warnings,binary=pin((folder/'test.exe').read_bytes()),compile=pin(log),answers=proof['results'])
assert components['plain']['dependencies']==components['asan']['dependencies']
observed=dict(game_paths=240,area_calls=480,contacts=60,hit=36,event_pairs=18,models=51,intersections=6582,misses=3672,
    game_handler='actor in state 9 vs non-client brush',area_source='controlled list',vm_delivery='call boundary only',
    original_frame_slot_proven=False)
write(w/'BUILD_INPUTS.json',dict(experiment='E0629',base='E0627',live_origin='E0628',source=source,
    components=components,observed=observed,reference=proof,parts=parts,prior=before,artifacts=earlier['artifacts'],
    abi=earlier['abi'],protocol=earlier['protocol']))
print('PASS',observed)
