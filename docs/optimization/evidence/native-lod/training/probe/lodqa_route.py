"""Isolated real keyboard Training; the optional private renderer filters only the submitted scene."""
from pathlib import Path
import time, threading, json, runpy, sys, os
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
import training_r57_play as play
stage,output,mode,lod,cap=sys.argv[1:6]
out=here/output
base_spawn=play.PrivateProcess; base_until=play.Client.until
def start(args,cwd,env,name):
    cfg=out/'profile/main/wolfconfig.cfg'
    with cfg.open('a') as f:
        for k,v in [('r_cod1ActorLod',lod),('r_cod1ActorLodReport',int(mode=='capture'))]:
            f.write(f'\nset {k} {v}\n{k}\n')
    env=dict(env,CODPORT_LOD_SCENE=str(here/'lodqa-material.bin'),CODPORT_LOD_WORLD=str(out/'world.csv'))
    return base_spawn(args,cwd,env,name)
def mark(key):
    with (out/'world-markers.jsonl').open('a') as f:f.write(json.dumps([time.perf_counter_ns(),key])+'\n')
def until(g,label,fn,timeout=65):
    result=base_until(g,label,fn,timeout)
    if label=='foley_obstacle03' and mode=='capture':
        g.commands(['r_privateLodCapture 1']);play.face(g,(4718,-5570,40))
    if label=='foley_obstacle04' and mode=='capture':
        play.face(g,(4718,-5570,40));base_until(g,'fixed seven with observed ascent',lambda log:'[LOD QA] captured real world' in log,45)
        g.commands(['r_privateLodCapture 0'])
    if label=='five signs' and mode=='fixed':
        assert (here/'lodqa-material.bin').is_file()
        for c in (60,90,120,0):
            for n in (0,1,2,4,7):
                g.commands(['r241_trace start'])
                for active in ((0,1) if (c+n)%2==0 else (1,0)):
                    g.commands([f'com_maxfps {c}',f'r_cod1ActorLod {active}',f'r_privateLodCount {n}'])
                    time.sleep(.32)
                    tag=f'{c}/{n}/{active}';mark('start '+tag);time.sleep(2.3);mark('end '+tag)
                g.commands(['r241_trace stop'])
        for distance in (400,900,1300):
            for active in (1,0):
                g.commands([f'r_privateLodDistance {distance}',f'r_cod1ActorLod {active}','r_privateLodCount 7','com_maxfps 60'])
                time.sleep(.4)
                tag=f'forced{distance}/7/{active}';mark('start '+tag);time.sleep(2.3);mark('end '+tag)
        g.commands(['r_privateLodDistance 0','r_privateLodCount -1','r_privateLodFlush 1'])
        base_until(g,'fixed renderer CSV closed',lambda log:'[LOD QA] wrote ' in log,10)
        raise Done()
    return result
class Done(Exception):pass
play.PrivateProcess=start;play.Client.until=until
sys.argv=['native-client-route.py',stage,output,'1','0',cap,'0','full' if mode=='full' else 'short']
try:runpy.run_path(str(here/'native-client-route.py'),run_name='__main__')
except Done:
    assert mode=='fixed';(out/'result.json').write_text(json.dumps({'ok':True,'target':'all fixed scene blocks stored'}))

