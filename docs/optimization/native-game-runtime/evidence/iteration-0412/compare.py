"""Check each mapped value and emit a small digest, keeping all data local."""
from pathlib import Path
import hashlib,sys,struct,json,zipfile,subprocess
w=Path('build/native-game-runtime/iteration-0412').resolve()
with zipfile.ZipFile(Path(sys.argv[2])/'main/pak0.pk3') as z:clip=z.read('xanim/player_landing_roll')
build=sys.argv[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(clip)==json.loads((w/'uninterrupted.json').read_bytes())['clip_sha256']
subprocess.run([str(w/(build+'.exe'))],input=clip,cwd=w,check=True)
checks={}
def compare(key,a,b):
    if a!=b:
        i=next((k for k in range(min(len(a),len(b))) if a[k]!=b[k]),min(len(a),len(b)))
        print('diff',key,len(a),len(b),i, a[i//4*4:4+i//4*4].hex(),b[i//4*4:4+i//4*4].hex())
        raise AssertionError(key)
    checks[key]=[len(a),sha(a)]
out=bytearray()
for row in json.loads((w/'ORIGINAL.json').read_bytes())['rows']:
    if 'nodes' not in row:continue
    if row['record']:out.extend(bytes.fromhex(row['record']))
    for n in row['nodes']:
        out.extend(struct.pack('<HH2fHH4f',*(n or [0,65535]+[0]*8)))
compare('commands',out,(w/'port.bin').read_bytes())
for k in ['no-owner','uninterrupted','stop']:
    a=(w/(k+'.bin')).read_bytes()
    assert sha(a)==json.loads((w/(k+'.json')).read_bytes())['trace_sha256']
    compare(k,a,(w/('port-'+k+'.bin')).read_bytes())
print(build,checks)
(w/(build+'-result.json')).write_bytes((json.dumps(checks,indent=2)+'\n').encode())
