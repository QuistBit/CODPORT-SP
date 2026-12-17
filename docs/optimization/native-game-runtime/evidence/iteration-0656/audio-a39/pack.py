from pathlib import Path
import zipfile,hashlib,sys
if not __debug__:raise RuntimeError('assertions required')
w=Path(sys.argv[1])
def read(p,expected):
    assert hashlib.sha256(p.read_bytes()).hexdigest()==expected
    with zipfile.ZipFile(p) as z:return {k:z.read(k) for k in z.namelist()}
files=read(w/'a38/training38.pyz','294801c8eb7d3db8b2952fa530275bcbe9c02ad3acb2b77a5fa3ff75291c1c9f')
course=read(w/'a35/course35.pyz','501a27c98148adaca3df191999e72f9b344598d90be9c6df2c4aaabc41f08ac0')
gate,sep,_=files.pop('__main__.py').partition(b'try:data=train()')
assert sep
files['gate38.py']=gate
files['course.py']=course.pop('__main__.py')
files.update(course)
files['__main__.py']=Path(__file__).with_name('profile39.py').read_bytes().replace(b'\r\n',b'\n')
p=Path(sys.argv[2])
with zipfile.ZipFile(p,'x') as z:
    for name in sorted(files):
        info=zipfile.ZipInfo(name)
        info.create_system=0
        z.writestr(info,files[name])
print(hashlib.sha256(p.read_bytes()).hexdigest())
