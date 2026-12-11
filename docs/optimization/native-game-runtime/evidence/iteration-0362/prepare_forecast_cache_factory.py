"""Install the narrow cache publication witness in a private GAME copy."""
from pathlib import Path
import shutil
import subprocess
import sys

base = Path(__file__).resolve().parent
repo = Path.cwd()
prior = repo/"docs/optimization/native-game-runtime/evidence/iteration-0351"
copy = base/"fixture-src"
shutil.copytree(base/"candidate-src",copy)
subprocess.run([sys.executable,str(prior/"install_fixture.py"),str(copy)],check=True)
game = copy/"src/game/gsc_host"
factory = game/"grenade_factory_fixture.inc"
source = factory.read_text(encoding="utf-8")
source = source.replace("static int factorySlot;","static int factorySlot, cachePremature;",1)
marker = "    if (factoryCase != 17)\n"
assert source.count(marker)==1
source = source.replace(marker,"""    if (factoryCase == 1) {
        GscEntityRef ref;
        cod1NativeGrenadeForecast_t forecast;
        cachePremature=G_Cod1EntityCapture(entity,&ref) ?
            G_Cod1NativeGrenadeCachedForecast(&ref,&forecast) : -2;
    }
"""+marker,1)
factory.write_text(source+'\n#include "forecast_cache_factory_witness.inc"\n',encoding="utf-8",newline="\n")
shutil.copyfile(base/"forecast_cache_factory_witness.inc",game/"forecast_cache_factory_witness.inc")

driver=(prior/"grenade_factory_driver.c").read_text(encoding="utf-8")
path=base/"forecast_cache_factory_driver.c"
path.write_text(driver[:driver.index("int main(")]+r'''
typedef int (QDECL *cache_probe_t)(const char *,int);

int main(int argc,char **argv) {
    HMODULE game;
    dllEntry_t entry;
    cache_probe_t probe;
    char weapon[16384];
    int bytes;
    FILE *file;

    if (argc!=3 || fopen_s(&file,argv[2],"rb"))
        return 2;
    bytes=(int)fread(weapon,1,sizeof(weapon),file);
    fclose(file);
    if (!bytes || bytes==sizeof(weapon))
        return 3;
    game=LoadLibraryA(argv[1]);
    if (!game)
        return 4;
    entry=(dllEntry_t)GetProcAddress(game,"dllEntry");
    probe=(cache_probe_t)GetProcAddress(game,"GrenadeCacheFactoryProbe");
    control=(control_t)GetProcAddress(game,"GrenadeFactoryControl");
    if (!entry || !probe || !control)
        return 5;
    entry(observe);
    scenario=1;
    if (!probe(weapon,bytes) || unexpected || links!=2 || unlinks!=2 || sights || traces) {
        fprintf(stderr,"cache boundary failed unexpected=%d link=%d unlink=%d sights=%d traces=%d\n",
            unexpected,links,unlinks,sights,traces);
        return 6;
    }
    puts("PASS factory link withholding, publication, retirement, legacy refusal, same-slot native reuse");
    return !FreeLibrary(game);
}
''',encoding="utf-8",newline="\n")
