from pathlib import Path
import sys,json,hashlib
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).parent
overlay,original,dest=map(Path,sys.argv[1:])
pins=json.loads((here/'SOURCE.json').read_bytes())
src=overlay/'src/game/gsc_host'
base=original/'src/game/gsc_host'
def absolute(p):return '"'+p.resolve().as_posix()+'"'
for x in [base/'g_cod1_frame_profile35.h',base/'g_cod1_anim_profile31.inc',base/'g_cod1_phase_profile46.h']:
    assert hashlib.sha256(x.read_bytes()).hexdigest()==pins[x.name]
dest.mkdir()
(dest/'temp').mkdir()
for job in ('frame0','frame1','host1','anim0','anim1','driver'):
    lines=[]
    if job!='driver':
        d=src if job.endswith('1') else base
        if job.startswith('anim'):
            lines=['#define ANIM_UNIT','#define PROFILE '+absolute(d/'g_cod1_anim_profile31.inc'),
                   '#define PHASE '+absolute(d/'g_cod1_phase_profile46.h')]
            if job=='anim1':lines.append('#define RECEIPT')
        else:
            lines=['#define FRAME_UNIT','#define PROFILE '+absolute(d/'g_cod1_frame_profile35.h')]
            if job=='frame1':lines.append('#define A40_MAIN_UNIT 1')
        lines.append('#define RUN '+job)
    lines.append('#include '+absolute(here/'probe.c'))
    (dest/(job+'.c')).write_text('\n'.join(lines)+'\n')
print(json.dumps(dict(units=6,local=True)))
