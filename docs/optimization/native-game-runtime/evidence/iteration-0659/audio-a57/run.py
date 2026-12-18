"""Verify the retained source suite and real pose assets, then stream to the test."""
from pathlib import Path
import struct, zipfile, subprocess, sys, json, hashlib, re, gzip
sys.path.insert(0,str(Path(__file__).parent))
from prepare import sha, read, verify, REV, git

def payload(root, main):
    pins = read(root/'build/native-game-runtime/iteration-0303/plain-v4/report.json')
    suite = pins['resource_inputs'][0]
    witness = gzip.decompress(git('show',REV+':docs/optimization/evidence/native-actor-runtime/stage-2b/paired/cost/active-witness.bin.gz'))
    assert sha(witness)==suite['witness_sha256']
    rows = suite['resources']+[dict(p,file=p['local']) for p in pins['source_resource_inputs']]
    package = main/'pak0.pk3'
    for name in ('pak0.pk3','pak5.pk3'):
        with (main/name).open('rb') as f:
            digest = hashlib.file_digest(f,'sha256').hexdigest()
        assert {r['archive_sha256'] for r in rows if r['archive']==name}=={digest}
    source = git('show',REV+':src/qcommon/cod1_actor_source_pose_profile14.h').decode()
    ids = list(map(int,re.search(r'c1asp14Source\[C1ASP14_RESOURCES\]=\{([^}]+)',source)[1].split(',')))
    names = re.findall(r'"([^"]+)"',re.search(r'c1asp14Name\[.*?\]=\{(.*?)\};',source,re.S)[1])
    table = {'witness.bin':witness}
    with zipfile.ZipFile(package) as z, zipfile.ZipFile(main/'pak5.pk3') as atr:
        for r in rows:
            bank = {'pak0.pk3':z,'pak5.pk3':atr}[r['archive']]
            entry, = [name for name in bank.namelist() if name.casefold()==r['path'].casefold()]
            b = bank.read(entry)
            assert sha(b)==r['sha256'] and len(b)==r['bytes']
            table[r['file']]=b
        for n in (40,41,42,15,16,17):
            b=z.read('xanim/'+names[ids.index(n)])
            table[f'aim-{n}.clip']=b
            print('ordinal',n,len(b),sha(b))
    assert len(table)==124
    result = struct.pack('<I',len(table))
    return result+b''.join(struct.pack('<32sI',name.encode(),len(b))+b for name,b in table.items())

if __name__ == '__main__':
    root,work,main = map(Path,sys.argv[1:])
    verify(root)
    pipe = payload(root,main)
    print('input_sha256',sha(pipe),flush=True)
    p = subprocess.run([str((work/'driver.exe').resolve())],cwd=work,input=pipe,capture_output=True,timeout=20)
    sys.stdout.buffer.write(p.stdout+p.stderr)
    print('child_exit',p.returncode)
    if p.returncode or b'A57 PASS' not in p.stdout:
        raise SystemExit(1)
