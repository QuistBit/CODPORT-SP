"""Control stop after a completed tick while the local tag still moves."""
from pathlib import Path
import sys,hashlib
def early(game,engine):
    f=Path('docs/optimization/native-game-runtime/evidence/iteration-0412/clock.py')
    src=f.read_text(encoding='utf-8-sig').split('assert sent==')[0]
    assert src.count('    else:raise AssertionError(tick)')==1
    src=src.replace('    else:raise AssertionError(tick)',"""    else:raise AssertionError(tick)
    if tick==10:
        assert not resume and not sent
        before=state(1)
        note=0
        execute('controlled early stop',0x20036f60,[109,'free'])
        assert not get(ent+0x29c) and not state(1)[0] and not word(strings+8*42)
        assert before[0]==42 and before[2:]==state(1)[2:]""")
    d={'__file__':str(f)}
    args=sys.argv
    try:
        sys.argv=[str(f),str(game),str(engine),'uninterrupted']
        exec(compile(src,str(f),'exec'),d)
    finally:sys.argv=args
    assert len(d['steps'])==134 and not d['sent'] and not any(s[2] for s in d['steps'])
    return bytes(d['trace'])
if __name__=='__main__':print(hashlib.sha256(early(sys.argv[1],sys.argv[2])).hexdigest())
