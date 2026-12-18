from pathlib import Path
import sys,hashlib,json
here=Path(__file__).parent
overlay,object40,original,native,folder=map(Path,sys.argv[1:])
root=overlay/'src/game/gsc_host'
text=native.read_text()
k=text.index('enum { NATIVE_BEGIN')
enum=text[k:text.index(';',k)+1]
a=text.index('  profilePart.source42=')
tail=text[a:text.index(';',text.index('  C1FP35_End(stageAtStart',a))+1]
folder.mkdir()
(folder/'temp').mkdir()
(folder/'enum42.inc').write_text(enum+'\n')
(folder/'end42.inc').write_text(tail+'\n')
for name in ['main','host']:
    lines=['#define A40_MAIN_UNIT 1'] if name=='main' else ['#define HOST_UNIT 1']
    lines.append('#define PROFILE "'+(root/'g_cod1_frame_profile35.h').resolve().as_posix()+'"')
    for tag,path in [('SESSION',original/'src/game/cod1_gsc/gsc_session.h'),('VMOBS',root/'g_cod1_vm_profile53.h'),('TQUEUE',original/'src/game/g_cod1_trigger_queue.h'),('TRIGGER',root/'g_cod1_trigger_queue_host.inc')]:
        lines.append('#define '+tag+' "'+path.resolve().as_posix()+'"')
    lines.append('#include "'+(here/'trial.c').resolve().as_posix()+'"')
    (folder/(name+'.c')).write_text('\n'.join(lines)+'\n')
print(json.dumps(dict(units=2,reuse=hashlib.sha256(object40.read_bytes()).hexdigest())))
