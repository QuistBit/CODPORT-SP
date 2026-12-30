"""M89: return two independent LF alternatives against committed E0665."""
from hashlib import sha256
import subprocess

BASE = '6927cfd6169014ab6d7ad53c81a262b08c1dcc2c'
SRC = '5ce825f4a3a0d8ca2055551ee51560e830866e92'
FRAME = 'src/game/gsc_host/g_cod1_native_thread_frame.inc'
TEST = 'tools/tests/actor_read_phase_test.c'


def source(name):
    return subprocess.check_output(['git', 'show', BASE+':'+name])


def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError('missing or ambiguous anchor')
    return s.replace(old, new)


def candidate(frame, test):
    if (sha256(frame).hexdigest() != '431fdd4db7413a3588e05ccf22700ddfb360e7d2c3efbcc73d7bad41f04e77a2'
            or sha256(test).hexdigest() != 'd40a686fd54703ffaef2cae62b492bad53e143caee580376cdb10b2467fee545'):
        raise ValueError('source pair drift')
    s = frame.decode()
    begin = s.index('int G_Cod1GscActorReadPhase(')
    end = s.index('\n}', begin)+2
    new = once(s[begin:end], 'GscSessionSnapshot s;', 'GscSessionTiming s;')
    new = once(new, 'gsc_session_snapshot(', 'gsc_session_timing(')
    new = once(new, 's.error[0]', 's.has_error')
    t = test.decode()
    old = next(line for line in t.splitlines() if line.startswith('int gsc_session_snapshot('))
    t = once(t, old, '''int gsc_session_timing(const GscSession*s,GscSessionTiming*out){
 if(!s||!out||!snapshotReady)return 0;
 memset(out,0,sizeof(*out));out->session_id=snapshot.session_id;
 out->origin_host_ms=snapshot.origin_host_ms;out->last_host_ms=snapshot.last_host_ms;
 out->state=snapshot.state;out->busy=snapshot.busy;out->logical_ms=snapshot.logical_ms;
 out->has_error=snapshot.error[0]!=0;return 1;
}''')
    t = once(t, 'case 7:gscFrameCursor.nativeStage=NATIVE_CURRENT;', 'case 7:gscFrameCursor.nativeStage=NATIVE_BEGIN;')
    return {FRAME: (s[:begin]+new+s[end:]).encode(), TEST: t.encode()}


if __name__ == '__main__':
    import difflib
    import sys
    for name, result in candidate(source(FRAME), source(TEST)).items():
        sys.stdout.buffer.write(''.join(difflib.unified_diff(
            source(name).decode().splitlines(True), result.decode().splitlines(True),
            fromfile='a/'+name, tofile='b/'+name)).encode())
