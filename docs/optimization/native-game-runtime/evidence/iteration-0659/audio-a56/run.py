"""Supply only individually authenticated members through a private pipe."""
from pathlib import Path
import struct, zipfile, subprocess, sys, json, hashlib
sys.path.insert(0,str(Path(__file__).parent))
from prepare import sha, read, verify

def assets(main, records):
    result = bytearray()
    for r in records:
        archive = main/r['archive']
        assert archive.stat().st_size==r['archive_bytes']
        with zipfile.ZipFile(archive) as z:
            b = z.read(r['path'])
        assert len(b)==r['bytes'] and sha(b)==r['sha256']
        result += struct.pack('<32sI',r['file'].encode(),len(b)) + b
    return result

def requests(root):
    pins = read(root/'build/native-game-runtime/iteration-0331/prone-plain-final/prone-result.json')
    suite = pins['resource_inputs'][0]
    table = {r['file']:r for r in suite['resources']}
    names = ['generic_human.atr']+[str(i)+'.clip' for i in range(47)]
    rows = [table[n] for n in names]
    rows.extend(dict(pins['prone_clips'][n],file=n) for n in ('prone-280.clip','prone-282.clip','prone-284.clip'))
    return rows

if __name__ == '__main__':
    root,work,main = map(Path,sys.argv[1:])
    verify(root)
    rows = requests(root)
    pipe = assets(main,rows)
    print('members',len(rows),'input_sha256',sha(pipe),flush=True)
    p = subprocess.run([str((work/'driver.exe').resolve())],cwd=work,input=pipe,capture_output=True,timeout=20)
    sys.stdout.buffer.write(p.stdout+p.stderr)
    print('child_exit',p.returncode)
    if p.returncode or b'A56 PASS' not in p.stdout:
        raise SystemExit(1)
