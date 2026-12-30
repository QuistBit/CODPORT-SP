import subprocess,os,json,shutil
from pathlib import Path
import hashlib,ctypes
b=Path("build/native-game-runtime").resolve()
d=Path("docs/optimization/native-game-runtime/evidence")
def pin(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
w=b/'iteration-0449'
paths=[d0/k for d0 in (w,) for k in ('candidate-src','pair','wire-plain','wire-asan','plain','cgame','asan')]
assert all(pin(x/'bin/qagamex86.dll') in (x.parent/'BUILD_INPUTS.json').read_text() for x in paths if x.name=='pair')
def stats(p):
    assert p.resolve()==p and p.is_relative_to(b) and p.is_dir()
    hashes=hashlib.sha256()
    total=count=0
    for root,dirs,files in os.walk(p):
        for name in dirs+files:
            f=Path(root)/name
            st=f.lstat()
            assert not st.st_file_attributes&1024
        for name in sorted(files):
            f=Path(root)/name
            assert f.stat().st_nlink==1
            n=ctypes.windll.kernel32.GetCompressedFileSizeW(str(f),None)
            assert n>=0
            total+=n
            hashes.update((f.relative_to(p).as_posix()+pin(f)).encode())
            count+=1
        dirs.sort()
    return count,hashes.hexdigest(),total
before=shutil.disk_usage(w).free
r={}
for p in paths:
    c,h,n=stats(p)
    subprocess.run(['compact.exe','/C','/S:'+str(p),'/Q'],stdout=subprocess.DEVNULL,check=True)
    count,digest,size=stats(p)
    assert (c,h)==(count,digest)
    r[p.relative_to(b).as_posix()]={'count':c,'digest':h,'before':n,'after':size}
    print(p.parent.name,p.name,c,n-size,flush=True)
    (w/'space.json').write_text(json.dumps(r,indent=2))
print('files',sum(item['count'] for item in r.values()),'saved',sum(item['before']-item['after'] for item in r.values()),'free',shutil.disk_usage(w).free,'volumeDelta',shutil.disk_usage(w).free-before)
