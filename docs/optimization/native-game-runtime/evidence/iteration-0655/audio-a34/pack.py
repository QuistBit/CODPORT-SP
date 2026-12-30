from pathlib import Path
import hashlib,json,sys,zipfile
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
pins=json.loads((here.parent/'audio-a32/sources.json').read_bytes())
with zipfile.ZipFile(sys.argv[1],'x',compression=zipfile.ZIP_STORED) as target:
    for source,sha in sorted(pins.items()):
        blob=(here.parent/source).read_bytes().replace(b'\r\n',b'\n')
        assert hashlib.sha256(blob).hexdigest()==sha
        target.writestr(zipfile.ZipInfo(Path(source).name),blob)
    target.writestr(zipfile.ZipInfo('__main__.py'),(here/'read34.py').read_bytes().replace(b'\r\n',b'\n'))
print(hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest())
