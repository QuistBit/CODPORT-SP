"""Recheck the E0310 real-resource ASB consumer with the E0311 VM receipt."""
import importlib.util
import sys

import run_phase6_origin as origin

BASE = origin.BASE
sys.path.insert(0, str(BASE))
sys.modules["run_pose_phase"] = origin.phase
spec = importlib.util.spec_from_file_location("e0310_issued_asb", BASE / "run_issued_asb.py")
asb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(asb)
sys.path.pop(0)
old_session_fixture = asb.session_fixture
asb.phase.files = origin.files


def session_fixture(directory, tests):
    old_session_fixture(directory, tests)
    name = origin.proposal.GAME + "g_cod1_training_turret_host.inc"
    old = origin.proposal.prior.all_sources()[name]
    new = origin.files[name]
    start = '#include "../cod1_gsc/gsc_spatial_borrow.h"\n#include "../g_cod1_spatial_borrow.h"'
    end = "static const GscSpatialNativeHost*GscTestTurretSpatialHost("
    block = lambda text: text[text.index(start):text.index(end)]
    origin.phase.rewrite(directory / "src/game/gsc_host/bridge_component.inc", [(block(old), block(new))])


asb.session_fixture = session_fixture
if __name__ == "__main__":
    asb.main()
