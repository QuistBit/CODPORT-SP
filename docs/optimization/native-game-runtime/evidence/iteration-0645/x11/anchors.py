"""Read-only X11 placement plan for the pristine /0641 candidate. No disk writes."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
PINS = json.loads((HERE / 'inputs.json').read_bytes())
DRIVER = 'cod1_gsc/gsc_vm_r243_controller_driver.inc'
SESSION = 'cod1_gsc/gsc_session_r237_frame_buckets.inc'
HOST = 'gsc_host/g_cod1_map_controller_frame.inc'
PROTO = 'void X11Main(const GscRuntime *,const GscEntityRef *,uint64_t,uint64_t,const char *,int,int);'
BRIDGE = 'void X11Ready(const GscSession *,uint64_t,const GscEntityRef *,uint64_t,uint64_t,int);'
MAIN = (HERE / 'main.inc').read_text(encoding='ascii').strip()
SESSION_CODE = PROTO + '\n' + BRIDGE + '''
void X11Ready(const GscSession *s,uint64_t id,const GscEntityRef *e,uint64_t serial,uint64_t frame,int ready){
 if(s&&session_id_matches(s,id)&&s->runtime)
  X11Main(s->runtime,e,serial,frame,"ready",ready,-1);
}'''
HOST_CODE = '  {extern ' + BRIDGE + '''
   X11Ready(gscTestSession,gscTestId,&row.lease.entity,row.lease.serial,c->q.generation,ready);}'''


def probe(edge, rc='-2', frontier='-1', src='copied->'):
    return f' X11Main(r,&{src}entity,{src}actor_serial,{src}frame_generation,"{edge}",{rc},{frontier});'


# (1-based line, anchor substring, insert after, new text)
PLAN = {
    DRIVER: [
        (264, 'static int r243_replace_main(', False, PROTO + '\n' + MAIN),
        (306, '--t->retained_owner_refs;', True, probe('unref', 'matched', src='l->q.')),
        (337, 'r->r243_controller_busy=1;r->advancing=1;', True, probe('prefix.in')),
        (377, 'i=l->host.normal_update(', False, probe('update.in')),
        (377, 'i=l->host.normal_update(', True, probe('update.out', 'i', 'frontier')),
        (396, 'if(ok)*out=result;', True, probe('prefix.out', 'ok', 'ok?result.frontier:-1')),
    ],
    SESSION: [(27, 'int gsc_session_r237_frame_view(', False, SESSION_CODE)],
    HOST: [(25, 'int ready=G_Cod1MapControllerReady(', True, HOST_CODE)],
}


def render(files):
    for name, digest in PINS.items():
        if sha256(files[name]).hexdigest() != digest:
            raise ValueError(f'foreign input: {name}')
    result = {}
    for name, edits in PLAN.items():
        data = files[name]
        nl = b'\r\n' if b'\r\n' in data else b'\n'
        lines = data.splitlines(keepends=True)
        for line, anchor, after, code in reversed(edits):
            if anchor.encode() not in lines[line-1]:
                raise ValueError(f'anchor: {name}:{line}')
            pos = line - 1 + after
            lines.insert(pos, nl.join(code.encode('ascii').splitlines()) + nl)
        result[name] = b''.join(lines)
    return result


def verify(candidate):
    files = {name: (Path(candidate)/'src/game'/name).read_bytes() for name in PINS}
    out = render(files)
    for name in files:
        try:
            render({**files, name: files[name]+b' '})
        except ValueError as exc:
            if str(exc) != 'foreign input: '+name:
                raise
        else:
            raise ValueError('changed file accepted')
    for name, data in out.items():
        lines = data.splitlines(keepends=True)
        for line, _, after, code in PLAN[name]:
            pos = line - 1 + after
            del lines[pos:pos+len(code.splitlines())]
        if b''.join(lines) != files[name]:
            raise ValueError('non-additive edit')
        print(name, len(PLAN[name]), sha256(data).hexdigest())
    # No extra script, scheduler, certificate, admission or controller calls.
    calls = set(re.findall(r'\b(\w+)\s*\(', MAIN))
    if calls != {'X11Main','if','for','state_ref_equal','task_member','strncmp','sizeof','G_Printf','X11U'}:
        raise ValueError(calls)
    for guard in ('state_ref_equal(&p->entity,e)', 'n==1&&o->runtime==r->array_token',
                  'o->actor_serial==serial', 'frame==r->r237_frame_generation',
                  'member&&o->task->serial==o->task_serial',
                  'scope&&state_ref_equal(&t->event_owner,e)',
                  'state_ref_equal(&s->owner,e)', 'event&&name&&target'):
        if guard not in MAIN:
            raise ValueError('missing identity check: '+guard)
    fmt, args = MAIN.split('G_Printf("',1)[1].split('",',1)
    args = re.sub(r'state_ref_equal\([^)]*\)', 'equal', args).split(');',1)[0].split(',')
    specs = re.findall(r'%(?:llu|d|s|u)', fmt)
    if len(args) != len(specs) or any((spec=='%llu') != ('X11U(' in arg)
                                     for spec, arg in zip(specs, args)):
        raise ValueError('log argument mismatch')
    print(len(specs), 'log fields')
    if MAIN.index('task_member(') > MAIN.index('o->task->serial'):
        raise ValueError('unguarded task read')
    print(len(PINS), 'foreign inputs rejected, all insertions reversible')


if __name__ == '__main__':
    verify(sys.argv[1])
