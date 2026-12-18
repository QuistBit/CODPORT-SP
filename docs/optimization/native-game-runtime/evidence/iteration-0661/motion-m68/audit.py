"""Read-only E0661 applicability audit. No patch, checkout or index write."""
from pathlib import Path
import json,re,subprocess,hashlib,sys

base='3783b4f67fa11f67f9269726a6442b6203378b70'
expected='7bd561bc3c96c6cbc925d295760e6b4c0d413166'
game='src/game/gsc_host/'
aim=game+'g_cod1_actor_aim_at_pos.inc'
changes={aim,'src/qcommon/cod1_actor_aim_weight14.h'}
inputs={}


def git(*args):
    return subprocess.check_output(['git',*args])


def sha(b):return hashlib.sha256(b).hexdigest()


def read(path):
    b=git('show',base+':'+path)
    inputs[path]=sha(b)
    return b


def evidence(i,n):
    return read(f'docs/optimization/native-game-runtime/evidence/iteration-{i:04d}/{n}')


def oid(kind,b):
    return hashlib.sha1(kind.encode()+b' '+str(len(b)).encode()+b'\0'+b).hexdigest()


def tree(commit,root,overlay):
    prefix=root+'/' if root else ''
    manifest=git('ls-tree','-z',commit+(':'+root if root else ''))
    data=b'';seen=set()
    for entry in manifest.split(b'\0')[:-1]:
        fields,name=entry.split(b'\t',1)
        mode,kind,key=fields.decode().split()
        path=prefix+name.decode('utf8')
        edits={p:v for p,v in overlay.items() if p==path or p.startswith(path+'/')}
        if edits:
            seen.update(edits)
            if kind=='tree':key=tree(commit,path,edits)
            else:
                assert kind=='blob' and set(edits)=={path}
                key=oid('blob',edits[path])
        data+=mode.lstrip('0').encode()+b' '+name+b'\0'+bytes.fromhex(key)
    assert seen==set(overlay)
    return oid('tree',data)


def patch(i,n):
    b=evidence(i,n)
    assert json.loads(evidence(i,'MANIFEST.json'))['files'][n]==dict(bytes=len(b),sha256=sha(b))
    edits=[]
    for section in b.decode().split('--- a/')[1:]:
        head,*blocks=section.split('\n@@ ')
        path,after=head.splitlines()
        assert '+++ b/'+path==after
        for h in blocks:
            marker,body=h.split('\n',1)
            old,new=map(int,re.match(r'-\d+,(\d+) \+\d+,(\d+) @@',marker).groups())
            a,c=[''.join(line[1:]+'\n' for line in body.splitlines() if line[0] in (' ',op)) for op in '-+']
            assert a.count('\n')==old and c.count('\n')==new
            edits.append((path,a.encode(),c.encode()))
    return edits


def edit(initial,edits):
    out=dict(initial)
    for path,before,after in edits:
        b=out[path] if path in out else read(path)
        if b.count(before)!=1:raise ValueError(path)
        out[path]=b.replace(before,after)
    return out


def restore(root):
    doc=json.loads((root/'CHANGE.json').read_bytes())
    assert doc['parent']==base and doc['before']==git('rev-parse',base+':src').decode().strip()
    assert set(doc['files'])==changes and doc['src_tree']==expected
    out={}
    for path in sorted(changes):
        f=doc['files'][path]
        src=read(path)
        b=(root/'ordinary-src'/path).read_bytes().replace(b'\r\n',b'\n')
        assert f['before']==dict(bytes=len(src),sha256=sha(src))
        assert f['after']==dict(bytes=len(b),sha256=sha(b)) and oid('blob',b)==f['git_blob']
        out[path]=b
    assert tree(base,'src',out)==expected
    return out



def components(out,natural):
    def body(name,signature):
        p=game+'g_cod1_'+name+'.inc'
        s=(out[p] if p in out else read(p)).decode()
        i=s.index(signature)
        return s[i:s.index('\n}',i)+3]
    course=out[game+'g_cod1_turret_host.inc'].decode()
    i=course.index('typedef struct {\n unsigned next,count,stage;')
    j=course.index('} CourseClockCursor;',i)+len('} CourseClockCursor;')
    pieces={'course_cursor_actual.inc':[course[i:j]],
            'course_entry_actual.inc':[body('native_thread_frame','static int FoleyPrivateBeforeVm(')],
            'course_steps_actual.inc':[body('turret_host',s) for s in (
                'static int TrainingCourseClockStepsCore(','static int TrainingCourseClockSteps(',
                'int TrainingCourseClocksBeforeVmSlice(')],
            'retirement_receipt_actual.inc':[
                body('actor_bootstrap_host','static int Cod1ActorDeleteAuthorized('),
                body('entity_delete_transaction','int G_Cod1EntityDeleteRetiredIdentity('),
                body('actor_delete_receipts','int G_Cod1ActorBootstrapReadCommittedDelete('),
                body('training_turret_host','static int GscTestReadPlacedRetirement('),
                body('training_turret_host','int FoleySameBucketRetirement(')]}
    hashes={}
    for name,rows in pieces.items():
        b=('\n'.join(rows)+'\n').encode()
        hashes[name]=dict(bytes=len(b),sha256=sha(b))
    for sample in natural['plain_and_asan']:
        assert hashes==sample['components'],hashes
    # Stage-order counterexample. Verify the actual predicates before using
    # the reduction. An ordinary failure is outside the proposed remedy.
    frame=out[game+'g_cod1_training_turret_host.inc'].decode().split('static void GscTestInstructorFrame(')[1].split('[C025] Instructor presentation')[0]
    resolve=body('training_turret_host','static int GscTestResolveInstructor(')
    owner=body('training_turret_host','static int GscTestTurretFrame(')
    entry=pieces['course_entry_actual.inc'][0]
    assert 'if (!GscTestResolveInstructor()) goto stopped;' in frame
    assert 'gscTestTurret.instructorStopped = 1;' in frame
    assert 'instructorDeleteTransaction ||' in frame
    assert 'G_Cod1EntitySameAllocation(ref)' in resolve
    assert 'GscTestInstructorFrame(now);' in owner
    assert 'instructorStopped)return !resume;' in entry
    assert 'resume||gscTestTurret.instructorDeleteTransaction||GscTestResolveInstructor()' in entry
    assert 'instructorDeleteTransaction' not in course
    host=read(game+'g_cod1_gsc_test.c')
    assert host.index(b'result=gscTestCompleted?1:GscTestNativeFrameAdvance')<host.index(b'result=GscTestTurretFrame(')
    test=evidence(594,'fixture.py')
    assert b'CHECK(!gscTestTurret.instructorDeleteTransaction);' in test
    assert b'GscTestInstructorFrame(' not in test
    def reduced(late,actors_phase):
        # selected, resolved, same Session, proved deletion with no reuse
        transaction=not late
        stopped=actors_phase and not transaction
        if stopped:return 'return !resume without course'
        if not transaction:transaction=True
        return 'continue runners with null instructor'
    assert reduced(False,True)==reduced(True,False)!=reduced(True,True)
    return hashes

def main(root):
    initial=restore(root)
    p=patch(331,'prone-command.patch')
    f=patch(334,'course-retirement.patch')
    assert len(p)==6 and len(f)==9
    pfiles={s[0] for s in p};ffiles={s[0] for s in f}
    assert (len(pfiles),len(ffiles))==(4,5) and not pfiles&ffiles
    assert changes&pfiles=={aim} and not changes&ffiles
    compat=json.loads(evidence(336,'PATCH_COMPATIBILITY.json'))
    prior={}
    for item,series in zip(compat['campaign_sequence'],(p,f)):
        prior=edit(prior,series)
        assert sorted(prior)==item['changed']
        assert tree(compat['head'],'',prior)==item['tree']
    assert set(json.loads(evidence(594,'source.json'))['changes'])==ffiles|pfiles
    course=edit(initial,f)
    out=edit(course,p)
    assert out==edit(edit(initial,p),f)
    assert out[aim].replace(b'ActorAimApply,m,0);',b'ActorAimApply,m);')==initial[aim]
    assert out[aim].count(b'ActorAimApply,m,0);')==1
    assert sum(b.count(b'ActorGenericTransactionCore(') for b in out.values())==5
    assert len(git('grep','-n','ActorGenericTransactionCore(',base,'--',game).splitlines())==5
    for series in (f,p):
        try:edit(out,series)
        except ValueError:pass
        else:raise AssertionError('duplicate')
    for k in ('g_cod1_actor_bootstrap_host.inc','g_cod1_entity_delete_transaction.inc',
              'g_cod1_entity_delete_runtime_actor.inc','g_cod1_gsc_test.c','g_cod1_training_carbine_host.inc'):
        read(game+k)
    natural=json.loads(evidence(334,'COURSE_RETIREMENT.json'))
    refusal=json.loads(evidence(333,'NATIVE_CARBINE_FRONTIER.json'))
    assert all(r['phase_failure']['stage']=='NATIVE_COURSE' and r['got1carbine'] and not r['got2carbine'] for r in refusal['game_variants'])
    assert not natural['native_frame_failed'] and len(natural['pickups'])==2
    assert natural['retired_actor']['transaction'] and natural['actual_voice_after_second']['woken']==1
    for i in [331,332,333,334,335,336,593,594,595,596,658]:evidence(i,'README.md')
    for i,n in [(334,'build_course_retirement.py'),(334,'course_retirement_test.c'),(594,'fixture.py'),(594,'prepare.py')]:evidence(i,n)
    return dict(verified_components=components(out,natural),base=base,ordinary_tree=expected,foley_only_tree=tree(base,'src',course),
                full_tree=tree(base,'src',out),hunks=[len(p),len(f)],inputs=inputs,
                patched_lf={k:sha(b) for k,b in out.items()},actor=natural['retired_actor'])


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    print(json.dumps(main(Path(sys.argv[1])),indent=2,sort_keys=True))
