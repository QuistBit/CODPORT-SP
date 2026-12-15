from pathlib import Path
import json,sys,hashlib,subprocess,struct,zipfile
w=Path.cwd()
assets=Path(sys.argv[2])
name=sys.argv[1]
assert name in ('plain','asan')
d=Path('../../../docs/optimization/native-game-runtime/evidence')
prior=json.loads((d/'iteration-0036/campaign-module-metadata.json').read_bytes())
original=json.loads((w/'ORIGINAL.json').read_bytes())
sp=sorted((r for r in prior['BSP_members']if r['map_category']!='mp-path'),key=lambda r:r['fs_key'])
p=subprocess.Popen([str(w/name/'test.exe')],stdin=subprocess.PIPE,bufsize=0)
try:
    for key in sorted(map(int,original['inputs'])):
        rec=sp[key]
        with zipfile.ZipFile(assets/rec['archive'])as z:blob=z.read(rec['member'])
        assert hashlib.sha256(blob).hexdigest()==rec['sha256']==original['inputs'][str(key)]
        p.stdin.write(struct.pack('<II',key,len(blob)))
        for low in range(0,len(blob),65536):
            piece=blob[low:low+65536]
            assert p.stdin.write(piece)==len(piece)
        del blob
    p.stdin.close()
except OSError:
    print('write failed',p.poll(),flush=True)
    raise
finally:
    try:
        if not p.stdin.closed:p.stdin.close()
    finally:status=p.wait()
if status:print('result',hex(status));raise SystemExit(1)
