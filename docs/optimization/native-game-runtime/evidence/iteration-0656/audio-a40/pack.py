from pathlib import Path
import sys,zipfile,hashlib
if not __debug__:raise RuntimeError('assertions required')
src,dest=map(Path,sys.argv[1:])
assert hashlib.sha256(src.read_bytes()).hexdigest()=='1103d7b4a61a0bf198c435f077aba340b47adb94aa9020d4a47d90bffcbeddde'
with zipfile.ZipFile(src) as z:files={k:z.read(k) for k in z.namelist()}
files['profile39.py']=files.pop('__main__.py')
files['__main__.py']=Path(__file__).with_name('verify40.py').read_bytes().replace(b'\r\n',b'\n')
with zipfile.ZipFile(dest,'x') as z:
    for name in sorted(files):
        info=zipfile.ZipInfo(name)
        info.create_system=0
        z.writestr(info,files[name])
print(hashlib.sha256(dest.read_bytes()).hexdigest())
