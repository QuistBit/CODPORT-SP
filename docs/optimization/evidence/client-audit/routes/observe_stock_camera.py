"""Passively read the original world refdef and snapshot clocks through a verified process handle."""
import argparse
import csv
import ctypes
import gzip
import json
import math
from pathlib import Path
import struct
import sys
import time

ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT/'tools/tests'))
from observe_retail_training_pose import Retail,Training,Unavailable


def capture(pid,directory):
    process=Retail(pid)
    deadline=time.monotonic()+240
    cg_time=lambda b:struct.unpack_from('<i',b,72)[0]
    stats={'invalid':0,'changed':0,'recorded':0}
    native=ctypes.windll.winmm
    native.timeBeginPeriod(1)
    try:
        while process.alive() and time.monotonic()<deadline:
            try:
                modules=process.modules()
                break
            except Unavailable:
                time.sleep(.04)
        else:raise RuntimeError('Original modules did not load')
        c=Training(process.read,modules); cg=modules['cgamex86.dll'];old=None
        with gzip.open(directory/'stock-camera.csv.gz','wt',newline='',compresslevel=1,encoding='ascii') as f:
            writer=csv.writer(f)
            writer.writerow(('qpc_in_ns','qpc_out_ns','game_ms','cg_ms','refdef_ms','snap0','snap1','alpha','command_ms',
                             'x','y','z','forward_x','forward_y','forward_z','right_x','right_y','right_z',
                             'up_x','up_y','up_z','ps_x','ps_y','ps_z','ps_pitch','ps_yaw','ps_roll','width','height','fov_x','fov_y'))
            while process.alive() and time.monotonic()<deadline:
                try:
                    t0=time.perf_counter_ns()
                    before=c.clock()
                    buf=process.read(cg+0x125724,80)
                    width,height=struct.unpack_from('<2i',buf,8)
                    stamp=cg_time(buf);fov=struct.unpack_from('<2f',buf,16)
                    if not 0<width<=8192 or not 0<height<=8192 or stamp<=0:
                        raise Unavailable('viewport_pending')
                    if before[1]!=stamp or not 1<=fov[0]<179 or not 1<=fov[1]<179:
                        raise Unavailable('refdef_pending')
                    state=process.read(before[3]+8,0xbc)
                    if c.clock()!=before or process.read(cg+0x125724,80)!=buf:
                        stats['changed']+=1
                        continue
                    t1=time.perf_counter_ns()
                    key=(before[0],stamp,before[5],before[6])
                    if key==old:continue
                    old=key
                    vectors=struct.unpack_from('<12f',buf,24)
                    if not all(math.isfinite(v) for v in vectors):raise Unavailable('nonfinite')
                    writer.writerow((t0,t1,before[0],before[1],stamp,before[5],before[6],before[2],
                                     struct.unpack_from('<i',state)[0],*vectors,*struct.unpack_from('<3f',state,0x14),
                                     *struct.unpack_from('<3f',state,0xb0),width,height,*fov))
                    stats['recorded']+=1
                    if stats['recorded']%200==1:f.flush()
                except Unavailable:
                    stats['invalid']+=1
                finally:
                    time.sleep(.002)
    finally:
        native.timeEndPeriod(1)
        process.close(process.handle)
        (directory/'stock-observer.json').write_text(json.dumps(stats,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('pid',type=int);p.add_argument('directory',type=Path)
    a=p.parse_args();capture(a.pid,a.directory)
