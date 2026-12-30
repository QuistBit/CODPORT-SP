"""Read-only Training prefix observer. No command, timeout or continuation authority."""
import json
from pathlib import Path
import re
import sys

FAIL = re.compile(r'^(\[GSC R77] .*failed|\[GSC] paused frame lost|\[native frame] .*failed|'
                  r'\[R227] .*failed|\[R229] finale frame refused|\[E0330 ROUTE] refused|'
                  r'\[R223] Moody motion failed|\[R232] original turret course frame refused|'
                  r'\[GSC R(?:113|123|243)] .*(?:failed|refused)|\[Campaign] changelevel .*refused|'
                  r'\[Foley private] .*refused|ERROR:|----- Server Shutdown -----)')
GATES = ('[R229] ORIGINAL_MISSION_FADE_STARTED', '[R229] ORIGINAL_VICTORY_SCREEN_REQUESTED',
         '[R229] ORIGINAL_NEXT_MAP_QUEUED us_intro', 'Server: us_intro')
ROW = ('[E0335 PLAYER]', '[E0337 INVENTORY]', '[E0334 STANCE]', '[E0330 ROUTE]')


def scan(lines):
    q = done = uses = gate = 0
    now = -1
    press = last = None
    marks, ready, slots = {}, {}, {}
    where = 0
    out = dict(completed=marks, ready=ready, slots=slots)

    def report(status):
        return dict(out, status=status, line=where, last=last, done=done,
                    use_rows=uses, gate=gate, last_seq=q, pending_press=press)

    def need(ok, what):
        if not ok:
            raise ValueError(what)

    def field(row, name):
        values = re.findall(r'(?:^| )'+name+r'=(\S+)', row)
        need(len(values) == 1, name)
        return values[0]

    try:
        boot = 0
        while where < len(lines):
            line = lines[where]
            where += 1
            if line == 'Server: training':
                need(boot == 0, 'training restart')
                boot = 1
                continue
            if not boot:
                need(not line.startswith('Server: '), 'prior map')
                continue
            if FAIL.match(line):
                out['reason'] = 'shutdown' if line.startswith('-----') else 'runtime refusal'
                return report('stop')
            if line.startswith('[GSC R77] prepared '):
                need(boot == 1 and 'maps/training.gsc ' in line, 'preparation')
                boot = 2
            elif line.startswith('[GSC R77] started '):
                need(boot == 2, 'session restart')
                boot = 3
            elif line.startswith('[E0337 UI]'):
                need(boot == 3 and line == '[E0337 UI] stock pregame click start=1 pause=0 catcher=0', 'UI')
                boot = 4
            elif line.startswith(('[R229] ORIGINAL_', 'Server: ')):
                need(boot == 4 and line == GATES[gate], 'transition order')
                need(done >= 10 if gate == 0 else done == 11 and not press, 'early transition')
                gate += 1
                if gate == 4:
                    return report('us_intro')
            elif line.startswith('[CoD1 R90 USE]'):
                uses += 1
                need(uses <= 15, 'use count exceeds epoch limit')
            elif line.startswith(ROW + ('[E0330 OBJ]',)):
                need(boot == 4 and gate < 2, 'control outside observed run')
                need(int(field(line, 'seq')) == q+1, 'sequence')
                if line.startswith('[E0334 STANCE] request '):
                    need(not gate, 'request after fade')
                    need(not press and field(line,'button') in tuple('CNTWYH'), 'request')
                    q += 1
                    continue
                if line.startswith('[E0330 ROUTE] press '):
                    need(not press and not gate, 'overlapping press or after fade')
                    press = field(line, 'button')
                    continue
                need(line.startswith(ROW[0]+' '), 'orphan row')
                group = lines[where-1:where+15]
                if len(group) < 16:
                    need(not any(FAIL.match(s) or s.startswith('Server: ') for s in group), 'failure during sample')
                    return report('partial_sample')
                event = 'release' if press else 'sample'
                snap = int(field(line, 'snap'))
                need(snap >= now and snap % 50 == 0, 'clock')
                for tag, row in zip(ROW, group):
                    need(row.startswith(f'{tag} {event} seq={q+1} ') and int(field(row,'snap')) == snap, 'mixed sample')
                states = ''
                for n, row in enumerate(group[4:],1):
                    prefix = f'[E0330 OBJ] seq={q+1} index={n} state='
                    need(row.startswith(prefix), 'objective row')
                    if n < 12:
                        states += field(row, 'state')
                    else:
                        need(row == prefix+' org=', 'extra objective')
                count = states.count('3')
                need(count in (done, done+1) and states == '3'*count+('4'+'1'*(10-count) if count < 11 else ''), 'objective chain')
                w, st, clip = (int(field(line, n)) for n in ('weapon','state','clip'))
                inv = group[1]
                inventory = field(inv, 'slots')
                selected, pred, cmd = (int(field(inv,n)) for n in ('selected','predicted','command'))
                q += 1
                now = snap
                where += 15
                last = [q,snap,w,st,clip,inventory,selected,pred,cmd]
                if done in (5,6,7):
                    target = (42,12,42)[done-5]
                    pair = '36,42' if done == 5 else '12,42'
                    if inventory == pair and selected == cmd == target:
                        slots.setdefault(done+1, last)
                        if w == target and st == 0 and clip > 0:
                            ready.setdefault(done+1,last)
                if count > done:
                    done = count
                    marks[done] = last
                press = None
        return report('pending_press' if press else 'prefix' if last else 'waiting')
    except (ValueError, IndexError) as e:
        out['reason'] = str(e)
        return report('invalid')


if __name__ == '__main__':
    result = scan(Path(sys.argv[1]).read_bytes().decode('latin1').splitlines())
    print(json.dumps(result, sort_keys=True))
    sys.exit(0 if result['status']=='us_intro' else 1 if result['status'] in ('invalid','stop') else 2)
