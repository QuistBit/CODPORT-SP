"""Read the E0598-format handoff only. M83/M91 retain route ownership."""
import json
import re
import sys
from pathlib import Path

SAVE = 'CoD1 save refused: GSC VM/Session state is not serialized'
PROFILE = r'\[Campaign R47E\] native map profile={} epoch=([1-9]\d*)'
SCRIPT = r'\[GSC R77\] prepared maps/{}\.gsc \(no effects during load\)'
START = r'\[GSC R77\] started at game time (\d+)ms'
VOICE = r'\[voice start\] owner=0 tick=(\d+) seq=([1-9]\d*) alias=us_introbrief_foley1'
DONE = r'\[sound completion\] owner=0 tick=(\d+) seq=([1-9]\d*) event=sounddone woken=([1-9]\d*)'
GATES = [
    ('profile_training', PROFILE.format('training')),
    ('prepared_training', SCRIPT.format('training')),
    ('started_training', START),
    ('fade', r'\[R229\] ORIGINAL_MISSION_FADE_STARTED'),
    ('victory', r'\[R229\] ORIGINAL_VICTORY_SCREEN_REQUESTED'),
    ('queued', r'\[R229\] ORIGINAL_NEXT_MAP_QUEUED us_intro'),
    ('spawn', '------ Server Initialization ------'),
    ('server_intro', 'Server: us_intro'),
    ('profile_intro', PROFILE.format('us_intro')),
    ('prepared_intro', SCRIPT.format('us_intro')),
    ('await_begin', r'\[GSC R104\] prepared startup awaits completed ClientBegin; no script executed'),
    ('started_intro', START),
    ('voice', VOICE),
    ('wake', DONE),
]
FAIL = re.compile(r'^(\[(?:GSC |R22[79]\]|native frame\]|Campaign\]).*(?:failed|refused|not selected|shutdown HUD cleanup)|-+ Server Shutdown|ERROR:|----- CL_Shutdown)')
MARKERS = ('Server: ', '------ Server Initialization', '[Campaign R47E] native map profile=',
           '[GSC R77] prepared maps/', '[GSC R77] started at game time', '[R229] ORIGINAL_')


def progress(lines):
    out = dict(status='incomplete', lines={}, refusals=dict(training=0, transition=0, intro=0))
    at = out['lines']
    i = 0
    sample = None
    objectives = []
    for n, line in enumerate(lines, 1):
        if not at:
            if line == 'Server: training':
                at['server_training'] = n
            elif line.startswith('Server: '):
                return dict(out, status='stop', reason='wrong first world', line=n)
            continue
        key, pattern = GATES[i]
        if line == SAVE:
            bucket = 'intro' if 'server_intro' in at else 'transition' if 'fade' in at else 'training'
            out['refusals'][bucket] += 1
            continue
        if FAIL.search(line):
            return dict(out, status='stop', line=n, reason='failure or shutdown', expected=key)
        if line.startswith('[E0335 PLAYER] sample'):
            if 'started_training' not in at or 'victory' in at:
                return dict(out, status='stop', line=n, reason='sample outside Training window')
            sample = re.match(r'\[E0335 PLAYER\] sample seq=(\d+) snap=(\d+) ', line)
            objectives = []
            at['player'] = n
        if line.startswith('[E0330 OBJ] ') and 'player' in at:
            if 'victory' in at:
                return dict(out, status='stop', line=n, reason='late objective')
            match = re.fullmatch(r'\[E0330 OBJ\] seq=(\d+) index=(\d+) state=(\d*) org=(.*)', line)
            objectives.append(match.groups() if match else None)
        m = re.fullmatch(pattern, line)
        if not m:
            if (line.startswith(MARKERS) or
                    ('server_intro' in at and line.startswith(('[voice start]', '[sound completion]',
                                                              '[GSC R104] prepared startup')))):
                return dict(out, status='stop', line=n, reason='unexpected marker', expected=key)
            continue
        if key == 'victory':
            if not sample or len(objectives) != 12 or any(
                    not row or row[:3] != (sample[1], str(k), '3' if k <= 11 else '')
                    or bool(row[3]) != (k <= 11)
                    for k, row in enumerate(objectives, 1)):
                return dict(out, status='stop', line=n, reason='unconfirmed last sample')
            out.update(seq=int(sample[1]), snap=int(sample[2]))
        if key.startswith(('started_', 'profile_')):
            out[key] = int(m[1])
        if key == 'voice':
            if int(m[1]) < out['started_intro']:
                return dict(out, status='stop', line=n, reason='voice before startup')
            out.update(voice_tick=int(m[1]), sequence=int(m[2]))
        if key == 'wake':
            if int(m[1]) < out['voice_tick'] or int(m[2]) != out['sequence']:
                return dict(out, status='stop', line=n, reason='unmatched notification')
            out.update(wake_tick=int(m[1]), woken=int(m[3]))
            at[key] = n
            return dict(out, status='first_wake')
        at[key] = n
        i += 1
    return dict(out, expected=GATES[i][0] if at else 'server_training')


if __name__ == '__main__':
    with Path(sys.argv[1]).open(encoding='latin1') as stream:
        result = progress(line.rstrip('\r\n') for line in stream)
    print(json.dumps(result, indent=2))
    sys.exit({'first_wake': 0, 'incomplete': 2, 'stop': 1}[result['status']])
