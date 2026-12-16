"""Pin all six private alias tables, both PCM streams and the GAME adapters."""
from pathlib import Path
import zipfile,hashlib,sys,json
w=Path('build/native-game-runtime/iteration-0602/owner-study/integration/sample-loop')
root=w/'candidate-src/src/game/gsc_host'
private=w/'files'
if __name__!='verify':private.mkdir(exist_ok=True)
def digest(raw):return hashlib.sha256(raw).hexdigest()
def save(p,raw):
    if __name__!='verify' and not p.exists():p.write_bytes(raw)
    assert p.read_bytes()==raw,p
def local(name):return private/Path(name).name
origins={'sound/misc/german_pissing.wav':'7840308c07c44c5ad35c7655c8a21378d6f29cb7cdc676e395662966b998091d',
         'sound/misc/radio_static_loop.wav':'a0117825d7920508be134aac50d30fbb4a0e2eef1cd7fbd0be486481cf5d7317',
         'sound/music/radio_bruckner.wav':'5a82a22fccc815f9406c898b123e7be3336ba0c717d7a5e230944b92ca89933d'}
if __name__=='verify':
    tables={'soundaliases/'+p.name:p.read_bytes() for p in private.glob('*.csv')}
else:
    tables={}
    for p in sorted(Path(sys.argv[1]).glob('*.pk3')):
        with zipfile.ZipFile(p)as z:
            for entry in z.namelist():
                k=entry.lower()
                if k.startswith('soundaliases/') and k.endswith('.csv') and k.count('/')==1:
                    tables[k]=z.read(entry)
    with zipfile.ZipFile(Path(sys.argv[1])/'pak2.pk3') as z:
        lookup={k.lower():k for k in z.namelist()}
        for name,expected in origins.items():
            raw=z.read(lookup[name])
            assert digest(raw)==expected
            save(local(name),raw)
rawtable=b''.join((n+'\0').encode()+v for n,v in sorted(tables.items()))
assert len(tables)==6 and digest(rawtable)=='400f5a61987a521f1f2cd538b9401d11a63f8180ff82f10d7387b7bc7c13d12a'
for name,raw in tables.items():save(local(name),raw)
for name,expected in origins.items():assert digest(local(name).read_bytes())==expected
source=(root/'g_cod1_script_sound_notify_host.inc').read_text('utf-8')
scene=(root/'g_cod1_quake_host.inc').read_text('utf-8')
frag=scene[scene.index('typedef struct {'):scene.index('static GscTestQuakeScene gscTestQuake;')+len('static GscTestQuakeScene gscTestQuake;')]
frag+='\n'+source[source.index('typedef struct {GscEntityRef owner;'):source.index('static uint32_t gscSoundRandom')]
frag+=source[source.index('#include "bg_cod1_sound_read56.inc"'):source.index('static int GscSoundCurrent(')]
frag+=source[source.index('static int GscSoundList('):source.index('static int GscSoundAlias(')]
save(w/'sound_includes.inc',(frag+'\n').encode())
save(w/'tables.inc',(',\n'.join(json.dumps(Path(k).name) for k in sorted(tables))+'\n').encode())
print('tables=6 audio=3')
