"""Test mismatched epochs and one real read of a synthetic, private Win32 process."""
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from local_clock_witness import HEADER, EPOCH, layout, observe, watch


class ClockWitnessTest(unittest.TestCase):
    def test_independent_confirmation(self):
        address={"svLocalClock":100,"clLocalClockProof":2000,"clLocalClockEpoch":3000}
        receipt=HEADER.pack(7,41,500,4,488)
        sent=100+24+(41 & 31)*24
        memory={100:HEADER.pack(7,1,500,499,61),2000:receipt,3000:EPOCH.pack(7),sent:receipt}
        read=lambda at,size: memory[at]
        self.assertEqual(observe(read,address)["status"],"bound")
        memory[3000]=EPOCH.pack(6)
        self.assertEqual(observe(read,address)["status"],"awaiting_client_bind")
        memory[3000]=EPOCH.pack(7)
        memory[sent]=HEADER.pack(8,41,500,4,488)
        self.assertEqual(observe(read,address)["status"],"receipt_not_current")
        calls=0
        def changes(at,size):
            nonlocal calls
            calls+=1
            if calls==5: return HEADER.pack(8,1,500,499,61)
            return memory[at]
        self.assertEqual(observe(changes,address),{"status":"changing"})

    @unittest.skipUnless(os.name=="nt","Win32 MAP and RPM fixture")
    def test_msvc_child(self):
        with TemporaryDirectory(prefix="clock-witness-test-") as tmp:
            directory=Path(tmp)
            (directory/"sv_main.c").write_text("""
#include <stdint.h>
typedef struct {uint64_t epoch;int message,time,flag,cmd;} Proof;
static struct {uint64_t epoch;int on,settled,now,packet;Proof rows[32];} svLocalClock;
void *start(void) {
    svLocalClock.epoch=7;svLocalClock.on=1;svLocalClock.settled=500;
    svLocalClock.now=499;svLocalClock.packet=61;
    svLocalClock.rows[41&31]=(Proof){7,41,500,4,488};return &svLocalClock;
}
""")
            (directory/"cl_cgame.c").write_text("""
#include <stdint.h>
#include <stdio.h>
typedef struct {uint64_t epoch;int message,time,flag,cmd;} Proof;
static Proof clLocalClockProof;
static uint64_t clLocalClockEpoch;
extern void *start(void);
int main(void) {
    clLocalClockProof=(Proof){7,41,500,4,488};clLocalClockEpoch=7;
    printf("ready %p %p %p\\n",start(),&clLocalClockProof,&clLocalClockEpoch);
    fflush(stdout);getchar();return 0;
}
""")
            exe=directory/"ClockWitnessFixture.exe"
            mapfile=directory/"fixture.map"
            subprocess.run(["cl","/nologo","/std:c11","/O2","sv_main.c","cl_cgame.c",
                            "/Fe:"+str(exe),"/link","/MAP:"+str(mapfile)],cwd=directory,check=True)
            rvas,digest=layout(exe,mapfile)
            with subprocess.Popen([str(exe)],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as child:
                try:
                    self.assertTrue(child.stdout.readline().startswith(b"ready "))
                    sample=watch(child.pid,digest,rvas,0)
                    self.assertEqual(sample["status"],"bound")
                    self.assertEqual(sample["parsed"]["ps_command_time"],488)
                finally:
                    child.communicate(input=b"\n",timeout=4)


if __name__=="__main__":
    unittest.main()
