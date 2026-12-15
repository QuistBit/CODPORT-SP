from pathlib import Path
w=Path('build/native-game-runtime/iteration-0524')
tests=['native_turret_'+n+'_test.c' for n in ('events','session_bridge','game')]
for name in tests:
    raw=(Path('tools/tests')/name).read_bytes()
    assert b'../../src/game/' in raw
    body=raw.replace(b'../../src/game/',b'candidate-src/src/game/')
    if name==tests[0]:
        # E0465 requalified active self-notification using the ENGINE archive.
        # The old assertion predates this distinction between queued and
        # active tasks. Test both observers and require normal continuation.
        old=b'(mode==1?0:(1<<9))'
        assert body.count(old)==1
        body=body.replace(old,b'(1<<9)')
    if __name__=='verify':assert (w/name).read_bytes()==body
    else:(w/name).write_bytes(body)
