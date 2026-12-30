"""Finite eight-word observer ABI test; does not supply GAME bootstrap evidence."""
import argparse
import json
import os
from pathlib import Path
import shutil

import run_actor_engine_observer_test as suite
from run_native_game_runtime import measure,windows_api,require_x86

ROOT=suite.ROOT
SOURCE=ROOT/'tools/tests/actor_engine_observer_forwarding_test.c'


def sha(path):return suite.sha(path)
def require(ok,message):return suite.require(ok,message)
def save(path,value):return suite.save(path,value)


def expected_checksum():
    total=0
    for n in range(65):
        words=[9 if n==64 else(n-2)&0xffffffff]+[((n*0x01020304)^0x80000000^(0x11111111*k))&0xffffffff for k in range(1,8)];h=0x9e3779b9
        for w in words:h=((h^w)*16777619)&0xffffffff
        total=((total*1099511628211)^h^n)&((1<<64)-1)
    return total


def commands(d,parent):
    proxy,link=suite.commands(d,parent,test=True);main=[f for f in proxy if f!='/DvmMain=ObserverForwardSpy'];main[main.index(str(suite.SOURCE))]=str(SOURCE);main[main.index('/Fo:'+str(d/'observer-forward.obj'))]='/Fo:'+str(d/'observer-forward-main.obj');main[main.index('/sourceDependencies')+1]=str(d/'dependencies-main')
    return proxy,main,link


def unique_object(pairs):
    row={}
    for key,value in pairs:
        require(key not in row,'Duplicate JSON key: '+key)
        row[key]=value
    return row


def parse_object(text):
    row=json.loads(text,object_pairs_hook=unique_object)
    require(type(row)is dict,'JSON receipt must be an object')
    return row


def validate_output(text,manifest):
    lines=text.splitlines()
    require([line.split(' ',1)[0]for line in lines]==['NGR_OBSERVER_REFUSED']*5+['NGR_OBSERVER_STATE','NGR_OBSERVER_FORWARDING'],'Exact finite receipt marker order')
    states=[parse_object(l[len('NGR_OBSERVER_STATE '):])for l in text.splitlines()if l.startswith('NGR_OBSERVER_STATE ')];refused=[parse_object(l[len('NGR_OBSERVER_REFUSED '):])for l in text.splitlines()if l.startswith('NGR_OBSERVER_REFUSED ')];rows=[parse_object(l[len('NGR_OBSERVER_FORWARDING '):])for l in text.splitlines()if l.startswith('NGR_OBSERVER_FORWARDING ')]
    require(len(states)==1 and len(refused)==5 and len(rows)==1 and len(text.splitlines())==7,'Finite forwarding output matrix')
    state=suite.validate_state(states[0],manifest);require(state['label']=='unit_state'and state['mapname']=='unit_map'and state['map_epoch']==0 and not state['map_available']and not state['collection_ready']and state['entity_count']==state['captured_entities']==state['validated_entities']==0 and not state['collect_status']and not state['pool_read_status'],'Cold public observation, not fake warm state')
    for row,reason in zip(refused,['argc','argc','label','label','label']):suite.validate_refusal(row,manifest);require(row['reason']==reason,'Exact malformed private command refusal order')
    expected={'schema':1,'build_id':manifest['build_id'],'forward_calls':65,'argument_words':8,'checksum':expected_checksum(),'console_command':9,'refusals':5,'cold_observations':1,'argv_reads':12,'argc_reads':6,'cvar_reads':1,'print_calls':6,'unit_wire_only':True,'actual_game_init_called':False};require(rows[0]==expected and all(type(rows[0][k])is type(v)for k,v in expected.items()),'Exact independent ABI forwarding/checksum receipt')
    return {'state':state,'refusals':refused,'forwarding':rows[0]}


def build(d,observer_directory,report):
    verified=suite.verify_inputs(observer_directory);m=verified['manifest'];i=m['identity'];parent=suite.ancestry.parent_inputs(i['parent_directory'],i['asan']);proxy,main,link=commands(d,parent)
    (d/'dependencies-forward').mkdir();(d/'dependencies-main').mkdir();header=d/'actor_engine_observer_build.h';shutil.copy2(Path(observer_directory)/header.name,header)
    identity={'schema':1,'observer_directory':str(Path(observer_directory).resolve()),'observer_manifest_sha256':verified['manifest_sha256'],'build_id':m['build_id'],'configuration':i['configuration'],'source_pins':[{'path':str(p.relative_to(ROOT)),'sha256':sha(p)}for p in(SOURCE,Path(__file__),suite.SOURCE,Path(suite.__file__))],'proxy_command':proxy,'main_command':main,'link_command':link,'scope':'vmMain macro alias affects observer translation unit only; exact65 eight-int calls/returns with explicit spy, real GAME bootstrap not executed; public cold observation uses actual reused60 GAME IR'}
    save(d/'observer-forwarding-manifest.json',{'identity':identity});api=windows_api()
    for name,cmd in(('compile-forward-proxy',proxy),('compile-forward-main',main),('link-forwarding',link)):
        s=measure(cmd,d,name,api);s['phase']=name;report['steps'].append(s);require(s['exit_code']==0 and not Path(s['stderr']).read_bytes(),'Forwarding compile/link failed: '+name)
    exe=d/'observer-forwarding.exe';require_x86(exe);record={'identity':identity,'proxy_capture':suite.capture(d,d/'dependencies-forward',suite.SOURCE),'main_capture':suite.capture(d,d/'dependencies-main',SOURCE),'objects':[{'path':str(d/n),'sha256':sha(d/n)}for n in('observer-forward.obj','observer-forward-main.obj')],'binary':{'path':str(exe),'sha256':sha(exe)},'link_map':{'path':str(d/'observer-forwarding.map'),'sha256':sha(d/'observer-forwarding.map')}};save(d/'observer-forwarding-manifest.json',record);return record,m


def verify_inputs(directory):
    d=Path(directory).resolve();p=d/'observer-forwarding-manifest.json';r=json.loads(p.read_text());i=r['identity'];observer=suite.verify_inputs(i['observer_directory']);require(observer['manifest_sha256']==i['observer_manifest_sha256']and observer['manifest']['build_id']==i['build_id'],'Forwarding intended DLL/source bridge')
    for s in i['source_pins']:require(sha(ROOT/s['path'])==s['sha256'],'Forwarding source changed')
    parent=suite.ancestry.parent_inputs(observer['manifest']['identity']['parent_directory'],observer['manifest']['identity']['asan']);proxy,main,link=commands(d,parent);require(i['proxy_command']==proxy and i['main_command']==main and i['link_command']==link,'Forwarding complete actual proxy/main/link recipe')
    require(suite.capture(d,d/'dependencies-forward',suite.SOURCE)==r['proxy_capture']and suite.capture(d,d/'dependencies-main',SOURCE)==r['main_capture'],'Forwarding actual compiler Includes')
    for s in r['objects']+[r['binary'],r['link_map']]:require(sha(s['path'])==s['sha256'],'Forwarding linked artifact changed')
    require((d/'actor_engine_observer_build.h').read_bytes()==(Path(i['observer_directory'])/'actor_engine_observer_build.h').read_bytes(),'Forwarding copied DLL identity header')
    lines=Path(r['link_map']['path']).read_text().splitlines()
    for symbol,owner in(('ObserverVmMain','observer-forward.obj'),('ObserverForwardSpy','observer-forward-main.obj'),('vmMain','g_main.obj')):
        import re
        matches=[l for l in lines if re.match(r'^\s*[0-9a-fA-F]+:[0-9a-fA-F]+\s+_'+symbol+r'\s',l)];require(len(matches)==1 and owner in matches[0],'Explicit unit proxy/spy/original symbol owner')
    return {'manifest':r,'manifest_sha256':sha(p)}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--observer-build',required=True,type=Path);p.add_argument('--build-dir',required=True,type=Path);a=p.parse_args()
    if os.name!='nt'or os.environ.get('VSCMD_ARG_TGT_ARCH','').lower()!='x86'or not shutil.which('cl')or not shutil.which('link'):p.error('Use MSVC x86 environment')
    d=a.build_dir.resolve()
    if d==ROOT or d in ROOT.parents or d.is_relative_to(ROOT/'src')or d.is_relative_to(ROOT/'.git')or d==a.observer_build.resolve()or d.is_relative_to(a.observer_build.resolve()):p.error('Protected output')
    if d.exists()and(not d.is_dir()or any(d.iterdir())):p.error('New/empty forwarding output required')
    d.mkdir(parents=True,exist_ok=True);report={'status':'running','steps':[]}
    try:
        built,observer=build(d,a.observer_build,report);report['inputs']=verify_inputs(d);s=measure([str(d/'observer-forwarding.exe')],d,'functional',windows_api());s['phase']='functional';report['steps'].append(s);require(s['exit_code']==0 and not Path(s['stderr']).read_bytes(),'Forwarding ABI child failed');report['validation']=validate_output(Path(s['stdout']).read_text(),observer);require(verify_inputs(d)==report['inputs'],'Forwarding inputs changed');report['status']='passed'
    except BaseException as e:report.update(status='failed',error=type(e).__name__+': '+str(e));raise
    finally:save(d/'report.json',report)
    print('PASS '+str(d/'report.json'))


if __name__=='__main__':main()
