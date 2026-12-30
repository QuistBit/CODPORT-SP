"""M90, only on top of the exact M89 output, emit an isolated diff."""
from pathlib import Path
import difflib
import hashlib
import runpy
import sys

m89 = runpy.run_path(str(Path(__file__).resolve().parent.parent/'motion-m89/stage.py'))
source = m89['source']
FRAME = m89['FRAME']
digest = lambda b: hashlib.sha256(b).hexdigest()


def parent():
    return m89['candidate'](source(FRAME), source(m89['TEST']))[FRAME]


def candidate(frame):
    if digest(frame) != '542f6115d08d89ef0e0d81fa17148a1e4b702509e061b984215ccf9da7e25cd3':
        raise ValueError('Expected M89 LF source')
    idx = frame.index(b'static int GscTestNativeFrameAdvance(')
    tail = frame[idx:]
    for old, new, count in [
            (b'GscSessionSnapshot s;', b'GscSessionTiming s;', 1),
            (b'gsc_session_snapshot(gscTestSession,&s)', b'gsc_session_timing(gscTestSession,&s)', 2),
            (b's.error[0]', b's.has_error', 2)]:
        if tail.count(old) != count:
            raise ValueError('Unexpected frame reader')
        tail = tail.replace(old, new)
    return frame[:idx] + tail


if __name__ == '__main__':
    old = parent()
    sys.stdout.buffer.write(''.join(difflib.unified_diff(
        old.decode().splitlines(True), candidate(old).decode().splitlines(True),
        fromfile='a/'+FRAME, tofile='b/'+FRAME)).encode())
