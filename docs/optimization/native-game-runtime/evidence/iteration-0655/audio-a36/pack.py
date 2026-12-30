from pathlib import Path
import sys,zipfile,hashlib,json
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
pins=json.loads((here.parent/'audio-a32/sources.json').read_bytes())
with zipfile.ZipFile(sys.argv[1],'x',compression=zipfile.ZIP_STORED) as target:
    for source,name in (('projection.py','__main__.py'),('account.py','account.py'),
                        ('../audio-a27/read27.py','read27.py'),('../audio-a28/join.py','join.py')):
        blob=(here/source).read_bytes().replace(b'\r\n',b'\n')
        if source.startswith('../'):assert hashlib.sha256(blob).hexdigest()==pins[source[3:]]
        target.writestr(zipfile.ZipInfo(name),blob)
print(hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest())
