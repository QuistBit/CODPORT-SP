"""A10 is an unchanged, non-game diagnostic set. Verify its exact provenance."""
import sys,json,hashlib
from pathlib import Path
w=Path('build/native-game-runtime/iteration-0647')
e=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def put(p,b):
    if p.exists():assert p.read_bytes()==b,p
    else:
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(b)
for k,h in read(e/'PEERS.json').items():
    assert pin((e/k).read_bytes().replace(b'\r\n',b'\n'))=={n:h[n]for n in ('bytes','sha256')}
sys.path.insert(0,str(e/'audio-a10'))
from verify import verify,inspect
root=w.parent.resolve()
a=Path(sys.argv[1]).resolve()
overlay=a/'a09/stage02'
compiled=a/'a09/rsp01'
receipt=a/'a10'
result=read(e/'audio-a10/RESULT.json')
assert result==verify(root,overlay,compiled,receipt)
assert result['basis']=='E0646' and not any(result['return_codes'].values())
assert result['abi']==[86,61] and result['protocol']==61
raw=read(e/'audio-a09/PLAN.json')
pair=read(root/'iteration-0645/PAIR.json')
for k,h in pair['engine']['changed'].items():assert raw['outputs'][k]==h,k
assert pair['engine']['legacy_ring']==read(Path('docs/optimization/native-game-runtime/evidence/iteration-0604/PCM.json'))['legacy_ring']
for k,h in result['files'].items():
    if k=='qagamex86.dll':continue
    data=(compiled/'bin'/k).read_bytes()
    assert pin(data)==h,k
    put(w/'audio/bin'/k,data)
for k,h in raw['outputs'].items():
    if not k.startswith('src/game/'):continue
    data=(overlay/k).read_bytes()
    assert pin(data)==h,k
    put(w/'audio'/k,data)
proof=dict(input_digest=result['input_digest'],bindings=result['bindings'],inputs=result['input_records'],
           peer_game=result['files']['qagamex86.dll'],unchanged={k:h for k,h in result['files'].items()if k!='qagamex86.dll'},
           outputs=raw['outputs'],engine=pair['engine'],return_codes=result['return_codes'])
put(w/'A10.json',(json.dumps(proof,indent=2,sort_keys=True)+'\n').encode())
print('Peer verification',proof['input_digest'],len(proof['outputs']),len(proof['unchanged']))
