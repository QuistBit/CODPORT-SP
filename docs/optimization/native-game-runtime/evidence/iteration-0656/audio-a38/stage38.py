"""Only diagnostic overlays for selected raw server / client v29 projections."""
from pathlib import Path
import json,sys,hashlib
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_bytes())
def digest(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def pin(p):return digest(p.read_bytes())
def canonical(d):return digest(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
game='src/game/gsc_host/g_cod1_entity_host.c'
client='src/cgame/cg_cod1_turret_actor.inc'
def overlay(w,dest,write=False):
    a=read(here.parent/'audio-a34/RESULT.json')['source']
    b=read(here.parent/'audio-a37/RESULT.json')['inputs']
    inputs={game:(w/'a34/overlay01'/game,a[game]),client:(w/'a37/set01/inputs'/client,b[client])}
    if write:
        assert dest.parent==w/'a38' and not dest.exists()
        dest.mkdir()
    out={}
    for k,(p,v) in inputs.items():
        assert pin(p)==v
        text=p.read_text()
        assert ('A28_MAX=1024' if k==game else 'A28_MAX=32768') in text
        for anchor,extra,before in [
            ('static void A28Flush(void){',(here/'capture.inc').read_text(),True),
            (' if(!a28.n&&!a28.bad)return;','\n A38Flush();',False),
            ('x[5]=A28Digest(2166136261u,w,190);','\n A38Visit(x,w);',False)]:
            assert text.count(anchor)==1
            text=text.replace(anchor,extra+anchor if before else anchor+extra)
        f=dest/k
        if write:
            f.parent.mkdir(parents=True,exist_ok=True)
            with f.open('xb') as fd:fd.write(text.encode())
        assert f.read_bytes()==text.encode()
        out[k]=pin(f)
    return out
if __name__=='__main__':
    result=overlay(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3]=='create')
    if sys.argv[3]=='verify':assert result==read(here/'SOURCE.json')
    print(json.dumps(result,sort_keys=True))
