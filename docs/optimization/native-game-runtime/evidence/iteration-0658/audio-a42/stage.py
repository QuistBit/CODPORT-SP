"""Overlay only two files over pinned A40 + A30 inputs."""
from pathlib import Path
import sys,json,hashlib
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).parent
def sub(s,old,new):
    assert s.count(old)==1,old
    return s.replace(old,new)
def header(s):
    s=sub(s,'int tick;} c1fp35Token;', 'int tick;unsigned source42;} c1fp35Token;')
    s=sub(s,'static void C1FP35_Flush(void){',(here/'ledger42.inc').read_text()+'static void C1FP35_Flush(void){')
    k=' for(i=0;i<C1FP35_STAGES;i++)if(c1fp35.stage[i].calls)'
    s=sub(s,k,'#ifndef A40_MAIN_UNIT\n A42Store();\n#endif\n'+k)
    k=' if(elapsed>s->maxCall)s->maxCall=elapsed;'
    s=sub(s,k,k+'\n#ifndef A40_MAIN_UNIT\n if(stage==C1FP35_NATIVE_OTHER)A42Add(t.source42,elapsed,status);\n#endif')
    k=' unsigned before=a40.rows;'
    return sub(s,k,k+'\n#ifdef A40_MAIN_UNIT\n A42Report();\n#endif')
def dispatch(s):
    # Reject future changes to the raw stage IDs before the loop can run.
    pos=s.index('enum { NATIVE_BEGIN')
    end=s.index(';',pos)+1
    enum=s[pos:end]
    tags='BEGIN TRIGGERS GOALS RIG JUMPER_BEGIN MOODY_BEGIN COURSE MOODY_END JUMPER_END CURRENT EXCLUSIVE'.split()
    assert ''.join(enum.split())=='enum{'+','.join('NATIVE_'+v for v in tags)+'};'
    k='  C1FP35_End(stageAtStart==NATIVE_COURSE'
    return sub(s,k,'  profilePart.source42=(unsigned)stageAtStart;\n'+k)
def stage(w,dest):
    paths=[w/'a40/overlay01/src/game/gsc_host/g_cod1_frame_profile35.h',
           w/'a30/overlay01/game/src/game/gsc_host/g_cod1_native_thread_frame.inc']
    pins=['3fa2e11f65877c0688a90c728ecb4565422ee9b58c83d36fae61188e835dc850',
          '0e0775518fb7b746cfabbed4ab64de49e16013e158d0232efc73815a363437e5']
    assert not dest.exists()
    result={}
    for path,fn,pin in zip(paths,[header,dispatch],pins):
        b=path.read_bytes()
        assert hashlib.sha256(b).hexdigest()==pin
        before=path.read_text()
        after=fn(before)
        for tag in ('QueryPerformanceCounter(', 'QueryPerformanceFrequency(', 'C1FP35_Begin(', 'C1FP35_End('):
            assert before.count(tag)==after.count(tag)
        data=after.replace('\n','\r\n' if b'\r\n' in b else '\n').encode()
        target=dest/'src/game/gsc_host'/path.name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.open('xb').write(data)
        result[path.name]=dict(old=pin,new=hashlib.sha256(data).hexdigest(),net_lines=after.count('\n')-before.count('\n'))
    print(json.dumps(result))
if __name__=='__main__':stage(*map(Path,sys.argv[1:]))
