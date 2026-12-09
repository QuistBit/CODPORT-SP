"""Bounded source-owner inventory; no GAME execution or behavior acceptance.

python docs/optimization/native-game-runtime/evidence/iteration-0256/audit_entity_free_owners.py --root . --out <new-directory>
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess

SRC = '3ea2cbe8305ece13f1f2662cb49d0b81723f1c43'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def mask(text):
    # Preserve offsets/newlines while excluding comment/string false positives.
    pattern = r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''
    return re.sub(pattern, lambda m: ''.join('\n' if c == '\n' else ' ' for c in m[0]), text)


def inventory(root):
    rows = []
    for p in sorted((root / 'src/game').rglob('*')):
        if p.suffix not in ('.c', '.h', '.inc'):
            continue
        text = p.read_text(encoding='utf-8-sig', errors='strict')
        code = mask(text)
        for m in re.finditer(r'\bG_FreeEntity\b', code):
            tail = code[m.end():]
            kind = 'indirect_reference'
            if re.match(r'\s*\(', tail):
                # The only declarations/definition have a gentity_t parameter.
                kind = 'direct_call'
                decl = re.match(r'\s*\(\s*gentity_t\s*\*\s*\w+\s*\)\s*([;{])', tail)
                if decl:
                    kind = 'definition' if decl[1] == '{' else 'declaration'
            line = code.count('\n', 0, m.start()) + 1
            rows.append(dict(path=p.relative_to(root).as_posix(), line=line,
                             kind=kind, source_line=text.splitlines()[line - 1].strip()))
    return rows


def audit(root):
    def g(*args):
        return subprocess.check_output(['git', *args], cwd=root, text=True).strip()
    assert g('rev-parse', 'HEAD:src') == SRC
    assert not g('diff', '--name-only', 'HEAD', '--', 'src', 'tools')
    assert not g('ls-files', '--others', '--exclude-standard', '--', 'src', 'tools')
    inputs = {}
    proofs = []

    def source(path):
        p = root / path
        inputs[path] = dict(path=path, sha256=sha(p), git_blob=g('rev-parse', 'HEAD:' + path))
        return p.read_text(encoding='utf-8-sig')

    def proof(name, path, anchors, absent=()):
        text = source(path)
        offsets = []
        for anchor in anchors:
            assert text.count(anchor) == 1, (name, anchor, text.count(anchor))
            offsets.append(text.index(anchor))
        assert offsets == sorted(offsets), name
        for needle in absent:
            assert needle not in text, (name, needle)
        proofs.append(dict(id=name, path=path, anchors=[dict(text=a, line=text.count('\n', 0, n)+1)
                                                       for a, n in zip(anchors, offsets)], absent=list(absent)))

    proof('sole-field-retirement-caller', 'src/game/cod1_gsc/gsc_vm_delete_transactions.inc', [
        'accepted=r->delete_transactions.invoke(',
        'if(!lease.notified)', 'alive=delete_transaction_owner_live(&lease);',
        'ok=delete_transaction_release_main(r,&lease.owner,line);',
        'if(ok)state_fields_retire_entity(r,&lease.owner);',
        'lease.active=0;r->delete_transaction_scope=NULL;r->entity_method_busy=0;'])
    proof('R198-dispatch-and-legacy-free-return', 'src/game/cod1_gsc/gsc_vm_entity_operations.inc', [
        'if(r->program->delete_transactions_selected)',
        'r->entity_delete.invoke(', 'entity_validate(r,&owner);'],
        ['state_fields_retire_entity(', 'delete_transaction_release_main(', 'entity_notify_internal('])
    proof('legacy-Session-borrow-only', 'src/game/cod1_gsc/gsc_session.c', [
        'static int session_entity_delete(',
        'ok=s->entity_delete.invoke(s->entity_delete.user,&copy,now,error,cap,session_player_current,&lease);'])
    proof('generic-free-before-clear', 'src/game/g_utils.c', [
        'void G_FreeEntity( gentity_t *ed ) {',
        'int cod1HadRef = G_Cod1EntityCapture( ed, &cod1FreeRef );',
        'trap_UnlinkEntity( ed );',
        'if ( cod1HadRef && !G_Cod1EntityFree( &cod1FreeRef ) ) return;',
        'if(cod1HadRef && (!G_Cod1LoopSoundBeforeFree(',
        'memset( ed, 0, sizeof( *ed ) );', 'ed->inuse = qfalse;'],
        ['gsc_session_', 'state_fields_retire_entity('])
    proof('R198-actual-free', 'src/game/gsc_host/g_cod1_entity_delete.inc', [
        'static int EntityDeleteInvoke(', 'G_FreeEntity(&g_entities[ref.slot]);'],
        ['notify_death', 'gsc_session_', 'state_fields_retire_entity('])
    proof('R204-GAME-death-actual-free-commit', 'src/game/gsc_host/g_cod1_entity_delete_transaction.inc', [
        'if(api.notify_death(api.context,error,size)!=1',
        'G_FreeEntity(&g_entities[request.entity.slot]);',
        'if(isActor&&(!DeleteTransactionOwnerCurrent(request.entity.epoch,&owner)||!owner.commit(&receipt)))',
        'attempt->retired=1;'])
    proof('R204-loop-dispatch', 'src/game/gsc_host/g_cod1_loop_fx_host.inc', [
        'static int GscTestLoopFxDelete(',
        'if(!r)return GscVehicleDelete(NULL,input,api,error,cap);',
        'if(api->notify_death(api->context,error,cap)!=1',
        'ok=GscTestLoopRemove(r)&&!gscTestLoopCancelled&&level.time==time&&GscTestLoopScene(&scene)&&'])
    proof('vehicle-helper-versus-primary', 'src/game/gsc_host/g_cod1_vehicle_delete.inc', [
        'for(i=1;i<3;i++)if(l->refs[i].epoch){\n  G_FreeEntity(g_entities+l->refs[i].slot);',
        'static int GscVehicleDelete(void*u,',
        'if(!r)return G_Cod1EntityDeleteTransactionHost()->invoke(',
        'if(services.notify_death(services.context,error,cap)!=1',
        'G_FreeEntity(g_entities+q.entity.slot);'], ['state_fields_retire_entity('])
    proof('vehicle-helper-has-public-classname', 'src/game/gsc_host/g_cod1_vehicle_host.inc', [
        'r->children[i]=childRef;', 'child->classname=G_NewString("sound_blend");'])
    proof('ready-entity-validation-is-allocation-not-class-filter', 'src/game/gsc_host/g_cod1_entity_host.c', [
        'static int EntityValidate( void *user, const GscEntityRef *ref )',
        'return cod1EntityReady && G_Cod1EntitySameAllocation( ref );'])
    proof('existing-collection-captures-matching-helper-identities', 'src/game/gsc_host/g_cod1_entity_host.c', [
        'static int EntityLookupArray(',
        'snapshot[matches].epoch = epoch;', 'snapshot[matches].slot = (uint32_t)i;',
        'snapshot[matches].generation = cod1EntityGeneration[i];',
        'if ( matches ) memcpy( out, snapshot, matches * sizeof( *out ) );'])
    proof('Actor-component-release-is-not-entity-free', 'src/game/gsc_host/g_cod1_actor_registry.inc', [
        'int G_Cod1ActorRelease(', 'ActorRetireEntity( &lease.entity );'],
        ['G_FreeEntity(', 'state_fields_retire_entity(', 'gsc_session_'])
    proof('Actor-prefix-release-then-entity-free', 'src/game/gsc_host/g_cod1_actor_bootstrap_host.inc', [
        'released=G_Cod1ActorRelease(&row->lease,error,size);',
        'G_FreeEntity(&g_entities[row->entity.slot]);'])
    proof('sidecar-free-keeps-VM-independent', 'src/game/gsc_host/g_cod1_entity_host.c', [
        'int G_Cod1EntityFree( const GscEntityRef *input )',
        'ActorRetireEntity( &entity );', 'AmmoCandidateRetire( &entity );'],
        ['state_fields_retire_entity(', 'gsc_session_'])
    proof('birth-retires-previous-component-before-generation-increment', 'src/game/gsc_host/g_cod1_entity_host.c', [
        'void G_Cod1EntityBorn( gentity_t *ent )',
        'previous.generation = cod1EntityGeneration[slot];',
        'ActorRetireEntity( &previous );', '++cod1EntityGeneration[slot];'])
    proof('GAME-drop-can-free-before-Session-destruction', 'src/game/gsc_host/g_cod1_gsc_test.c', [
        'static void GscTestDrop( void )',
        'if(!G_Cod1ActorBootstrapRetire(gscTestActorPrefixEpoch,error,sizeof(error)))',
        'if (!gsc_session_destroy(gscTestSession, error, sizeof(error)))'])
    proof('actual-world-launch-retirement', 'src/game/gsc_host/g_cod1_script_launch.inc', [
        'static int ScriptLaunchRemove(', 'G_FreeEntity(g_entities+owner.slot);'],
        ['gsc_session_', 'state_fields_retire_entity('])
    proof('native-frame-idle-Session-open-VM-frame', 'src/game/gsc_host/g_cod1_native_thread_frame.inc', [
        'static int GscVehicleSessionCurrent(',
        '!s.busy&&!s.error[0]', 'v.frame_open&&v.frame_generation==c->generation',
        'static int GscVehicleSessionAdvance(',
        'gsc_session_r237_frame_begin(c.session,c.id,now,&c.generation,error,cap)'])
    proof('busy-public-Session-reentry-is-terminal', 'src/game/cod1_gsc/gsc_session.c', [
        'static int session_enter(', 'if (s->busy) {',
        's->abort_requested = 1;', 'session_terminal(s, "reentrant adapter operation");'])
    proof('mode-gates', 'src/game/gsc_host/g_cod1_gsc_test.c', [
        '!gsc_session_select_r198_entity_operations(gscTestSession,G_Cod1EntityDeleteHost(),error,sizeof(error))',
        'if(gscTestEntityMode==43 && gscTestSession &&\n           G_Cod1GscFeature47(C1CP47_F_DELETE)==1)',
        'gsc_session_select_r204_delete_transactions(gscTestSession,\n                GscTestLoopFxDeleteHost()'])
    rows = inventory(root)
    for path in sorted({r['path'] for r in rows}):
        source(path)
    calls = []
    for p in (root / 'src/game').rglob('*'):
        if p.suffix in ('.c','.h','.inc'):
            text = mask(p.read_text(encoding='utf-8-sig'))
            for m in re.finditer(r'\bstate_fields_retire_entity\s*\(', text):
                calls.append(dict(path=p.relative_to(root).as_posix(), line=text.count('\n',0,m.start())+1))
    assert len(calls)==2 and {r['path'] for r in calls}=={
        'src/game/cod1_gsc/gsc_vm_state.inc', 'src/game/cod1_gsc/gsc_vm_delete_transactions.inc'}
    source('src/game/cod1_gsc/gsc_vm_state.inc')
    return dict(schema=1, source_src_tree=SRC, status='SOURCE_OWNER_MAP_PASS',
                scope='Syntactic source inventory and reviewed owner/order anchors, not dynamic reachability or gameplay acceptance',
                active_production_changed=False, executable_tests_run=0, game_runs=0, performance_claim=False,
                counts=dict(Counter(r['kind'] for r in rows)), source_files_with_G_FreeEntity=len({r['path'] for r in rows}),
                inventory=rows, field_retirement_mentions=calls, proofs=proofs, inputs=sorted(inputs.values(),key=lambda x:x['path']))


if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    value=audit(a.root.resolve());(a.out/'SOURCE_OWNER_AUDIT.json').write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:value[k] for k in ('status','counts','source_files_with_G_FreeEntity','active_production_changed','executable_tests_run')}))
