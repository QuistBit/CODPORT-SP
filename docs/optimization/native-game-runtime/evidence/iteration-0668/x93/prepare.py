"""Generate X92 unchanged, then fix only the fixture declaration order."""
from pathlib import Path
import hashlib
import subprocess
import sys

if not __debug__:
    raise RuntimeError('Assertions required')
trial=Path(sys.argv[1]).resolve()
assert trial.is_relative_to(Path('build/worker/x93').resolve()) and not trial.exists()
subprocess.run([sys.executable,'-I','-B',Path(__file__).parent.parent/'x92/project.py',trial],check=True)
p=trial/'probe.c'
raw=p.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='797f915b080d7e47e3c889672a2693d5f0e4075626117855c42fbce569e344d6'
decl=b'static C1GANotifyState flags[3];\n'
inc=b'#include "types.inc"\n'
assert raw.count(decl)==raw.count(inc)==1
fixed=raw.replace(decl,b'').replace(inc,inc+decl)
assert fixed.index(decl)<fixed.index(b'flags[2].generation[4]')<raw.index(decl)
assert sorted(fixed.splitlines())==sorted(raw.splitlines())
p.write_bytes(fixed)
print('X93',hashlib.sha256(fixed).hexdigest())
