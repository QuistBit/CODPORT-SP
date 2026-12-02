"""Run the selected-track numerical and failure-contract regression without game assets."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--asan',action='store_true',help='enable AddressSanitizer')
    args=cli.parse_args()
    source=Path(__file__).with_name('xanim_sample_bones_test.c').resolve()
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        if shutil.which('cl'):
            exe=folder/'sample.exe'
            cmd=['cl','/nologo','/O2','/Ob1','/fp:precise','/std:c11','/MT','/D_CRT_SECURE_NO_WARNINGS']
            if args.asan:cmd+=['/fsanitize=address','/Z7']
            cmd+=[str(source),'/Fe'+str(exe),'/link','/STACK:4194304']
        else:
            exe=folder/'sample'
            cmd=['cc','-std=c11','-O2','-ffp-contract=off']
            if args.asan:cmd+=['-fsanitize=address','-g']
            cmd+=[str(source),'-lm','-o',str(exe)]
        subprocess.run(cmd,check=True,cwd=folder)
        subprocess.run([str(exe)],check=True,cwd=folder)


if __name__=='__main__':
    main()
