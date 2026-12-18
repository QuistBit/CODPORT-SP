"""Проверка реестра и стандартный расчёт готовности из итерации 0632."""
from argparse import ArgumentParser
import importlib.util
from pathlib import Path
import subprocess
import sys


def main():
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--write', action='store_true')
    args = parser.parse_args()
    base = Path(__file__).resolve().parent
    spec = importlib.util.spec_from_file_location('deferred_research', base/'manage.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.apply(args.write)
    original = 'docs/optimization/native-game-runtime/evidence/iteration-0632/readiness.py'
    subprocess.run([sys.executable, '-I', '-B', original, '--write' if args.write else '--check'], check=True)


if __name__ == '__main__':
    main()
