"""Archive validated text deltas only, including the independent consumer part."""
from pathlib import Path
import runpy,zipfile,hashlib,io,json
q=Path('build/native-game-runtime/iteration-0602/owner-study/integration')
d=q/'portable'
b=q/'CODPORT-SP-E0605-build-inputs.zip'
pin=lambda t:hashlib.sha256(t).hexdigest()
raw=(d/'plan.json').read_bytes()
assert pin(raw)=='a50d9366d6acf767db64d1049eab7ce31a796ebf2b7f5028fd04b8930e6f661b'
cfg=json.loads(raw)
assert cfg['tools_tree']=='15230c4472c9f8482d45d826e29322dd9438b0cb'
assert cfg['src_tree']=='3ceeb3d9e35de33e46a14e4a81128693cc2e243b'
assert cfg['normalized']==json.loads((q/'PAIRED_SET.json').read_bytes())['normalized_inputs']
names=['plan.json','replay.py','README.txt']+sorted(k+'.patch'for k in cfg['patches'])
assert len(names)==9 and set(names)=={p.name for p in d.iterdir()}
z=io.BytesIO()
with zipfile.ZipFile(z,'w',compression=zipfile.ZIP_DEFLATED)as f:
    for name in names:
        a=(d/name).read_bytes()
        assert a.decode('utf-8-sig') and not b'\0' in a
        if name.endswith('.patch'):
            assert pin(a)==cfg['patches'][name[:-6]]['sha256']
        entry=zipfile.ZipInfo(name,(2026,12,16,0,0,0))
        entry.create_system=0
        f.writestr(entry,a,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
new=z.getvalue()
if __name__!='verify' and not b.exists():
    with b.open('xb') as f:f.write(new)
assert b.read_bytes()==new
with zipfile.ZipFile(b) as f:
    assert not f.testzip() and f.namelist()==names
    for name in names:assert f.read(name)==(d/name).read_bytes()
print(len(new),pin(new),len(names))
