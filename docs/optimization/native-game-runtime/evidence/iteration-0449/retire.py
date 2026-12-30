import subprocess,os,json,shutil
from pathlib import Path
import hashlib,ctypes
b=Path("build/native-game-runtime").resolve()
d=Path("docs/optimization/native-game-runtime/evidence")
def pin(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
w=b/'iteration-0449'
paths=[d0/k for d0 in (w,) for k in ('candidate-src','pair','test-plain','test-asan')]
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
p=w/'pair'
assert w.resolve()==Path('C:/Users/Administrator/Documents/Codex/CODPORT-SP-native-game-runtime/build/native-game-runtime/iteration-0449')
info=json.loads((w/'space.json').read_bytes())['iteration-0449/pair']
count,h,n=stats(p)
assert h==info['digest'] and count==info['count'] and n==info['after']
artifacts=json.loads((w/'BUILD_INPUTS.json').read_bytes())['artifacts']
for name,val in artifacts.items():assert pin(p/'bin'/name)==val['sha256']
targets=json.loads((w/'candidate-src/tools/windows-x86.json').read_bytes())
files=[p/'obj'/name/(Path(src).stem+'.obj') for name,t in targets.items() for src in t['objects']]
assert len(set(files))==299 and set(files)==set((p/'obj').glob('*/*.obj'))
assert all(path==path.resolve() and path.is_relative_to(p/'obj') and path.is_file() and path.suffix=='.obj' and path.stat().st_nlink==1 for path in files)
digest={path:pin(path) for path in files}
r=dict(pre_digest=h,count=len(files),compressed_bytes=sum(ctypes.windll.kernel32.GetCompressedFileSizeW(str(q),None) for q in files))
for path in files:
    assert path==path.resolve() and path.stat().st_nlink==1 and pin(path)==digest[path]
    path.unlink()
assert not list((p/'obj').glob('*/*.obj'))
for name,val in artifacts.items():assert pin(p/'bin'/name)==val['sha256']
print(r)
(w/'objects.json').write_bytes((json.dumps(r,indent=2)+'\n').encode())
