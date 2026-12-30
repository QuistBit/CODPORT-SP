"""Static linkage only. Read committed C and archived text, never an active run."""
import hashlib
from pathlib import Path
import re
import subprocess

REV = '9ac023f63f760d4de3f3733bccf8baa3caafea53'
GAME = 'src/game/'
VM = GAME+'cod1_gsc/gsc_'
HOST = GAME+'gsc_host/g_cod1_actor_'
BANK = 'src/qcommon/cod1_actor_scripted_bank14.h'
OLD = 'docs/optimization/native-game-runtime/evidence/iteration-0009/engine-logs.json'


def check(ok, label):
    if not ok:
        raise ValueError(label)


def load(path, *tokens):
    raw = subprocess.check_output(['git', 'show', REV+':'+path])
    print(hashlib.sha256(raw).hexdigest(), path)
    s = raw.decode('utf-8-sig')
    i = 0
    for token in tokens:
        i = s.index(token, i) + len(token)
    return s


load(HOST+'scripted_resources.inc', '#define COD1_TOWER_GREETING', 'cod1_actor_scripted_bank14.h',
     'ActorScriptedIndex(unsigned ordinal)', 'ordinal==c1asb14Additional[2+i].ordinal', 'c1asb14Names[i]')
bank = load(BANK, '#define C1ASB14_COUNT 60', 'c1asb14Additional[]', 'c1asb14Names[]',
            'c1asb14Additional[2+index].parent==c1asb14Additional[2].parent',
            'return ordinal==900 || ordinal==887 || ordinal==888 || ordinal==889;',
            'loop=C1ASB14_TowerLoop(ordinal)', 'r->frames==frames[i]', 'r->serializedFrames==frames[i]+loop',
            'r->fps==30', 'r->noteCount==0')
# The tower variant enables every optional preceding bank row.
definitions = re.findall(r'\{(\d+),(\d+),(-?\d+),(-?\d+)\}', bank.split('c1asb14Additional[]={')[1].split('};')[0])[2:]
names = re.findall(r'"([^"]+)"', bank.split('c1asb14Names[]={')[1].split('};')[0])
frames = list(map(int, bank.split('unsigned frames[]={')[1].split('}')[0].split(',')))
check(len(names) == len(definitions) == 60, 'bank')
records = load(OLD)
catalog = {}
for i, (n, parent, leaf, _) in enumerate(definitions):
    ordinal = int(n)
    if ordinal not in (887, 888, 896, 897, 900):
        continue
    loop = int(ordinal in (887, 888, 900))
    check(parent == definitions[0][1] == '57' and int(leaf) == i+47, 'body')
    text = f'ordinal={n} name={names[i]} frames={frames[i]} intervals={frames[i]+loop-1} fps=30 notes=0'
    check(text in records, 'archived resource '+n)
    catalog[ordinal] = (i, names[i], frames[i])
check(sorted(catalog) == [887, 888, 896, 897, 900], 'coverage')
print(catalog)
load(VM+'stack_host.inc', 'ENTITY_METHOD_SCRIPTED_PREFIX: return r243_scripted_prefix_invoke(r,self,args,argc,line)')
load(VM+'vm_results.inc', 'r243_scripted_prefix_invoke(r,&p->receiver,p->args,i->argc,i->line)')
load(VM+'vm_r232_actor_animations.inc', 'animation_binding_limited(', 'animation_namespace_value_valid(r,v)',
     'v->kind!=V_NAMESPACED_ANIMATION', 'entries[v->object-1]', 'out->ordinal=entry->declaration.ordinal')
load(VM+'vm_r243_scripted_prefix.inc', 'memcpy(owned,args,', 'animation_binding_limited(r,owned+3,line,&q.animation',
     'l.request=q;', 'accepted=l.host.invoke(l.host.user,&q', 'execute_entity_values_map_r243(', 'original scripted init returned')
load(VM+'session_r243_scripted_prefix.inc', 'q=*input;', 'r243_command_host_time(s,l.base.now,&q.now_ms)',
     'l.copy=q;', 'l.host.invoke(l.host.user,&q')
load(HOST+'scripted_prefix.inc', 'ActorGenericBinding(&q->animation,q->runtime_identity)',
     'ActorScriptedRoot(q->animation.ordinal)', 'ActorScriptedBody(q->animation.ordinal)',
     'c->request=*input;', 'MoodyPreviousRecord(', 'memcmp(input,&c->request',
     'ActorGenericNamedCancelSubtree(&c->edit,n)', 'G_Cod1ActorScriptedQueuePush(&lease',
     '[Training gesture replacement]', 'c->previousClip,c->request.animation.ordinal', 'FRESH_PREFIX_QUEUE_COMMITTED')
load(HOST+'scripted_queue.inc', 'kernel=ActorStateQueueKernel(a)', 'Cod1ActorScriptedQueuePush(&kernel)')
load(GAME+'g_cod1_actor_scripted_queue_core.h', 'staged.stack[i]>=7&&staged.stack[i]<=11',
     'Cod1ActorCriticalAppend(&staged,3,0)', 'Cod1ActorCriticalAppend(&staged,2,9)')
core = load(GAME+'g_cod1_actor_critical_core.h', 'if (!s->native_cell02a4)', 'result=table[a][b]',
            's->commands[n-2].state=s->commands[n-1].state;')
table = list(map(int, re.findall(r'-?\d+', core.split('table[4][4] = {')[1].split('};')[0])))
check(len(table) == 16 and table[3*4+2] == 1, 'replace command')
load(HOST+'scripted_controller.inc', 'InstructorReplaceRow(', 'commands[0].operation==1',
     'commands[0].state==9', 'else if(InstructorReplaceRow(o,a))', 'free(o->recordPointerBefore)')
load(VM+'vm_r243_scripted_start.inc', 'argc!=6', 'actor_animation_binding(r,owned+3,line,&q.animation)',
     'actor_animation_binding(r,owned+5,line,&q.root)', 'accepted=l.host.invoke')
load(HOST+'scripted_record.inc', 'clip=o->q.animation.ordinal,root=o->q.root.ordinal',
     'C1AGT14_Clear(', 'request.animation[0]=o->q.animation;', 'ActorScriptedMutate(r,&request)',
     'ActorNormalConstruct(o)', 'committed normal body', 'MoodyPreviousRecord(', 'a->critical.command_count',
     'C1ASB14_Body(ActorScriptedIndex(c->request.animation.ordinal))', '*clip=n->value.clip;')
load(GAME+'g_cod1_rng_owner.inc', 'G_Cod1RngDraw15(', 'next=G_Cod1RngStep(cod1RngOwner.state)', 'cod1RngOwner.state=next;')
load(VM+'vm_randomint.inc', 'product=reply.draw15*(uint32_t)bound;', 'product>>15')
raw = (Path(__file__).parent.parent/'x86/clear.patch').read_bytes().replace(b'\r\n', b'\n')
check(hashlib.sha256(raw).hexdigest() == 'ca38d8d21e32fd768c9578411be099e8a0ffa11515c0bcc3f2f82a3bddf40318', 'X86')
patch = raw.decode()
cut = patch.split('diff --git ')[1].splitlines()
removed, = [line[1:] for line in cut if line.startswith('- ')]
check('+'+removed in cut and '+ ActorGenericNamedCancelCell(r,i);' in cut, 'shared cancel body')
check('+ if(!ActorNormalClearChildren(r,root))' in patch and patch.count('diff --git ') == 2, 'clear')
print('PASS: request binding, prior record, queue and bank. A/B choice site not observed.')
