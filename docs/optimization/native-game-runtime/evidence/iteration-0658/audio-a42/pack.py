from pathlib import Path
import sys,zipfile,hashlib
if not __debug__:raise RuntimeError('assertions required')
src,dest=map(Path,sys.argv[1:])
assert hashlib.sha256(src.read_bytes()).hexdigest()=='0a693e5632c14724ec9072e5fba43d7bfde92c13de82f6925004d5ef82baa929'
with zipfile.ZipFile(src) as z:files={k:z.read(k) for k in z.namelist()}
files['verify40.py']=files.pop('__main__.py')
files['__main__.py']=Path(__file__).with_name('verify42.py').read_bytes().replace(b'\r\n',b'\n')
with zipfile.ZipFile(dest,'x') as z:
    for name in sorted(files):
        info=zipfile.ZipInfo(name)
        info.create_system=0
        z.writestr(info,files[name])
print(hashlib.sha256(dest.read_bytes()).hexdigest())
