"""Use the ordinary private Training controller, query only. No runtime mutations besides declared settings and inputs."""
from pathlib import Path
import json
import runpy
import sys
import threading
import time
import re
base=Path(__file__).resolve().parent
repo=Path(__import__('os').environ['CODPORT_SOURCE'])
sys.path.insert(0,str(base.parent))
import training_r57_play as play
sys.path.insert(0,str(repo/'docs/optimization/evidence/native-client-runtime/training'))
from thread_samples import capture
stage,tag,sm,mp,cap,sw,mode=sys.argv[1:8]
sm,mp,cap,sw=map(int,(sm,mp,cap,sw))
out=base/tag; spawn=play.PrivateProcess; until0=play.Client.until; collector=None; stop=threading.Event()
def mark(s):
    with (out/'runtime-markers.jsonl').open('a') as f:f.write(json.dumps([time.perf_counter_ns(),s])+'\n')

def start(args,cwd,env,name):
    global collector
    options={'r_smp':mp,'com_maxfps':cap,'r_swapInterval':sw}
    for k,v in options.items():args[args.index(k)+1]=str(v)
    if mode=='load':
        i=args.index('dmflags');assert args[i+1]=='0'
        args[i:i+2]=['com_cod1LoadProfile','1']
    cfg=out/'profile/main/wolfconfig.cfg'
    with cfg.open('a') as f:
        for k,v in options.items():f.write(f'\nset {k} {v}\n{k}\n')
        if mode=='load':f.write('\nset dmflags 0\nset com_cod1LoadProfile 1\ncom_cod1LoadProfile\n')
    (out/'runtime-args.json').write_text(json.dumps(args,indent=2))
    proc=spawn(args,cwd,env,name)
    collector=threading.Thread(target=capture,args=(proc.pi.pid,proc.pi.tid,out,stop),daemon=True);collector.start()
    mark('process_started')
    return proc
def until(g,label,predicate,timeout=65):
    result=until0(g,label,predicate,timeout)
    if label=='original diary':
        until0(g,'visible first diary page',lambda log:'Cvar_Set2: ui_notebookCurrentPage 0' in log[log.rfind('Cvar_Set2: cl_paused 1'):],35)
    if label!='read actual walking position':mark(label)
    if label=='five signs' and mode=='matrix':
        runpy.run_path(str(base/'native-client-matrix.py'))['run'](g,out,mark)
        raise MatrixDone()
    if label=='Foley briefing' and mode=='load':
        raise LoadDone()
    return result
class MatrixDone(Exception):pass
class LoadDone(Exception):pass
play.PrivateProcess=start;play.Client.until=until
sys.argv=['stage6-run.py',stage,tag,'quiet',str(sm),'full' if mode=='full' else 'short','0','0']
try:runpy.run_path(str(base/'stage6-run.py'),run_name='__main__')
except MatrixDone:
    assert mode=='matrix';(out/'result.json').write_text(json.dumps({'ok':True,'target':'camera runtime matrix','steps':['original diary','Foley briefing','five signs','completed eight exposure groups']}))
except LoadDone:
    assert mode=='load';(out/'result.json').write_text(json.dumps({'ok':True,'target':'in-world first briefing; loading profiler enabled'}))
finally:
    stop.set()
    if collector:collector.join(8)
    if out.is_dir():(out/'runtime-settings.json').write_text(json.dumps(dict(stage=stage,cap=cap,smoothing=sm,smp=mp,swap=sw,mode=mode)))

