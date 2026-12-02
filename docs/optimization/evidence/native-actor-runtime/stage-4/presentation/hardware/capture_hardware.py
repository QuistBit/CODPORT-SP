"""Use the standard Training observer with the 4c direct render path and private recorders."""
from pathlib import Path
import os
import sys

ROOT=Path(__file__).resolve().parents[7]
sys.path.insert(0,str(ROOT/'tools/tests/actor_owner_observer'))
import capture

if __name__=='__main__':
    if '--output' not in sys.argv:
        raise SystemExit('pass the normal capture options, including --output DIR')
    folder=Path(sys.argv[sys.argv.index('--output')+1]).resolve()
    for name,file in [('CODPORT_PRESENT_TRACE','present-scene.bin'),('CODPORT_SHARED_COST','shared-cost.bin'),
                      ('CODPORT_JOINT_TRACE','accepted-joints.bin')]:
        os.environ[name]=str(folder/file)
    sys.argv+=['--native-anim','1','--native-dobj','1','--shared-dobj','1','--shared-compare','0',
               '--shared-render','1','--actor-events','2']
    capture.main()
