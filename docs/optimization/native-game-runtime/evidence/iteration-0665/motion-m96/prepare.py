"""Write only a small fixture into an empty worker directory."""
from pathlib import Path
import runpy
import sys
import hashlib

here = Path(__file__).resolve().parent
guarded = runpy.run_path(str(here.parent/'motion-m95/check.py'))['guarded']
source = Path(sys.argv[1])
dest = Path(sys.argv[2])
if not dest.is_dir() or any(dest.iterdir()):
    raise ValueError('empty worker directory required')
body = guarded(source.read_bytes())
parts = {'buttons.inc':body[:body.index(b'static void CG_E0330RouteSample(')],
         'frame.inc':body[body.index(b'static void CG_E0330RouteFrame('):],
         'test.c':(here/'test.c').read_bytes()}
for name, data in parts.items():
    with (dest/name).open('xb') as handle:
        handle.write(data)
    print(name, len(data), hashlib.sha256(data).hexdigest())
