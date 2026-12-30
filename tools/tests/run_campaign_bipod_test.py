"""Verify independent WeaponDef and spawn overrides for placed bipod guns."""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#define COD1_WEAPONDEF_IMPLEMENTATION
#include "bg_cod1_turret_bipod.h"

static int preset(int index,int stance,const char *script,int increment,int rifle,C1TRPlaced *value){
 char text[1024];cwDef_t d;
 static const char *names[]={"stand","duck","prone"};
 int n=snprintf(text,sizeof(text),"WEAPONFILE\\weaponClass\\turret\\weaponType\\bullet"
   "\\stance\\%s\\script\\%s\\animHorRotateInc\\%d\\damage\\48\\fireTime\\0.095"
   "\\leftArc\\65\\rightArc\\66\\topArc\\35\\bottomArc\\55\\horTurnSpeed\\30"
   "\\vertTurnSpeed\\60\\convergenceTime\\1.5\\maxRange\\0\\accuracy\\0.5"
   "\\loopFireSound\\loop\\stopFireSound\\stop\\worldFlashEffect\\fx/light.efx\\rifleBullet\\%d",
   names[stance],script,increment,rifle);
 assert(n>0&&n<sizeof(text)&&CW_Parse(&d,c1trBipod[index].name,text,n)>0);
 return C1TR_BipodDefinition(&d,index,value);
}
int main(void){
 static const int stance[]={0,1,2,0},increment[]={15,15,20,0};
 static const char *scripts[]={"mg42/stand","mg42/stand","mg42/prone",""};
 const char *empty[8]={0},*override[8]={"-3","47.25","9","37",".0005","2300","77",".75"};
 const char *bad[]={"","nan","00F","181","1e30","-inf","999999999999","0.1x"};
 int i;C1TRPlaced def[4],original[4],a,b,c,save;
 assert(C1TR_BipodIndex("MG42_BIPOD_Duck")==1&&C1TR_BipodIndex("mg42_bipod")<0);
 assert(C1TR_BipodIndex("mg42_bipod_stand/")<0&&C1TR_BipodIndex(NULL)<0);
 for(i=0;i<4;i++){
  assert(C1TR_BipodIndex(c1trBipod[i].name)==i);
  assert(preset(i,stance[i],scripts[i],increment[i],1,def+i));
 }
 memcpy(original,def,sizeof(def));
 for(i=0;i<4;i++){
  assert(C1TR_Placement(def+i,empty,&a)&&C1TR_Placement(def+i,override,&b));
  assert(C1TR_Placement(def+i,empty,&c)&&!memcmp(&a,&c,sizeof(c)));
  assert(a.stance==stance[i]&&a.index==i&&a.rifle==1&&!strcmp(a.weapon.script,scripts[i]));
  assert(a.weapon.animHorRotateIncrement==increment[i]&&a.rangeSquared==FLT_MAX&&a.convergenceMs==1500);
  assert(a.weapon.fireMs==95&&a.weapon.damage==48&&a.weapon.accuracy==.5f&&a.weapon.arc[0]==65&&a.weapon.arc[3]==55);
  assert(b.index==i&&b.stance==stance[i]&&b.convergenceMs==1&&b.rangeSquared==5290000);
  assert(b.weapon.arc[0]==0&&b.weapon.arc[1]==47.25f&&b.weapon.arc[2]==9&&b.weapon.arc[3]==37);
  assert(b.weapon.damage==77&&b.weapon.accuracy==.75f);
 }
 assert(!memcmp(original,def,sizeof(def)));
 save=b;
 for(i=0;i<8;i++){
  empty[i]=bad[i];
  assert(!C1TR_Placement(def,empty,&b)&&!memcmp(&save,&b,sizeof(b)));
  empty[i]=NULL;
 }
 assert(!preset(0,0,"mg42/prone",15,1,&b)&&!preset(1,0,scripts[1],15,1,&b));
 assert(!preset(2,2,scripts[2],0,1,&b)&&!preset(3,0,"",15,1,&b)&&!preset(0,0,scripts[0],15,0,&b));
 assert(!memcmp(&save,&b,sizeof(b)));
 override[4]="2000";override[5]="-9";override[6]="-100";override[7]="1.5";
 assert(C1TR_Placement(def+2,override,&b)&&b.convergenceMs==2000000&&b.rangeSquared==FLT_MAX);
 assert(!b.weapon.damage&&b.weapon.accuracy==1);
 puts("PASS 4 distinct bipod definitions, independent placements, 8 overrides, 13 atomic refusals");
 return 0;
}
"""


def build(folder, asan, source=CHECK):
    (folder / "bipod.c").write_text(source, encoding="utf-8")
    flags = ["/Od", "/Zi", "/fsanitize=address"] if asan else ["/O2"]
    subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise",
                    "/D_CRT_SECURE_NO_WARNINGS", "/I", ROOT / "src/game",
                    *flags, "bipod.c", "/link", "/incremental:no"], cwd=folder, check=True)
    return folder / "bipod.exe"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        subprocess.run([build(Path(work), args.asan)], check=True)
