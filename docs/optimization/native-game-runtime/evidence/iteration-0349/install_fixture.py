"""Install only the isolated GAME witness into a private copy of the E0351 candidate."""
import argparse
from pathlib import Path
import shutil

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("candidate_copy", type=Path)
args = parser.parse_args()
game = args.candidate_copy / "src/game"
host = game / "gsc_host/g_cod1_entity_host.c"
spawn = game / "g_spawn.c"
fixture = host.parent / "actor_grenade_fixture.inc"
marker = '#include "g_cod1_navigation_actor_input.inc"\n#else'
wire = """\n/* Fixture-only map registration without UI or GAME_INIT. */
void G_Cod1GrenadeFixtureMarkMap(void) {
    g_cod1MapEntities = qtrue;
    Cod1GrenadeHintsBegin();
    Cod1GrenadeHintsFinish();
}
"""
host_source = host.read_text(encoding="utf-8")
spawn_source = spawn.read_text(encoding="utf-8")
if host_source.count(marker) != 1 or "G_Cod1GrenadeFixtureMarkMap" in spawn_source or fixture.exists():
    parser.error("expected a fresh private E0351 copy")
host.write_bytes(host_source.replace(marker, marker.replace("#else", '#include "actor_grenade_fixture.inc"\n#else')).encode("utf-8"))
spawn.write_bytes((spawn_source + wire).encode("utf-8"))
shutil.copyfile(Path(__file__).with_name("grenade_owner_fixture.inc"), fixture)
