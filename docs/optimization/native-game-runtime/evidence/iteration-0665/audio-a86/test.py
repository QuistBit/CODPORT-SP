from pathlib import Path
import runpy
import sys
import subprocess

m = runpy.run_path(str(Path(__file__).with_name('briefing.py')))
p = m['pin']
for path,digest in p['files'].items():
    raw = subprocess.check_output(['git','show',p['rev']+':'+path],cwd=m['HERE'])
    assert m['sha'](raw)==digest
    if path.endswith('/cg_e0330_route.inc'):
        old = raw
body = old.replace(b'char enabled[8], data[8]',b'char enabled[MAX_QPATH+1], data[8]')
body = body.replace(b'!strcmp(enabled, "1")',b'enabled[0] && cgs.mapname[0] && !strcmp(enabled, cgs.mapname)')
assert m['sha'](body)==p['guard']
guard = m['guard']
total = 0


def reject(fn,*args):
    global total
    try:
        fn(*args)
    except AssertionError:
        total += 1
        return
    raise AssertionError('unsafe acceptance')


reject(guard,old,{})
reject(guard,body,dict(settings={'cg_e0330Route':'1'}))
rows = m['read'](Path(sys.argv[1]),p['consoles'][1])
i = rows.index('Server: us_intro')
k = rows.index('Server: pathfinder')
r = rows[i:k]
check = m['dialogue']
controls = m['controls']
analyze = m['analyze']
reject(analyze,rows,True)
for tag in ('[voice start]','[sound completion]','[E0331 ENGINE_DRAIN]','[E0331 CG_FINISH]',
            '[Campaign] CHANGELEVEL_QUEUED'):
    j = max(i for i,s in enumerate(r) if s.startswith(tag))
    reject(check,r[:j]+r[j+1:])
    reject(check,r[:j]+[r[j]]+r[j:])
for token in ('[E0330 ROUTE] release','[E0334 STANCE] request','[E0330 OBJ]','[E0330 ROUTE] sample'):
    j = next(i for i,s in enumerate(r) if s.startswith(token))
    reject(controls,r[:j]+r[j+1:])
j = next(i for i,s in enumerate(r) if s.startswith('[E0331 ENGINE_START]'))
reject(check,r[:j]+[r[j].replace('generation=1','generation=2')]+r[j+1:])
j = next(i for i,s in enumerate(r) if s.startswith('[E0331 ENGINE_DRAIN]'))
reject(check,r[:j]+[r[j].split('clock=')[0]+'clock=0']+r[j+1:])
j = next(i for i,s in enumerate(r) if s.startswith('[Campaign] CHANGELEVEL_QUEUED'))
deadline = next(s.split('deadline=')[1] for s in r if s.startswith('[Campaign] CHANGELEVEL_FADE'))
reject(check,r[:j]+[r[j].split('tick=')[0]+'tick='+deadline]+r[j+1:])
# Erasing all control markers leaves a coherent voice projection, including the body cue.
# This intentionally damaged list is never supplied as an accepted console.
mutated = [s for s in r if not s.startswith(m['TAGS'])]
assert controls(mutated)[0]==[] and check(mutated)[0]==check(r)[0]
assert m['sha'](body)!=m['sha'](old)
print('guard matched; negative cases',total,'; wholesale control omission cannot be detected from voice alone')
