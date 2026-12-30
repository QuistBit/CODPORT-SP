from pathlib import Path
import sys,zipfile,hashlib
if not __debug__:raise RuntimeError('assertions required')
src,dest=map(Path,sys.argv[1:])
assert hashlib.sha256(src.read_bytes()).hexdigest()=='977901051ad25b608e369f1486272c0947c5159caa50da59b87b7cb12b4b3ab1'
with zipfile.ZipFile(src) as z:files={k:z.read(k) for k in z.namelist()}
files['verify42.py']=files.pop('__main__.py')
files['__main__.py']=Path(__file__).with_name('verify43.py').read_bytes().replace(b'\r\n',b'\n')
with zipfile.ZipFile(dest,'x') as z:
    for name in sorted(files):
        info=zipfile.ZipInfo(name)
        info.create_system=0
        z.writestr(info,files[name])
print(hashlib.sha256(dest.read_bytes()).hexdigest())
