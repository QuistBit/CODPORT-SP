"""Apply the diagnostic SET / GET marker to an existing V3 Win32 observer's GL TU before compilation."""
import argparse
from pathlib import Path


def instrument(source):
    old = "int result = qwglSwapIntervalEXT( r_swapInterval->integer );"
    if source.count(old) != 1 or "ActorTrace(1, 0);" not in source or "ActorTrace(30," in source:
        raise ValueError("An unmodified V3 observed GLimp_EndFrame translation unit is required")
    return source.replace(old, old+'''
                typedef int (WINAPI *C1ReadSwapInterval)(void);
                C1ReadSwapInterval getInterval=(C1ReadSwapInterval)qwglGetProcAddress("wglGetSwapIntervalEXT");
                int readback=getInterval ? getInterval() : -1;
                ActorTrace(30,(r_swapInterval->integer&15) | ((result!=0)<<4) | ((glConfig.smpActive!=0)<<5) | (((readback+1)&15)<<8));
''')


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output path")
    args.output.write_text(instrument(args.source.read_text(encoding="utf8")),encoding="utf8")
