from pathlib import Path
import sys,struct,subprocess,hashlib,json,zipfile
here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'audio-a57'))
from run import payload
from prepare import sha, read, verify
root,d,main=map(Path,sys.argv[1:])
assert __debug__ and sha((root/'build/native-game-runtime/iteration-0303/plain-v4/report.json').read_bytes())=='2cd2870d0856429f7d206d4598cd2da41fa171a231eb8b2da2ab419bd66108ba'
data=payload(root,main)
assert sha(data)=='7cb88c6a5bfb581e2b28f4bc9f9cd6e2b8ad7f1ea4fff46a49e8973c1e7a4ebc'
receipt='build/native-game-runtime/iteration-0331/prone-plain-final/prone-result.json'
assert sha((root/receipt).read_bytes())==read(here.parent/'audio-a56/pins.json')[receipt]
extra=read(root/receipt)['prone_clips']
data=struct.pack('<I',127)+data[4:]
with zipfile.ZipFile(main/'pak0.pk3') as z:
    for name in ['prone-280.clip','prone-282.clip','prone-284.clip']:
        x=extra[name]
        b=z.read(x['path'])
        assert sha(b)==x['sha256'] and x['bytes']==len(b)
        data+=struct.pack('<32sI',name.encode(),len(b))+b
print('input',sha(data),flush=True)
r=subprocess.run([str((d/'driver.exe').resolve())],cwd=d,input=data,capture_output=True,timeout=25)
sys.stdout.buffer.write(r.stdout+r.stderr)
print('child_exit',r.returncode)
if r.returncode or b'A59 PASS' not in r.stdout:
    raise SystemExit(1)
