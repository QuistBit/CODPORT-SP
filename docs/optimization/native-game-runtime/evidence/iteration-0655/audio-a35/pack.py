from pathlib import Path
import sys,zipfile,hashlib
here=Path(__file__).resolve().parent
with zipfile.ZipFile(sys.argv[1],'x',compression=zipfile.ZIP_STORED) as target:
    for source,name in (('course.py','__main__.py'),('windows.py','windows.py')):
        target.writestr(zipfile.ZipInfo(name),(here/source).read_bytes().replace(b'\r\n',b'\n'))
print(hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest())
