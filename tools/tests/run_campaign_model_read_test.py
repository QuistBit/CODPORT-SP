"""Verify the optional configstring contract with the live item and import readers."""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_health_model_test as health


EXTRA = r"""
static void modelReads(void){
 gentity_t*e=g_entities+SLOT;
 C1HealthMask*h=cod1HealthMasks+SLOT;
 char out[MAX_QPATH+1],name[MAX_QPATH+1];
 int i;
 assert(!G_Cod1ModelReadsActive());
 assert(G_Cod1AcceptModelReads(CS_MODELS,MAX_MODELS,MAX_QPATH)==COD1_MODEL_READ_API);
 for(i=0;i<3;i++){
  assert(G_Cod1ModelReadsActive());
  assert(G_Cod1AcceptModelReads(CS_MODELS+(i==0),MAX_MODELS-(i==1),MAX_QPATH+(i==2))==-1);
  assert(!G_Cod1ModelReadsActive());
  assert(G_Cod1AcceptModelReads(CS_MODELS,MAX_MODELS,MAX_QPATH)==COD1_MODEL_READ_API);
 }
 for(i=0;i<3;i++){
  setup(i,MAX_MODELS-1,1);
  readField(1,1);
 }
 for(i=1;i<=4;i++){
  setup(1,27,i==4);
  cod1PathEntities[SLOT].kind=9;
  e->item->giType=h->item.giType=IT_WEAPON;h->phase=i;
  weaponChecks=0;weaponLimit=64;
  memset(name,'x',sizeof name);name[MAX_QPATH-1]=0;
  e->model=name;strcpy(h->modelText,name);
  assert(Cod1HealthReadResource(&ref,out,sizeof out)&&!strcmp(out,name));
  assert(queries==1&&weaponChecks==1);
  assert(Cod1HealthReadResource(&ref,NULL,0)&&queries==2&&weaponChecks==2);
  strcpy(out,"safe");
  assert(!Cod1HealthReadResource(&ref,out,MAX_QPATH-1)&&!strcmp(out,"safe"));
  for(fault=4;fault<=6;fault++){
   assert(!Cod1HealthReadResource(&ref,out,sizeof out)&&!strcmp(out,"safe"));
   assert(!cod1HealthReadBusy);
  }
  fault=25;
  assert(!Cod1HealthReadResource(&ref,out,sizeof out)&&!strcmp(out,"safe"));
  assert(queries==7&&weaponChecks==7);
  fault=0;weaponLimit=7;
  assert(!Cod1HealthReadResource(&ref,out,sizeof out)&&queries==7&&weaponChecks==8);
  ++ref.generation;
  assert(!Cod1HealthReadResource(&ref,out,sizeof out)&&queries==7&&weaponChecks==8);
 }
 dllEntry(NULL);
 assert(!G_Cod1ModelReadsActive());
 verifyRegistration();
 puts("PASS native model reads and legacy reload");
}
"""


def fixture():
    module = health.source("g_syscalls.c")
    begin = module.index("static int ( QDECL * syscall )")
    imported = module[begin:module.index("/* A module loaded by an older engine", begin)]
    imported += health.function(module, "int G_Cod1AcceptModelReads(")
    imported += "\n" + health.function(module, "int G_Cod1ModelReadsActive(")
    source = health.build()
    for before, after in (
        ("level_locals_t level;", '#include "../qcommon/cod1_model_read.h"\n' + imported + "\nlevel_locals_t level;"),
        (" if(fault==4){memset", """ if(G_Cod1ModelReadsActive())assert(n==MAX_QPATH+1);
 if(fault==25){memset(out,'x',n-1);out[n-1]=0;return;}
 if(fault==4){memset"""),
        ("int main(void){", EXTRA + "\nint main(void){"),
        (" verifyShadows();verifyRegistration();", " verifyShadows();verifyRegistration();modelReads();"),
    ):
        assert source.count(before) == 1
        source = source.replace(before, after)
    return source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
    includes = ["/I"+str(base / folder) for base in (health.GAME, health.SRC)
                for folder in ("", "gsc_host", "cod1_gsc")]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "reads.c").write_text(fixture(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", *flags, *includes,
                        "reads.c", "/link", "/incremental:no"], check=True, cwd=path)
        subprocess.run([path / "reads.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
