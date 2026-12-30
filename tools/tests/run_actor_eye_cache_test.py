"""Actual GAME native head/eye-cache regression, ABI and original-resource suites."""
import argparse,json,os,re,shutil
from pathlib import Path
import run_actor_eye_query_test as abi
import run_actor_eye_face_test as face
from run_native_game_runtime import measure,windows_api
from native_game_eye_face_assets import prepare_assets
from run_actor_look_phase_test import pin
from actor_pose_read_fixture import adapt as adapt_pose
ROOT,HOST=abi.ROOT,abi.HOST

def build(d,resources,asan):
    adaptation=None
    if resources:
        # E30's old E25 classifier pin predates the accepted E94 parameter
        # phase fix. Use the actual current classifier, with its source/body
        # provenance, rather than overlaying E25 onto the current GAME.
        actual=abi.function((HOST/'g_cod1_actor_look_host.inc').read_text(),'static int ActorLookStateOnlyProposal(')
        old=face.parent.proof.HELPER
        face.parent.proof.HELPER=actual
        try: command=face.build_command(d,asan=asan)
        finally: face.parent.proof.HELPER=old
        adaptation={'legacy_classifier_pin':old,'actual_classifier':actual,'production_overlay':False}
        fixture=ROOT/'tools/tests/actor_eye_face_test.c';name='eye_head_face_fixture.inc'
        source=ROOT/'tools/tests/actor_eye_head_resource_test.c';exe=d/'actor-eye-face.exe'
        old_main='int main(int argc,char**argv){';new_main='int EyeHeadUnusedMain(int argc,char**argv){'
    else:
        command=abi.build_command(d);fixture=ROOT/'tools/tests/actor_eye_query_test.c';name='eye_cache_fixture.inc'
        source=ROOT/'tools/tests/actor_eye_cache_test.c';exe=d/'actor-eye-query.exe'
        old_main='int main(int argc, char **argv) {';new_main='int EyeCacheInheritedMain(int argc, char **argv) {'
        if asan:
            command=['/Od'if s=='/O2'else s for s in command];command[1:1]=['/fsanitize=address','/Zi']
    original=fixture.read_text();assert original.count(old_main)==1
    adapted,read_adapter=adapt_pose(d,original,resources)
    if resources:
        # Keep the frozen SET parent intact. Complete only the head fixture.
        generic=(HOST/'g_cod1_actor_generic_host.inc').read_text()
        look=(HOST/'g_cod1_actor_look_host.inc').read_text()
        aim=HOST/'g_cod1_actor_aim_at_pos.inc'
        adaptation['aim']=pin(aim)
        assert 'ActorLookTagWorld(c,"TAG_EYE",eye,angles)' in abi.function(aim.read_text(),'static int ActorAimAtPos(')
        assert 'ActorLookTagWorld(&c,"TAG_EYE",m.eye,angles)' in abi.function(look,'int G_Cod1ActorLookFrame(')
        assert 'ActorLookTagMatrix(&c,"BIP01 HEAD",matrix)' in abi.function(look,'static int ActorEyeInvoke(')
        names=('ActorLookNodeCommandProposal','ActorLookCommandPreservesNamed')
        # Core precedes the fixture's refusing definition in the non-standalone include.
        closure, = (line for line in generic.splitlines() if line.startswith('static int ActorFaceFrameClosure('))
        assert closure=='static int ActorFaceFrameClosure(const C1GARecord*);'
        declarations,bodies=closure+'\n',''
        for n in names:
            sig='static int '+n+'('
            assert generic.count(sig)==look.count(sig)==1
            declarations+=sig+generic.split(sig,1)[1].split(';',1)[0]+';\n'
            bodies+=abi.function(look,sig)
        parent=(d/'eye_face_setanim.inc').read_text()
        marker='#define ActorGenericTransactionCore SAOriginalCore'
        assert parent.count(marker)==1 and not any(n in parent for n in names)
        child=parent.replace(marker,declarations+marker)
        assert child.replace(declarations+marker,marker)==parent
        (d/'eye_head_setanim.inc').write_text(child)
        (d/'eye_head_guards.inc').write_text(bodies)
        adaptation['generic']=pin(HOST/'g_cod1_actor_generic_host.inc')
        for a,b in (('#include "eye_face_setanim.inc"','#include "eye_head_setanim.inc"'),
                    ('#include "look_functions.inc"','#include "look_functions.inc"\n#include "eye_head_guards.inc"')):
            assert adapted.count(a)==1
            adapted=adapted.replace(a,b)
            read_adapter['fixture_edits'].append([a,b])
    for before,after in reversed(read_adapter['fixture_edits']):adapted=adapted.replace(after,before,1)
    assert adapted==original
    text=original.replace(old_main,new_main);assert text.replace(new_main,old_main)==original
    # Fragment adaptation ran once above; apply the recorded primary edits.
    for before,after in read_adapter['fixture_edits']:text=text.replace(before,after,1)
    relocations=[]
    for relative in re.findall(r'^#include "([^"]+)"',text,re.M):
        p=fixture.parent/relative
        if p.is_file():
            before='#include "'+relative+'"';after='#include "'+str(p.resolve()).replace('\\','/')+'"'
            text=text.replace(before,after);relocations.append([before,after])
    (d/name).write_text(text,encoding='utf-8')
    command[command.index(str(fixture))]=str(source)
    command[command.index('/sourceDependencies')+1]=str(d/'final-dependencies.json')
    return command,exe,{'fixture':pin(fixture),'main_rename':[old_main,new_main],'rename_reverse_exact':True,'include_relocations':relocations,'classifier_adapter':adaptation,'read_adapter':read_adapter,'primary':pin(source),'production':pin(HOST/'g_cod1_actor_look_host.inc')}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--build-dir',type=Path,required=True);p.add_argument('--main',type=Path);p.add_argument('--resources',action='store_true');p.add_argument('--asan',action='store_true');a=p.parse_args();d=a.build_dir.resolve()
    if os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86' or not d.is_relative_to(ROOT/'build/native-game-runtime') or (d.exists()and any(d.iterdir())) or a.resources and not a.main:p.error('MSVC x86, fresh private output, --main for resources required')
    d.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[],'resource_inputs':[],'resources':a.resources,'asan':a.asan,'whole_GAME':False,'runner':pin(__file__)}
    try:
        command,exe,report['proof']=build(d,a.resources,a.asan);report['command']=command
        step=measure(command,d,'compile',windows_api());report['steps'].append(step);assert step['exit_code']==0
        if a.asan:shutil.copy2(Path(shutil.which('cl')).parent/'clang_rt.asan_dynamic-i386.dll',d/'clang_rt.asan_dynamic-i386.dll')
        if a.resources:
            with prepare_assets(a.main,d,report)as inputs:
                step=measure([str(exe)],d,'run',windows_api(),cwd=inputs);report['steps'].append(step)
        else:
            step=measure([str(exe)],d,'run',windows_api());report['steps'].append(step)
        assert step['exit_code']==0 and not Path(step['stderr']).read_bytes()
        output=Path(step['stdout']).read_text()
        if a.resources:
            assert output.splitlines().count('EYE_SOURCE_PAIR backends=2 ordinal=2041 direct_tag=77 head_cold=2 head_warm=2 tag_world=2')==1
            assert re.search(r'EYE_HEAD_RESOURCE_RESULT cases=17 original_models=4 original_clips=47 bones=104 tracked_live=0\s*$',output)
        else:assert 'functional_cases=834 'in output and re.search(r'EYE_CACHE_RESULT cases=41 inherited_cases=834 retained_allocations=0\s*$',output)
        report.update(status='passed',output=output,binary=pin(exe),dependencies=json.loads((d/'final-dependencies.json').read_text(encoding='utf-8-sig')),generated=[pin(q)for q in sorted(d.glob('*.inc'))])
        print(output.splitlines()[-1])
    finally:(d/'report.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main()
